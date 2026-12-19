"""Regression tests for Django routing, React page data and deployment boundaries."""
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from django.core.handlers.asgi import ASGIHandler
from django.urls import resolve
from starlette.testclient import TestClient
from app.core import Settings
from app.web import create_app
from .support import Harness, project


def payload(response):
    match = re.search(r'<script id="portfolio-data" type="application/json">(.*?)</script>', response.text, re.S)
    return json.loads(match[1])


class DjangoIntegration(TestCase):
    def test_framework_routes_and_react_assets(self):
        with TemporaryDirectory() as tmp:
            harness = Harness(tmp)
            self.assertIsInstance(harness.app.django, ASGIHandler)
            self.assertEqual(resolve("/api/admin/records").func.__module__, "portfolio.api")
            self.assertEqual(resolve("/edits").func.__module__, "portfolio.pages")
            for path, screen in [("/", "home"), ("/edits", "gallery"), ("/privacy", "privacy"),
                                 ("/admin/login", "auth"), ("/stark", "error")]:
                response = harness.guest.get(path)
                self.assertEqual(payload(response)["screen"], screen)
                self.assertNotIn("ac_session", response.cookies)
                self.assertIn("/static/build/portfolio.js?v=", response.text)
            for asset in ["portfolio.js", "anton.woff2", "barlow.woff2", "manrope.woff2"]:
                response = harness.guest.get("/static/build/" + asset)
                self.assertEqual(response.status_code, 200)
                self.assertGreater(len(response.content), 5000)

    def test_react_bootstrap_never_serializes_a_newer_draft_or_raw_markup_publicly(self):
        with TemporaryDirectory() as tmp:
            h = Harness(tmp)
            title = "A < B & C — చిత్రం"
            live = h.act(h.create("project", project(title)), "publish")
            draft = h.save(live, project("Private studio revision"))
            public = h.guest.get("/edits/" + live["id"])
            self.assertEqual(payload(public)["item"]["payload"]["title"], title)
            self.assertNotIn("Private studio revision", public.text)
            self.assertNotIn("A < B", public.text)
            preview = "/admin/preview/" + draft["id"] + "/" + draft["work"]
            self.assertEqual(h.guest.get(preview, follow_redirects=False).status_code, 303)
            self.assertEqual(payload(h.client.get(preview))["item"]["payload"]["title"], "Private studio revision")

    def test_django_migration_adopts_an_existing_portfolio(self):
        with TemporaryDirectory() as tmp:
            h = Harness(tmp)
            image = h.upload()
            live = h.act(h.create("project", project("Saved edit", image)), "publish")
            draft = h.save(live, project("Newer title", image))
            env = dict(os.environ, DATA_DIR=tmp, DATABASE_URL=h.cfg.database_url, APP_ENV="development",
                       ASSET_STORE="files", MAIL_BACKEND="file", APP_SECRET="")
            for _ in range(2):
                subprocess.run([sys.executable, "manage.py", "migrate", "--noinput"], env=env,
                               capture_output=True, check=True)
            app = create_app(Settings(Path(tmp)))
            visitor = TestClient(app)
            self.assertEqual(visitor.get("/media/" + image + "/thumb").status_code, 200)
            data = payload(visitor.get("/edits/" + live["id"]))
            self.assertEqual(data["item"]["payload"]["title"], "Saved edit")
            with app.state.db.tx() as conn:
                saved = app.state.content.record(conn, live["id"])
                self.assertEqual((saved["live"], saved["work"]), (live["live"], draft["work"]))

    @skipUnless(os.name == "posix", "Railway uses Linux")
    def test_railway_health_host_is_limited_to_readiness(self):
        from ops.railway_web import create_application
        with TemporaryDirectory() as tmp:
            cfg = Settings(Path(tmp), production=True, origin="https://portfolio.example.test",
                           secret=secrets.token_bytes(32), mail="smtp", sender="test@example.test",
                           smtp_host="smtp.example.test", privacy_file="app/privacy.txt", approved_privacy=True)
            with patch("app.web.Settings.load", return_value=cfg):
                client = TestClient(create_application(), base_url=cfg.origin)
            self.assertEqual(client.get("/").status_code, 200)
            probe = {"Host": "healthcheck.railway.app"}
            self.assertEqual(client.get("/health/ready", headers=probe).json()["status"], "ready")
            for url in ("/", "/admin", "/api/login", "/health/live"):
                self.assertEqual(client.get(url, headers=probe, follow_redirects=False).status_code, 400)
            self.assertEqual(client.get("/health/ready", headers={"Host": "other.example.test"}).status_code, 400)
