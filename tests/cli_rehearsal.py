"""Verify documented CLI commands from a clean checkout. Never uses an existing data directory."""
import base64,os,secrets,socket,subprocess,sys,tempfile,time
from pathlib import Path
from urllib.request import urlopen
from app.core import Settings
from app.db import Database

def run():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);source=root/"source";restored=root/"restored";destination=root/"destination"
        env={k:v for k,v in os.environ.items() if k not in ("DATABASE_URL","APP_ENV","APP_SECRET","ASSET_STORE","MAIL_BACKEND","PRIVACY_FILE","PRIVACY_APPROVED","ENABLE_AGGREGATES")}
        env.update(DATA_DIR=str(source),MAIL_BACKEND="file",BACKUP_KEY=base64.urlsafe_b64encode(os.urandom(32)).decode())
        def command(args,settings=None,input_=None):
            return subprocess.run([sys.executable,"-m","app.manage",*args],env={**env,**(settings or {})},input=input_,text=True,capture_output=True,check=True).stdout
        command(["migrate"]);command(["provision","--email","release-check@example.test"]);command(["worker","--once"])
        assert len(list((source/"mailbox").glob("*.eml")))==1
        command(["disable"]);command(["recover","--email","release-check@example.test","--prompt-password"],input_=secrets.token_urlsafe(32)+"\n")
        command(["backup",str(root/"release.acb")]);command(["markers",str(root/"ledger.json")])
        start=time.monotonic()
        command(["restore",str(root/"release.acb"),"--into",str(restored),"--markers",str(root/"ledger.json")])
        restore_seconds=time.monotonic()-start
        changed={"DATA_DIR":str(restored)}
        command(["recover","--email","release-check@example.test","--prompt-password"],changed,secrets.token_urlsafe(32)+"\n")
        command(["release-reviewed-restore"],changed)
        command(["import-reviewed","--from-directory",str(restored)],{"DATA_DIR":str(destination)})
        command(["check"],{"DATA_DIR":str(destination)});command(["clean"])
        with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
        with subprocess.Popen([sys.executable,"-m","app.preview","--port",str(port)],env={**env,"DATA_DIR":str(destination)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as web:
            try:
                for i in range(70):
                    try:
                        with urlopen("http://127.0.0.1:"+str(port)+"/health/ready",timeout=1) as status:
                            if status.status==200:break
                    except OSError:time.sleep(.1)
                else:raise RuntimeError("Application startup failed")
                with urlopen("http://127.0.0.1:"+str(port)+"/") as home:assert b"Ashmith Creations" in home.read()
            finally:web.terminate();web.wait(8)
        print("CLI install, private provisioning, delivery, disable/recover, backup, isolated restore, promotion, cleanup and HTTP startup passed.")
        print(f"Small fixture restore elapsed {restore_seconds:.3f} s, including CLI startup.")
if __name__=="__main__":run()
