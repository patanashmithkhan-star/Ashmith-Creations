import json
import logging
from urllib.parse import quote
from django.core.exceptions import DisallowedHost, RequestDataTooBig
from django.http import JsonResponse, HttpResponse
from django.utils.deprecation import MiddlewareMixin
from app import monitoring
from app.core import Problem, uid
from .runtime import canonical_host, client_ip, default_services

log = logging.getLogger("portfolio")
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       "font-src 'self'; connect-src 'self'; frame-src https://www.youtube-nocookie.com https://www.instagram.com; "
       "frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'self'")


def failure(request, status, message, field=None):
    if request.path.startswith(("/api/", "/media/", "/health/")):
        body = {"error": message, "correlation": getattr(request, "correlation", "")}
        if field:
            body["field"] = field
        response = JsonResponse(body, status=status)
    elif status == 401 and request.path.startswith("/admin"):
        response = HttpResponse(status=303, headers={"Location": "/admin/login?next=" + quote(request.path, safe="")})
    else:
        from .pages import error_page
        response = error_page(request, status, message)
    if status == 429:
        response["Retry-After"] = "60"
    return response


class PortfolioMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.portfolio = getattr(request, "scope", {}).get("portfolio") or default_services()
        request.correlation = uid()
        site = request.portfolio
        try:
            if not canonical_host(request):
                return JsonResponse({"error": "Unknown site host."}, status=400)
        except DisallowedHost:
            return JsonResponse({"error": "Unknown site host."}, status=400)
        limited = request.method == "GET" and not request.path.startswith(("/static/", "/health/", "/admin", "/api/admin/"))
        if limited and not site.limiter.allowed(site.cfg.mac("read", client_ip(request))):
            return failure(request, 429, "Too many reads. Please retry shortly.")
        return None

    def process_exception(self, request, exception):
        if isinstance(exception, Problem):
            return failure(request, exception.status, exception.message, exception.field)
        if isinstance(exception, RequestDataTooBig):
            return failure(request, 413, "The request exceeds the configured size limit.")
        from django.http import Http404
        if isinstance(exception, Http404):
            return failure(request, 404, "This item is unavailable.")
        log.error("request_failed correlation=%s category=%s", request.correlation, type(exception).__name__)
        return failure(request, 503, "The service is unavailable. Try again.")

    def process_response(self, request, response):
        response["X-Content-Type-Options"] = "nosniff"
        response["X-Frame-Options"] = "DENY"
        response["Referrer-Policy"] = "no-referrer" if request.path.startswith("/admin") else "strict-origin-when-cross-origin"
        response["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response["Content-Security-Policy"] = CSP
        response["X-Request-ID"] = getattr(request, "correlation", "")
        if request.path.startswith("/static/"):
            response["Cache-Control"] = "public, max-age=3600" if request.GET.get("v") or not request.path.endswith((".js", ".css")) else "no-cache"
        else:
            response["Cache-Control"] = "no-store, private"
        site = getattr(request, "portfolio", None)
        if site and site.cfg.production:
            response["Strict-Transport-Security"] = "max-age=31536000"
        operation = monitoring.category(request.path, request.method)
        if site and operation:
            status = response.status_code
            outcome = "server" if status >= 500 else "client" if status >= 400 else "ok"
            if outcome != "ok":
                log.warning(json.dumps({"event": operation, "outcome": outcome, "status": status, "correlation": request.correlation}))
            try:
                monitoring.count(site.db, operation, outcome)
            except Exception:
                log.warning("counter_unavailable correlation=%s", request.correlation)
        return response
