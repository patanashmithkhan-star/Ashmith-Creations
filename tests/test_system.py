import email,io,json,re,secrets,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import httpx
from .support import Harness,live_server,project,EMAIL
from app.core import uid
from app.mail import run_one
from ops.probe import probe
class SystemTests(unittest.TestCase):
    def test_actual_http_editor_release_and_recovery_journey(self):
        with TemporaryDirectory() as tmp:
            h=Harness(tmp)
            with live_server(h.app) as origin,httpx.Client(base_url=origin,trust_env=False,follow_redirects=True) as owner,httpx.Client(base_url=origin,trust_env=False,follow_redirects=True) as reader:
                def change(path,data,method="POST"):
                    csrf=owner.get("/api/session").json()["csrf"]
                    return owner.request(method,path,json=data,headers={"Origin":origin,"X-CSRF-Token":csrf,"X-Operation-Key":uid()})
                self.assertIn("Ashmith Creations",reader.get("/").text)
                self.assertEqual(str(owner.get("/admin").url).split("?")[0],origin+"/admin/login")
                self.assertEqual(change("/api/login",{"email":EMAIL,"password":h.password}).status_code,200)
                self.assertIn("Publishing panel",owner.get("/admin").text)
                item=change("/api/admin/records",{"kind":"project","payload":project("HTTP rehearsal")}).json()
                preview="/admin/preview/"+item["id"]+"/"+item["work"];deep="/edits/"+item["id"]
                self.assertIn("HTTP rehearsal",owner.get(preview).text);self.assertEqual(reader.get(deep).status_code,404)
                def release(obj,action):
                    r=change("/api/admin/records/"+obj["id"]+"/"+action,{"version":obj["version"],"revision":obj["work"]})
                    self.assertEqual(r.status_code,200);return r.json()
                live=release(item,"publish");self.assertIn("HTTP rehearsal",reader.get(deep).text)
                updated=change("/api/admin/records/"+item["id"],{"version":live["version"],"kind":"project","payload":project("New draft")},"PUT").json()
                hidden=release(updated,"unpublish");self.assertEqual(reader.get(deep).status_code,404)
                release(hidden,"restore");self.assertIn("HTTP rehearsal",reader.get(deep).text)
                self.assertEqual(change("/api/logout",{}).status_code,200)
                self.assertEqual(owner.get("/api/admin/records").status_code,401)
                self.assertEqual(change("/api/forgot",{"email":EMAIL}).status_code,200)
                self.assertTrue(run_one(h.ident))
                msg=email.message_from_bytes(next((h.cfg.home/"mailbox").glob("*.eml")).read_bytes())
                secret=re.search(r"#token=([A-Za-z0-9_-]+)",msg.get_payload(decode=True).decode())[1]
                new_password=secrets.token_urlsafe(32)
                self.assertEqual(change("/api/reset",{"token":secret,"password":new_password,"confirmation":new_password}).status_code,200)
                self.assertEqual(change("/api/login",{"email":EMAIL,"password":new_password}).status_code,200)
    def test_monitor_three_failures_then_recovery(self):
        with TemporaryDirectory() as tmp:
            state=Path(tmp)/"probe.json";events=[]
            def down(*args,**kwargs):raise OSError("isolated offline fixture")
            class Up(io.BytesIO):status=200
            for _ in range(4):probe("http://localhost",state,read=down,publish=events.append)
            for _ in range(2):probe("http://localhost",state,read=lambda *a,**k:Up(b"ok"),publish=events.append)
            self.assertEqual([json.loads(e)["event"] for e in events],["availability_alert","availability_recovered"])
    def test_interrupted_upload_cleans_partial_files_and_can_retry(self):
        from .support import image_bytes
        with TemporaryDirectory() as tmp:
            h=Harness(tmp);assets=h.app.state.assets;original=assets.store.put;key=uid()
            def interrupted(id_,variant,blob):
                if variant=="thumb":raise OSError("Interrupted storage write")
                original(id_,variant,blob)
            with patch.object(assets.store,"put",side_effect=interrupted),self.assertRaises(OSError):
                with h.db.tx(True) as db:assets.upload(db,image_bytes(),"image/png","png",key)
            self.assertFalse(list((h.cfg.home/"private-images").rglob("*.webp")))
            with h.db.tx(True) as db:
                rec=assets.upload(db,image_bytes(),"image/png","png",key)
                self.assertEqual(rec["state"],"ready");self.assertEqual(db.one("SELECT COUNT(*) AS n FROM receipts WHERE scope='owner:upload'")["n"],1)
    def test_mail_transport_uncertain_not_double_sent(self):
        with TemporaryDirectory() as tmp:
            h=Harness(tmp);h.ident.forgot(EMAIL,"origin",uid())
            def uncertain(*args):raise TimeoutError("timeout")
            with self.assertLogs("portfolio",level="ERROR"):self.assertTrue(run_one(h.ident,uncertain))
            self.assertFalse(run_one(h.ident,uncertain))
            with h.db.tx() as c:self.assertEqual(c.one("SELECT state,envelope FROM mail_jobs"),{"state":"failed","envelope":None})
    def test_maintenance_snapshot_and_independent_ledger(self):
        from ops.maintenance import maintain
        import base64,os
        with TemporaryDirectory() as tmp:
            root=Path(tmp);h=Harness(root/"site");key=base64.urlsafe_b64encode(os.urandom(32))
            maintain(h.cfg,root/"snap",root/"removals",key)
            maintain(h.cfg,root/"snap",root/"removals","",True)
            self.assertEqual(len(list((root/"snap").glob("*.acb"))),1)
            self.assertTrue((root/"snap"/"last-success").is_file());self.assertEqual(len(list((root/"removals").glob("*.json"))),2)
    def test_client_content_escaping_and_unicode_validation(self):
        from app.schemas import validate
        from app.core import Problem
        from django.utils.html import json_script
        with self.assertRaises(Problem):validate("project",project("🎬"*121),True)
        self.assertEqual(validate("project",project("🎬"*120),True)[0]["title"],"🎬"*120)
        self.assertNotIn("<",json_script({"title":"A < B & C"}).split(">")[1].split("<")[0])
        with TemporaryDirectory() as tmp:
            h=Harness(tmp);r=h.act(h.create("project",project("A < B & C")),"publish")
            self.assertIn("A &lt; B &amp; C",h.guest.get("/edits/"+r["id"]).text)
