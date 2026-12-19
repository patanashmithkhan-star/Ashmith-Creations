"""ASGI entry point. Django owns routing, middleware, templates and API responses."""
import os
from django.core.asgi import get_asgi_application
from app.core import Settings
from portfolio.runtime import Services


class PortfolioApplication:
    def __init__(self, config):
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "portfolio.settings")
        self.django = get_asgi_application()
        self.state = Services(config)

    def openapi(self):
        from portfolio.api import contract
        return contract()

    async def __call__(self, scope, receive, send):
        if scope["type"] == "lifespan":
            while True:
                message = await receive()
                if message["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                elif message["type"] == "lifespan.shutdown":
                    await send({"type": "lifespan.shutdown.complete"})
                    return
        if scope["type"] != "http":
            return
        scope = {**scope, "portfolio": self.state}
        # Bound actual bytes, including uploads without a content-length header.
        limit = self.state.cfg.image_bytes if scope["path"] == "/api/uploads" else 512 * 1024
        received = 0

        async def bounded_receive():
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > limit:
                await send({"type": "http.response.start", "status": 413,
                            "headers": [(b"content-type", b"application/json"), (b"cache-control", b"no-store")]})
                await send({"type": "http.response.body", "body": b'{"error":"Request exceeds the size limit."}'})
                return {"type": "http.disconnect"}
            return message

        await self.django(scope, bounded_receive, send)


def create_app(cfg=None):
    return PortfolioApplication(cfg or Settings.load())
