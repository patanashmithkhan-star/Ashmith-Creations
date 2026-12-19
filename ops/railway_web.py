"""Railway entry point for the web service with a dedicated image volume."""
import os
from pathlib import Path
import pwd
import sys
from urllib.parse import urlsplit

VOLUME = Path("/var/lib/portfolio")
PROBE_HOST = b"healthcheck.railway.app"


def create_application():
    from app.web import create_app

    portfolio = create_app()
    site_host = urlsplit(portfolio.state.cfg.origin).netloc.encode("ascii")
    probe_hosts = {PROBE_HOST, PROBE_HOST + b":" + os.environ.get("PORT", "8000").encode("ascii")}

    async def application(scope, receive, send):
        if (scope["type"] == "http" and scope["method"] == "GET"
                and scope["path"] == "/health/ready"):
            hosts = [value.lower() for name, value in scope["headers"] if name.lower() == b"host"]
            if len(hosts) == 1 and hosts[0] in probe_hosts:
                # Only the platform readiness GET passes the application's canonical-host check.
                headers = [(name, site_host if name.lower() == b"host" else value)
                           for name, value in scope["headers"]]
                scope = {**scope, "headers": headers}
        await portfolio(scope, receive, send)

    return application


def prepare_volume():
    if (os.environ.get("RAILWAY_VOLUME_MOUNT_PATH") != str(VOLUME)
            or os.environ.get("DATA_DIR", str(VOLUME)) != str(VOLUME)
            or VOLUME.is_symlink() or not VOLUME.is_dir()):
        raise SystemExit("Attach the web volume at /var/lib/portfolio and set DATA_DIR to the same path.")
    account = pwd.getpwnam("portfolio")
    if os.geteuid() == 0:
        # Only the dedicated mount's top directory needs ownership adjustment.
        os.chown(VOLUME, account.pw_uid, account.pw_gid)
        os.chmod(VOLUME, 0o700)
        os.setgroups([])
        os.setgid(account.pw_gid)
        os.setuid(account.pw_uid)
    if os.geteuid() != account.pw_uid or not os.access(VOLUME, os.W_OK | os.X_OK):
        raise SystemExit("The portfolio user needs write access to the web volume.")


def main():
    if not os.environ.get("DATABASE_URL", "").startswith(("postgresql://", "postgres://")):
        raise SystemExit("Select the private PostgreSQL DATABASE_URL reference on web and worker.")
    prepare_volume()
    os.umask(0o077)
    os.execv(sys.executable, [
        sys.executable, "-m", "uvicorn", "ops.railway_web:create_application", "--factory",
        "--host", "0.0.0.0", "--port", os.environ.get("PORT", "8000"),
        "--no-access-log", "--no-proxy-headers",
    ])


if __name__ == "__main__":
    main()
