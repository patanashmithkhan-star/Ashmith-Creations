"""Public reads and owner-only JSON operations for the React client."""
import json
from pathlib import Path

from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_GET, require_POST, require_http_methods
from pydantic import BaseModel, ConfigDict, ValidationError
from app import monitoring, release
from app.core import SECTIONS, fail
from app.identity import throttle
from app.schemas import Credentials, Draft, Forgot, Reset, Save, Transition
from .runtime import client_ip, csrf_cookie, operation_key, owner, session_token, verify_write


class AggregateEvent(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    name: str
    dimension: str


def parse(request, model):
    if request.content_type != "application/json":
        fail(415, "Send this request as JSON.")
    if len(request.body) > 512 * 1024:
        fail(413, "This request is too large.")
    try:
        return model.model_validate_json(request.body)
    except ValidationError as exc:
        first = exc.errors(include_input=False, include_url=False)[0]
        fail(422, "Check this field: " + first["msg"], ".".join(map(str, first["loc"])))


def version():
    return "2.0" if release.ADDITIONAL_FILMS else "1.0"


def contract():
    path = Path(__file__).resolve().parent.parent / "docs" / "openapi.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    doc["info"]["version"] = version()
    return doc


@require_GET
def openapi(request):
    return JsonResponse(contract())


@require_GET
def health(request, probe):
    if probe == "live":
        return JsonResponse({"status": "up"})
    with request.portfolio.db.tx() as conn:
        conn.execute("SELECT 1").fetchone()
    return JsonResponse({"status": "ready", "release": version()})


@require_GET
def home(request):
    site = request.portfolio
    with site.db.tx() as conn:
        return JsonResponse({"sections": SECTIONS, "settings": site.content.settings(conn)})


@require_GET
def collection(request, kind):
    site = request.portfolio
    with site.db.tx() as conn:
        return JsonResponse(site.content.listing(conn, kind, request.GET.get("cursor", "")))


@require_GET
def detail(request, id_):
    site = request.portfolio
    with site.db.tx() as conn:
        return JsonResponse(site.content.detail(conn, id_))


@require_GET
def media(request, id_, variant):
    site = request.portfolio
    private = request.GET.get("preview", "").lower() in ("true", "1")
    with site.db.tx() as conn:
        if private:
            site.identity.session(conn, session_token(request))
        site.assets.metadata(conn, id_, private)
        try:
            blob = site.assets.store.read(id_, variant)
        except (OSError, KeyError):
            fail(503, "Image temporarily unavailable.")
    return HttpResponse(blob, content_type="image/webp")


@require_POST
def event(request):
    site = request.portfolio
    if not site.cfg.analytics:
        fail(404, "This service is unavailable.")
    if session_token(request) or request.headers.get("X-Portfolio-Event") != "1" or request.headers.get("Origin") != site.cfg.origin:
        fail(403, "This action requires a public portfolio page.")
    if not site.limiter.allowed(site.cfg.mac("events", client_ip(request))):
        fail(429, "Please retry later.")
    form = parse(request, AggregateEvent)
    monitoring.business(site.db, form.name, form.dimension)
    return HttpResponse(status=204)


@require_GET
def session(request):
    csrf = request.portfolio.identity.csrf(request.COOKIES.get("ac_csrf"))
    response = JsonResponse({"csrf": csrf})
    csrf_cookie(response, request, csrf)
    return response


@require_POST
def login(request):
    verify_write(request)
    site = request.portfolio
    form = parse(request, Credentials)
    session_id = site.identity.login(form, client_ip(request))
    path = form.return_to
    if not (path == "/admin" or path.startswith("/admin/")) or any(c in path for c in ("\\", ":", "//", "?", "#", "..", "%")):
        path = "/admin"
    response = JsonResponse({"redirect": path})
    response.set_cookie("ac_session", session_id, max_age=site.cfg.lifetime,
                        secure=site.cfg.production, httponly=True, samesite="Strict")
    csrf_cookie(response, request, site.identity.csrf())
    return response


@require_POST
def logout(request):
    verify_write(request)
    identity = request.portfolio.identity
    identity.logout(session_token(request))
    response = JsonResponse({"redirect": "/admin/login"})
    response.delete_cookie("ac_session", path="/")
    csrf_cookie(response, request, identity.csrf())
    return response


@require_POST
def forgot(request):
    verify_write(request)
    form = parse(request, Forgot)
    request.portfolio.identity.forgot(form.email, client_ip(request), operation_key(request))
    return JsonResponse({"message": "If this address is eligible, a reset email will arrive shortly."})


@require_POST
def reset(request):
    verify_write(request)
    request.portfolio.identity.reset(parse(request, Reset), client_ip(request))
    return JsonResponse({"message": "Password updated. Sign in with your new password.", "redirect": "/admin/login"})


@require_http_methods(["GET", "POST"])
def records(request):
    content = request.portfolio.content
    with owner(request, write=request.method == "POST") as conn:
        if request.method == "POST":
            form = parse(request, Draft)
            result = content.create(conn, form.kind, form.payload, operation_key(request))
            return JsonResponse(result, status=201)
        params = request.GET
        return JsonResponse(content.listing(conn, params.get("kind", "all"), params.get("cursor", ""),
                                             admin=True, status=params.get("status", "all")))


@require_http_methods(["GET", "PUT"])
def record(request, id_):
    content = request.portfolio.content
    with owner(request, write=request.method == "PUT") as conn:
        if request.method == "PUT":
            form = parse(request, Save)
            return JsonResponse(content.save(conn, id_, form.kind, form.payload, form.version, operation_key(request)))
        item = content.record(conn, id_)
        return JsonResponse({**item, "payload": content.revision(conn, id_, item["work"])})


@require_GET
def preview(request, id_, rev):
    content = request.portfolio.content
    with owner(request) as conn:
        return JsonResponse({"record": content.record(conn, id_), "payload": content.revision(conn, id_, rev)})


@require_POST
def transition(request, id_, action):
    with owner(request, write=True) as conn:
        form = parse(request, Transition)
        result = request.portfolio.content.transition(conn, id_, action, form.version, form.revision, operation_key(request))
        return JsonResponse(result)


@require_POST
def upload(request):
    site = request.portfolio
    verify_write(request)
    site.identity.touch(session_token(request))
    throttle(site.db, site.cfg, "uploads", client_ip(request), 50, 3600)
    blob = request.body
    throttle(site.db, site.cfg, "upload-bytes", client_ip(request), site.cfg.upload_quota, 3600, len(blob))
    with owner(request, write=True) as conn:
        result = site.assets.upload(conn, blob, request.content_type, request.headers.get("X-File-Extension", ""),
                                    operation_key(request))
        return JsonResponse(result, status=201)


@require_GET
def upload_status(request, id_):
    with owner(request) as conn:
        return JsonResponse(request.portfolio.assets.metadata(conn, id_, True))
