from contextlib import contextmanager
from functools import lru_cache
from urllib.parse import urlsplit
from app import monitoring
from app.assets import Assets
from app.content import Content
from app.core import Settings, fail
from app.db import Database
from app.identity import Identity


class Services:
    def __init__(self, cfg):
        if (cfg.home / "RESTORE_REQUIRES_REVIEW").exists():
            raise ValueError("Restored data is quarantined pending operator review.")
        self.cfg = cfg
        self.db = Database(cfg)
        self.db.migrate()
        self.identity = Identity(self.db, cfg)
        self.content = Content(self.db)
        self.assets = Assets(self.db, cfg)
        self.limiter = monitoring.ReadLimiter(cfg.read_limit)


@lru_cache(maxsize=1)
def default_services():
    return Services(Settings.load())


def session_token(request):
    return request.COOKIES.get("ac_session", "")


def client_ip(request):
    return request.META.get("REMOTE_ADDR") or "local"


def operation_key(request):
    return request.headers.get("X-Operation-Key", "")


def verify_write(request):
    site = request.portfolio
    origin = request.headers.get("Origin")
    allowed = {site.cfg.origin}
    if not site.cfg.production:
        allowed.update((scheme + "://" + request.get_host()) for scheme in ("http", "https"))
    if (origin and origin.rstrip("/") not in allowed) or request.headers.get("Sec-Fetch-Site") == "cross-site":
        fail(403, "This request must come from the portfolio.")
    site.identity.check_csrf(request.COOKIES.get("ac_csrf", ""), request.headers.get("X-CSRF-Token", ""))


def csrf_cookie(response, request, value):
    response.set_cookie("ac_csrf", value, secure=request.portfolio.cfg.production,
                        httponly=True, samesite="Strict", path="/")


@contextmanager
def owner(request, write=False):
    if write:
        verify_write(request)
    site = request.portfolio
    token = session_token(request)
    site.identity.touch(token)
    with site.db.tx(write) as conn:
        site.identity.session(conn, token)
        yield conn


def canonical_host(request):
    cfg = request.portfolio.cfg
    return not cfg.production or urlsplit("//" + request.get_host()).hostname == urlsplit(cfg.origin).hostname
