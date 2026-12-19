import base64,os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from .support import Harness,image_bytes,project
from app import release
from app.core import uid,Settings
from app.content import audit
from app.db import Database
from app.operations import backup,restore,export_markers
from app.promotion import copy_reviewed
from app.web import create_app

class ReleaseTests(TestCase):
    def test_downgrade_stops_serving_additional_films_and_their_unique_assets(self):
        with TemporaryDirectory() as tmp:
            h=Harness(tmp);asset=h.upload()
            with patch.object(release,"ADDITIONAL_FILMS",True):
                extra=h.act(h.create("film",{"title":"Later film","synopsis":"Extra.","poster":asset,"poster_alt":"Poster"}),"publish")
                self.assertEqual(h.guest.get("/api/content/"+extra["id"]).status_code,200)
                self.assertEqual(h.guest.get("/media/"+asset+"/thumb").status_code,200)
            with patch.object(release,"ADDITIONAL_FILMS",False):
                self.assertEqual(h.guest.get("/api/content/"+extra["id"]).status_code,404)
                self.assertEqual(h.guest.get("/media/"+asset+"/thumb").status_code,404)
                self.assertNotIn(extra["id"],str(h.client.get("/api/admin/records").json()))
                self.assertEqual(h.client.get("/api/admin/records/"+extra["id"]).status_code,404)
    def test_reviewed_restore_copy_and_stale_ledger_refusal(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);h=Harness(root/"site");key=base64.urlsafe_b64encode(os.urandom(32))
            a=h.upload();r=h.act(h.create("project",project("Restore test",a)),"publish")
            snapshot=root/"image.acb";backup(h.db,h.cfg,snapshot,key)
            stale=root/"outdated.json";stale.write_text("[]")
            with self.assertRaisesRegex(ValueError,"ledger is older"):restore(snapshot,root/"rejected",key,stale)
            ledger=root/"markers.json";export_markers(h.db,ledger)
            cfg=restore(snapshot,root/"quarantined",key,ledger)
            target=Settings(root/"target")
            with self.assertRaises(ValueError):copy_reviewed(cfg.home,target)
            with Database(cfg).tx(True) as c:
                c.execute("UPDATE admins SET enabled=1, epoch=epoch+1");audit(c,"restore_reviewed",actor=None)
            (cfg.home/"RESTORE_REQUIRES_REVIEW").unlink();copy_reviewed(cfg.home,target)
            app=create_app(target)
            from starlette.testclient import TestClient
            visitor=TestClient(app)
            self.assertEqual(visitor.get("/edits/"+r["id"]).status_code,200)
            self.assertEqual(visitor.get("/media/"+a+"/display").status_code,200)
            self.assertEqual(visitor.get("/api/admin/records").status_code,401)
            with self.assertRaisesRegex(ValueError,"already contains data"):copy_reviewed(cfg.home,target)
    def test_unversioned_scripts_revalidate_and_quota_rejects_before_store(self):
        with TemporaryDirectory() as t:
            h=Harness(t,upload_quota=30);html=h.guest.get("/admin/login").text
            self.assertRegex(html,r'build/portfolio\.js\?v=[a-f0-9]{12}');self.assertIn("no-cache",h.guest.get("/static/providers.js").headers["cache-control"])
            csrf=h.client.get("/api/session").json()["csrf"]
            r=h.client.post("/api/uploads",content=image_bytes(),headers={"Content-Type":"image/png","X-File-Extension":"png","X-CSRF-Token":csrf,"X-Operation-Key":uid()})
            self.assertEqual(r.status_code,429)
            with h.db.tx() as c:self.assertEqual(c.one("SELECT COUNT(*) AS n FROM assets")["n"],0)
