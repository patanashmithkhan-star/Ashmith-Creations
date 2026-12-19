"""Direct links resolve in Django. React receives only data permitted for this request."""
from copy import deepcopy
from pathlib import Path
from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe
from app import views as fallback, release
from app.core import ROOT, fail
from app.schemas import EMPTY
from .runtime import csrf_cookie, owner, session_token


def page(request, screen, title, *, site=None, body="", admin=False, code=200, **props):
    services = request.portfolio
    preview = screen == "preview"
    private = admin or preview
    settings = site or {}
    analytics = services.cfg.analytics and not private and not session_token(request)
    csrf = services.identity.csrf(request.COOKIES.get("ac_csrf")) if private else ""
    boot = {"screen": screen, "site": settings, "analytics": analytics, "admin": admin,
            "phase2": release.ADDITIONAL_FILMS, **props}
    context = {"title": title, "boot": boot, "csrf": csrf, "private": private, "fallback": body,
               "version": fallback.STATIC_VERSION, "home": screen == "home", "admin": admin}
    response = render(request, "page.html", context, status=code)
    if private:
        csrf_cookie(response, request, csrf)
    return response


@require_safe
def home(request):
    app = request.portfolio
    with app.db.tx() as conn:
        site = app.content.settings(conn)
    return page(request, "home", "Portfolio", site=site, body=fallback.home_body(site))


@require_safe
def gallery(request, kind):
    app = request.portfolio
    cursor = request.GET.get("cursor", "")
    with app.db.tx() as conn:
        site = app.content.settings(conn)
        data = app.content.listing(conn, kind, cursor)
    return page(request, "gallery", fallback.KINDLABEL[kind], site=site, kind=kind, data=data,
                body=fallback.gallery_body(kind, data, cursor))


@require_safe
def detail(request, kind, id_):
    app = request.portfolio
    if kind == "film" and request.path != "/stark" and not release.ADDITIONAL_FILMS:
        fail(404, "This item is unavailable.")
    if kind == "film" and id_ == "stark" and request.path != "/stark":
        return HttpResponse(status=308, headers={"Location": "/stark"})
    with app.db.tx() as conn:
        item = app.content.detail(conn, id_, kind)
        site = app.content.settings(conn)
        extras = kind == "film" and release.ADDITIONAL_FILMS and bool(app.content.listing(conn, "film", limit=1)["items"])
    body = fallback.film_body(item, extras=extras) if kind == "film" else fallback.edit_body(item, site)
    return page(request, kind, item["payload"]["title"], site=site, item=item, moreFilms=extras, body=body)


@require_safe
def privacy(request):
    app = request.portfolio
    path = Path(app.cfg.privacy_file) if app.cfg.privacy_file else ROOT / "privacy.txt"
    notice = path.read_text(encoding="utf-8")
    with app.db.tx() as conn:
        site = app.content.settings(conn)
    return page(request, "privacy", "Privacy", site=site, notice=notice,
                body=fallback.head("Ashmith Creations", "Privacy") + fallback.textblock(notice))


@require_safe
def auth(request, mode):
    app = request.portfolio
    if mode == "login":
        with app.db.tx() as conn:
            if app.identity.session(conn, session_token(request), False):
                return HttpResponse(status=303, headers={"Location": "/admin"})
    return page(request, "auth", "Admin access", admin=True, mode=mode)


@require_safe
def dashboard(request):
    with owner(request) as conn:
        rows = request.portfolio.content.listing(conn, "all", admin=True)
    return page(request, "dashboard", "Publishing panel", admin=True, data=rows)


@require_safe
def inventory(request, kind):
    status = request.GET.get("status", "all")
    with owner(request) as conn:
        if kind not in EMPTY:
            fail(404, "Unknown content section.")
        data = request.portfolio.content.listing(conn, kind, request.GET.get("cursor", ""), True, status)
    return page(request, "inventory", "Manage " + fallback.KINDLABEL[kind], admin=True, kind=kind, data=data, status=status)


@require_safe
def editor(request, kind, id_):
    content = request.portfolio.content
    with owner(request) as conn:
        if kind not in EMPTY:
            fail(404, "Unknown content section.")
        if id_ == "new":
            if kind not in ("youtube", "instagram", "project") and not (kind == "film" and release.ADDITIONAL_FILMS):
                fail(403, "Creation is unavailable in this section.")
            record = None
            payload = deepcopy(EMPTY[kind])
            if kind == "instagram":
                payload["provider"] = kind
        else:
            record = content.record(conn, id_)
            if record["kind"] != kind:
                fail(404, "This item is unavailable.")
            payload = content.revision(conn, id_, record["work"])
    return page(request, "editor", "Edit " + fallback.KINDLABEL[kind], admin=True,
                kind=kind, record=record, payload=payload, maxBytes=request.portfolio.cfg.image_bytes)


@require_safe
def preview(request, id_, rev):
    content = request.portfolio.content
    with owner(request) as conn:
        record = content.record(conn, id_)
        payload = content.revision(conn, id_, rev)
        site = payload if record["kind"] == "settings" else content.settings(conn)
    return page(request, "preview", "Private preview", site=site, record=record,
                revision=rev, item={"id": id_, "kind": record["kind"], "payload": payload})


def error_page(request, status, message):
    title = "Content unavailable" if status == 404 else "Please try again"
    back = "/edits" if request.path.startswith("/edits/") else "/"
    extras = False
    if status == 404 and release.ADDITIONAL_FILMS and request.path == "/stark":
        app = request.portfolio
        with app.db.tx() as conn:
            extras = bool(app.content.listing(conn, "film", limit=1)["items"])
    body = fallback.head("Portfolio", title, back, "Edits" if back == "/edits" else "Home")
    body += fallback.empty(message, back) + ('<a href="/films">More films</a>' if extras else "")
    return page(request, "error", title, code=status, status=status, message=message,
                moreFilms=extras, back=back, body=body)
