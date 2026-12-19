"""First-run setup and local server for the self-contained desktop download."""
from getpass import getpass
import os
import subprocess
import sys

from .core import Problem, Settings
from .db import Database
from .identity import Identity, valid_email, valid_password


def local_owner(db, config):
    with db.tx() as conn:
        if conn.one("SELECT id FROM admins"):
            return
    print("First run. Create your local admin account or press Enter to browse only.")
    while True:
        email = input("Admin email: ").strip()
        if not email:
            return
        try:
            email = valid_email(email)
            password = getpass("Choose a passphrase (15 to 256 characters): ")
            valid_password(password)
            if password != getpass("Type the same passphrase again: "):
                print("The two passphrases differ. Please try again.")
                continue
            Identity(db, config).provision(email, password)
            print("Local admin created.")
            return
        except Problem as problem:
            print(problem.message)


def main():
    if os.environ.get("APP_ENV") == "production" or os.environ.get("DATABASE_URL"):
        raise SystemExit("The local launcher uses SQLite. Use the server commands in README.md for a configured database.")
    os.environ.update(APP_ORIGIN="http://127.0.0.1:8000", MAIL_BACKEND="file", ASSET_STORE="files")
    config = Settings.load()
    if (config.home / "RESTORE_REQUIRES_REVIEW").exists():
        raise SystemExit("This restored data directory is waiting for review.")
    subprocess.run([sys.executable, "manage.py", "migrate", "--noinput", "--verbosity", "0"], check=True)
    local_owner(Database(config), config)
    print("\nWebsite    " + config.origin + "/")
    print("Admin      " + config.origin + "/admin")
    print("Reset emails are saved locally in", config.home / "mailbox")
    print("Leave this terminal open. Press Ctrl+C to stop.\n", flush=True)
    import uvicorn
    with subprocess.Popen([sys.executable, "-m", "app.manage", "worker"]) as worker:
        try:
            uvicorn.run("app.asgi:app", host="127.0.0.1", port=8000, access_log=False, proxy_headers=False)
        finally:
            worker.terminate()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
