"""Transport checks are confined to loopback and private test data."""
import datetime,io,ipaddress,os,socketserver,ssl,threading,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from app.assets import Storage
from app.core import Settings
from app.mail import run_one
from .support import Harness,EMAIL
class AdapterTests(unittest.TestCase):
    def test_s3_private_key_put_read_delete_contract(self):
        class ObjectStore:
            def __init__(self):self.objects={}
            def put_object(self,**args):
                assert args["Bucket"]=="staging-only" and args["ServerSideEncryption"]=="AES256"
                assert "ACL" not in args
                self.objects[args["Key"]]=args["Body"]
            def get_object(self,**args):return {"Body":io.BytesIO(self.objects[args["Key"]])}
            def delete_object(self,**args):self.objects.pop(args["Key"],None)
        with TemporaryDirectory() as temp:
            storage=Storage(Settings(Path(temp)));storage.cfg.bucket="staging-only";storage.s3=ObjectStore()
            item="a"*32
            for variant in ("display","thumb"):
                storage.put(item,variant,b"derived bytes");self.assertEqual(storage.read(item,variant),b"derived bytes")
            self.assertEqual(len(storage.s3.objects),2);storage.remove(item);self.assertFalse(storage.s3.objects)
            with self.assertRaises(ValueError):storage.key("bad id","thumb")
    def test_real_starttls_smtp_transport_on_loopback(self):
        today=datetime.datetime.now(datetime.timezone.utc)
        key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"localhost")])
        cert=(x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(today-datetime.timedelta(days=1))
            .not_valid_after(today+datetime.timedelta(days=1))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost"),x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]),critical=False)
            .sign(key,hashes.SHA256()))
        with TemporaryDirectory() as temp:
            root=Path(temp);keypath=root/"ephemeral.key";certpath=root/"ephemeral.crt"
            keypath.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
            certpath.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
            transport=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);transport.load_cert_chain(certpath,keypath)
            trust=ssl.create_default_context(cafile=str(certpath));received=[]
            class Receiver(socketserver.StreamRequestHandler):
                def finish(self):
                    try:super().finish()
                    finally:self.connection.close()
                def line(self,s):self.wfile.write(s+b"\r\n")
                def handle(self):
                    self.line(b"220 localhost QA mail");tls=False
                    while raw:=self.rfile.readline(8192):
                        cmd=raw.decode(errors="replace").split()[0].upper()
                        if cmd=="EHLO":
                            self.line(b"250-localhost");self.line(b"250 SIZE 65536" if tls else b"250 STARTTLS")
                        elif cmd=="STARTTLS":
                            self.line(b"220 Ready");self.request=transport.wrap_socket(self.connection,server_side=True)
                            self.connection=self.request;self.rfile=self.request.makefile("rb");self.wfile=self.request.makefile("wb",buffering=0);tls=True
                        elif cmd in ("MAIL","RCPT"):self.line(b"250 OK" if tls else b"530 TLS required")
                        elif cmd=="DATA":
                            self.line(b"354 End on dot");parts=[]
                            while (part:=self.rfile.readline(8192)) not in (b".\r\n",b""):parts.append(part)
                            received.append(b"".join(parts));self.line(b"250 Queued")
                        elif cmd=="QUIT":self.line(b"221 Bye");return
                        else:self.line(b"250 OK")
            with socketserver.TCPServer(("127.0.0.1",0),Receiver) as server:
                thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
                try:
                    h=Harness(root/"source",mail="smtp",smtp_host="127.0.0.1",smtp_port=server.server_address[1],sender="test-sender@example.test")
                    h.ident.forgot(EMAIL,"synthetic",os.urandom(15).hex())
                    with patch("app.mail.ssl.create_default_context",return_value=trust):self.assertTrue(run_one(h.ident))
                    self.assertEqual(len(received),1);self.assertIn(EMAIL.encode(),received[0]);self.assertIn(b"Subject: Reset",received[0])
                    with h.db.tx() as c:self.assertEqual(c.one("SELECT state FROM mail_jobs")["state"],"sent")
                finally:server.shutdown();thread.join()
