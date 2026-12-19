import base64,email,io,json,os,re,secrets,shutil,time,unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from starlette.testclient import TestClient
from .support import Harness,project,EMAIL
from app import release
from app.core import Settings,uid,now,Problem
from app.db import Database
from app.mail import run_one
from app.identity import throttle
from app.schemas import Reset
from app.monitoring import report
from app.operations import backup,restore,erase_record,export_markers,clean
from app.web import create_app

class IdentityAndOperations(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name)
        self.h=Harness(self.base/"source")
    def test_login_denials_session_expiry_revocation_and_logout(self):
        h=self.h
        for email_ in (EMAIL,"unknown@example.test"):
            out=h.req("POST","/api/login",{"email":email_,"password":"Unrelated passphrase for this test"},client=h.guest)
            self.assertEqual(out.status_code,401);self.assertEqual(out.json()["error"],"Email or password is incorrect.")
        self.assertEqual(h.req("POST","/api/logout",{}).status_code,200)
        self.assertEqual(h.client.get("/api/admin/records").status_code,401);h.login()
        with h.db.tx(True) as c:c.execute("UPDATE sessions SET seen_at=0")
        self.assertEqual(h.client.get("/api/admin/records").status_code,401);h.login()
        with h.db.tx(True) as c:c.execute("UPDATE admins SET enabled=0,epoch=epoch+1")
        self.assertEqual(h.client.get("/api/admin/records").status_code,401)
        with self.assertRaises(Problem):h.ident.provision("second@example.test",secrets.token_urlsafe(27))
    def test_private_endpoints_require_role_csrf_and_validation(self):
        h=self.h;payload={"kind":"project","payload":{}}
        self.assertEqual(h.client.post("/api/admin/records",json=payload).status_code,403)
        self.assertEqual(h.req("POST","/api/admin/records",payload,client=h.guest).status_code,401)
        csrf=h.client.get("/api/session").json()["csrf"]
        headers={"X-CSRF-Token":csrf,"Origin":"https://example.test","X-Operation-Key":uid()}
        self.assertEqual(h.client.post("/api/admin/records",json=payload,headers=headers).status_code,403)
        self.assertEqual(h.req("POST","/api/admin/records",{"kind":"project","payload":{"role":"other"}}).status_code,422)
        out=h.client.get("/admin");self.assertIn("no-store",out.headers["cache-control"]);self.assertEqual(out.headers["referrer-policy"],"no-referrer")
        self.assertIn("frame-ancestors 'none'",out.headers["content-security-policy"]);self.assertEqual(out.headers["x-content-type-options"],"nosniff")
        self.assertEqual(h.guest.get("/api/uploads/"+uid()).status_code,401)
        self.assertEqual(h.guest.get("/api/admin/records/site").status_code,401)
    def test_password_recovery_privacy_hash_and_atomic_double_redemption(self):
        h=self.h;key=uid()
        valid=h.req("POST","/api/forgot",{"email":EMAIL},key,client=h.guest)
        unknown=h.req("POST","/api/forgot",{"email":"unknown@example.test"},client=h.guest)
        self.assertEqual(valid.json(),unknown.json());self.assertEqual(unknown.status_code,200)
        self.assertEqual(h.req("POST","/api/forgot",{"email":EMAIL},key,client=h.guest).status_code,200)
        with h.db.tx() as c:
            stored=c.one("SELECT * FROM admins");self.assertTrue(stored["password_hash"].startswith("$argon2id$"));self.assertNotEqual(stored["password_hash"],h.password)
            jobs=c.all("SELECT * FROM mail_jobs");self.assertEqual(len(jobs),1);self.assertNotIn(EMAIL,jobs[0]["envelope"])
        self.assertTrue(run_one(h.ident));self.assertFalse(run_one(h.ident))
        message=email.message_from_bytes(next((h.cfg.home/"mailbox").glob("*.eml")).read_bytes())
        body=message.get_payload(decode=True).decode()
        token=re.search(r'#token=([A-Za-z0-9_-]+)',body)[1]
        with h.db.tx() as c:self.assertNotEqual(c.one("SELECT digest FROM tokens")["digest"],token)
        pw=secrets.token_urlsafe(29);form=Reset(token=token,password=pw,confirmation=pw)
        def redeem(i):
            try:h.ident.reset(form,"qa-"+str(i));return 200
            except Problem as err:return err.status
        with ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(redeem,range(2))),[200,400])
        self.assertEqual(h.client.get("/api/admin/records").status_code,401)
        self.assertEqual(h.req("POST","/api/login",{"email":EMAIL,"password":h.password}).status_code,401)
        h.password=pw;h.login()
    def test_reset_expiration_retry_and_log_redaction(self):
        h=self.h;h.ident.forgot(EMAIL,"test",uid())
        def offline(*args):raise ConnectionRefusedError()
        with self.assertLogs("portfolio",level="ERROR") as logs:self.assertTrue(run_one(h.ident,offline))
        self.assertNotIn(EMAIL,str(logs.output));self.assertIn("correlation=",str(logs.output))
        with h.db.tx(True) as c:
            job=c.one("SELECT * FROM mail_jobs");self.assertEqual((job["state"],job["attempts"]),("queued",1))
            c.execute("UPDATE mail_jobs SET next_at=0")
        captured=[];self.assertTrue(run_one(h.ident,lambda cfg,identity,msg:captured.append(msg)))
        with h.db.tx(True) as c:
            self.assertIsNone(c.one("SELECT envelope FROM mail_jobs")["envelope"])
            c.execute("UPDATE tokens SET expires_at=0")
        token=captured[0]["url"].split("#token=")[1];pw=secrets.token_urlsafe(30)
        self.assertEqual(h.req("POST","/api/reset",{"token":token,"password":pw,"confirmation":pw}).status_code,400)
        self.assertEqual(h.req("POST","/api/reset",{"token":token,"password":"abc","confirmation":"abc"}).status_code,422)
    def test_rate_limits_and_expired_storage_cleaned(self):
        h=self.h
        for _ in range(2):throttle(h.db,h.cfg,"test","fixture",2,60)
        with self.assertRaises(Problem) as e:throttle(h.db,h.cfg,"test","fixture",2,60)
        self.assertEqual(e.exception.status,429)
        a=h.upload()
        with h.db.tx(True) as c:
            c.execute("UPDATE rate_buckets SET expires_at=0")
            c.execute("UPDATE assets SET created_at=0 WHERE id=?",(a,))
        clean(h.db,h.cfg)
        with h.db.tx() as c:
            self.assertEqual(c.one("SELECT COUNT(*) AS n FROM rate_buckets")["n"],0)
            self.assertEqual(c.one("SELECT state FROM assets WHERE id=?",(a,))["state"],"purged")
        self.assertFalse((h.cfg.home/"private-images"/"images"/a/"thumb.webp").exists())
    def test_backup_replays_withdrawals_shared_media_erasure_and_quarantine(self):
        h=self.h;asset=h.upload();shared=h.act(h.create("project",project("Keep",asset)),"publish")
        removed=h.act(h.create("project",project("Erase",asset)),"publish")
        unique=h.upload("gold");withdraw=h.act(h.create("project",project("Withdraw",unique)),"publish")
        key=base64.urlsafe_b64encode(os.urandom(32));archive=self.base/"backup.acb"
        backup(h.db,h.cfg,archive,key);self.assertNotIn(b"One shared description",archive.read_bytes())
        erase_record(h.db,h.cfg,removed["id"]);hidden=h.act(withdraw,"unpublish")
        restored=h.act(hidden,"restore");h.act(restored,"unpublish")
        ledger=self.base/"ledger.json";export_markers(h.db,ledger)
        ordered=json.loads(ledger.read_text());self.assertEqual(len({x["at"] for x in ordered}),len(ordered))
        cfg=restore(archive,self.base/"restored",key,ledger);db=Database(cfg)
        with db.tx() as c:
            self.assertEqual(c.one("SELECT COUNT(*) AS n FROM sessions")["n"],0)
            self.assertEqual(c.one("SELECT enabled FROM admins")["enabled"],0)
            self.assertIsNone(c.one("SELECT id FROM records WHERE id=?",(removed["id"],)))
            self.assertIsNone(c.one("SELECT live FROM pointers WHERE record_id=?",(withdraw["id"],))["live"])
            self.assertIsNotNone(c.one("SELECT live FROM pointers WHERE record_id=?",(shared["id"],))["live"])
        self.assertEqual((cfg.home/"private-images"/"images"/asset/"thumb.webp").read_bytes(),h.app.state.assets.store.read(asset,"thumb"))
        with self.assertRaisesRegex(ValueError,"quarantined"):create_app(cfg)
        altered=self.base/"altered";data=bytearray(archive.read_bytes());data[-1]^=1;altered.write_bytes(data)
        with self.assertRaises(Exception):restore(altered,self.base/"invalid",key,ledger)
    def test_phase_two_populated_upgrade_and_original_routes(self):
        h=self.h;stark=h.act(h.save(h.record("stark"),{"title":"Stark","synopsis":"Original synopsis"}),"publish")
        pr=h.act(h.create("project",project()),"publish")
        with patch.object(release,"ADDITIONAL_FILMS",False):
            base=TestClient(create_app(h.cfg));self.assertEqual(base.get("/films").status_code,404)
        with patch.object(release,"ADDITIONAL_FILMS",True):
            upgraded=create_app(h.cfg);g=TestClient(upgraded)
            self.assertNotIn("More films",g.get("/stark").text)
            with h.db.tx(True) as c:
                service=upgraded.state.content
                extra=service.create(c,"film",{"title":"Second film","synopsis":"Second synopsis"},uid())
                live=service.transition(c,extra["id"],"publish",1,extra["work"],uid())
                self.assertEqual(service.record(c,"stark")["live"],stark["live"])
            self.assertIn("More films",g.get("/stark").text);self.assertIn("Second film",g.get("/films").text)
            self.assertIn("Second synopsis",g.get("/films/"+extra["id"]).text)
            self.assertEqual(g.get("/edits/"+pr["id"]).status_code,200)
            with h.db.tx(True) as c:service.transition(c,extra["id"],"unpublish",live["version"],"",uid())
            self.assertEqual(g.get("/films/"+extra["id"]).status_code,404);self.assertNotIn("More films",g.get("/stark").text)
    def test_optional_analytics_closed_schema_and_reporting(self):
        h=self.h;msg={"name":"whatsapp_open","dimension":"project"}
        headers={"X-Portfolio-Event":"1","Origin":h.cfg.origin}
        self.assertEqual(h.guest.post("/api/events",json=msg,headers=headers).status_code,404)
        with patch.object(h.cfg,"analytics",True):
            self.assertIn('name="aggregates" content="1"',h.guest.get("/").text)
            self.assertIn('name="aggregates" content="0"',h.client.get("/").text)
            self.assertEqual(h.guest.post("/api/events",json={**msg,"number":"example"},headers=headers).status_code,422)
            self.assertEqual(h.guest.post("/api/events",json=msg,headers=headers).status_code,204)
            self.assertIsNone(report(h.db)["enquiry_intent"][0]["project_enquiry_intent_percent"])
            self.assertEqual(h.guest.post("/api/events",json={"name":"edit_detail_view","dimension":"project"},headers=headers).status_code,204)
            self.assertEqual(h.guest.post("/api/events",json={"name":"section_open","dimension":"edits"},headers=headers).status_code,204)
            self.assertEqual(h.guest.post("/api/events",json={"name":"social_open","dimension":"instagram.youtube"},headers=headers).status_code,204)
            self.assertEqual(h.guest.post("/api/events",json={"name":"play_request","dimension":"film.instagram"},headers=headers).status_code,204)
            self.assertEqual(h.client.post("/api/events",json=msg,headers=headers).status_code,403)
        self.assertEqual(report(h.db)["enquiry_intent"][0]["project_enquiry_intent_percent"],100)
    def test_observability_and_openapi(self):
        h=self.h;r=h.create("project",{})
        with self.assertLogs("portfolio",level="WARNING") as caught:
            out=h.req("POST","/api/admin/records/"+r["id"]+"/publish",{"revision":r["work"],"version":r["version"]})
        self.assertEqual(out.status_code,422);self.assertIn(out.headers["x-request-id"],str(caught.output))
        self.assertNotIn(EMAIL,str(caught.output));self.assertTrue(any(row["operation"]=="publication" and row["validation_or_denied"]==1 for row in report(h.db)["operation_rates"]))
        doc=h.guest.get("/openapi.json").json()
        self.assertIn("OwnerSession",doc["components"]["securitySchemes"]);self.assertIn("image/png",doc["paths"]["/api/uploads"]["post"]["requestBody"]["content"])
        self.assertIn("X-CSRF-Token",{x["name"] for x in doc["paths"]["/api/admin/records"]["post"]["parameters"]})
    def test_production_cookies_and_configuration(self):
        with self.assertRaises(ValueError):Settings(self.base/"unconfigured",production=True)
        notice=self.base/"notice";notice.write_text("Owner-reviewed test notice.")
        h=Harness(self.base/"prod",origin="https://owner.example.test",production=True,secret=os.urandom(32),mail="smtp",smtp_host="mail.example.test",sender="sender@example.test",privacy_file=str(notice),approved_privacy=True)
        self.assertEqual(h.guest.get("/privacy").status_code,200)
        cookies=h.guest.get("/api/session").headers["set-cookie"].lower()
        for expected in ("secure","httponly","samesite=strict"):self.assertIn(expected,cookies)
        self.assertIn("max-age",h.guest.get("/").headers["strict-transport-security"])
        self.assertEqual(h.guest.get("/",headers={"host":"other.example.test"}).status_code,400)
