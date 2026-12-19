from mimetypes import guess_type
from django.http import Http404, HttpResponse
from django.urls import path, re_path
from django.views.decorators.http import require_safe
from django.views.decorators.gzip import gzip_page
from app.core import ROOT
from . import api, pages
from .middleware import failure


@require_safe
@gzip_page
def static_file(request, resource):
    root = ROOT / "static"
    asset = (root / resource).resolve()
    if not asset.is_relative_to(root) or not asset.is_file() or asset.suffix not in {".css", ".js", ".svg", ".webp", ".woff2"}:
        raise Http404
    mime = {".js": "text/javascript", ".webp": "image/webp", ".woff2": "font/woff2"}.get(asset.suffix)
    return HttpResponse(asset.read_bytes(), content_type=mime or guess_type(resource)[0])


def handler404(request, exception):
    return failure(request, 404, "This item is unavailable.")


urlpatterns = [
    path("", pages.home, name="home"),
    path("stark", pages.detail, {"id_": "stark", "kind": "film"}, name="stark"),
    path("youtube", pages.gallery, {"kind": "youtube"}, name="youtube"),
    path("instagram", pages.gallery, {"kind": "instagram"}, name="instagram"),
    path("edits", pages.gallery, {"kind": "project"}, name="edits"),
    path("edits/<str:id_>", pages.detail, {"kind": "project"}, name="project"),
    path("privacy", pages.privacy, name="privacy"),
    re_path(r"^admin/(?P<mode>login|forgot|reset)$", pages.auth),
    path("admin", pages.dashboard),
    path("admin/settings", pages.editor, {"kind": "settings", "id_": "site"}),
    path("admin/content/<str:kind>", pages.inventory),
    path("admin/content/<str:kind>/<str:id_>", pages.editor),
    path("admin/preview/<str:id_>/<str:rev>", pages.preview),
    path("api/home", api.home),
    path("api/sections/<str:kind>", api.collection),
    path("api/content/<str:id_>", api.detail),
    path("api/events", api.event),
    path("api/session", api.session),
    path("api/login", api.login),
    path("api/logout", api.logout),
    path("api/forgot", api.forgot),
    path("api/reset", api.reset),
    path("api/admin/records", api.records),
    path("api/admin/records/<str:id_>", api.record),
    path("api/admin/records/<str:id_>/<str:action>", api.transition),
    path("api/admin/preview/<str:id_>/<str:rev>", api.preview),
    path("api/uploads", api.upload),
    path("api/uploads/<str:id_>", api.upload_status),
    re_path(r"^media/(?P<id_>[^/]+)/(?P<variant>thumb|display)$", api.media),
    re_path(r"^health/(?P<probe>live|ready)$", api.health),
    path("openapi.json", api.openapi),
    path("static/<path:resource>", static_file),
]
urlpatterns += [
    path("films", pages.gallery, {"kind": "film"}),
    path("films/<str:id_>", pages.detail, {"kind": "film"}),
]
