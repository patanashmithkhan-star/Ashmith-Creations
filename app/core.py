from dataclasses import dataclass, field
from pathlib import Path
import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
KINDS = ("film", "youtube", "instagram", "project", "settings")
SECTIONS = ("stark", "youtube", "instagram", "edits")

class Problem(Exception):
    def __init__(self, status, message, field=None):
        super().__init__(message)
        self.status, self.message, self.field = status, message, field

def fail(status, text, field=None):
    raise Problem(status, text, field)

def now():
    return int(time.time())

def uid():
    return secrets.token_hex(16)

def dump(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def digest(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode()).hexdigest()

@dataclass
class Settings:
    home: Path
    origin: str = "http://127.0.0.1:8000"
    database_url: str = field(default="", repr=False)
    production: bool = False
    secret: bytes = field(default=b"", repr=False)
    idle: int = 1800
    lifetime: int = 43200
    reset_ttl: int = 1800
    image_bytes: int = 8 * 1024 * 1024
    image_pixels: int = 24_000_000
    store: str = "files"
    mail: str = "file"
    bucket: str = ""
    endpoint: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = field(default="", repr=False)
    sender: str = ""
    privacy_file: str = ""
    approved_privacy: bool = False
    demo: bool = False
    analytics: bool = False
    read_limit: int = 1200
    upload_quota: int = 100*1024*1024

    def __post_init__(self):
        self.home = Path(self.home).resolve()
        self.home.mkdir(parents=True, exist_ok=True, mode=0o700)
        if not self.database_url:
            self.database_url = "sqlite:///" + str(self.home/"portfolio.sqlite3")
        self.origin = self.origin.rstrip("/")
        location = urlsplit(self.origin)
        if location.scheme not in ("http", "https") or not location.hostname or location.path or location.query or location.fragment or location.username:
            raise ValueError("APP_ORIGIN must be an absolute origin")
        if self.production:
            if not self.secret or location.scheme != "https" or self.mail != "smtp" or self.demo:
                raise ValueError("Production requires HTTPS, APP_SECRET, SMTP and demo disabled")
            if not (self.approved_privacy and self.privacy_file and Path(self.privacy_file).is_file() and Path(self.privacy_file).read_text().strip()):
                raise ValueError("Production requires a reviewed privacy notice")
        if min(self.idle,self.lifetime,self.reset_ttl,self.image_bytes,self.image_pixels,self.read_limit,self.upload_quota)<1:
            raise ValueError("Limits must be positive")
        if self.store not in ("files","s3") or self.mail not in ("smtp","file"):
            raise ValueError("Unknown storage or mail backend")
        if self.store=="s3" and not self.bucket:
            raise ValueError("S3_BUCKET is required")
        if self.mail=="smtp" and not (self.smtp_host and self.sender):
            raise ValueError("SMTP_HOST and MAIL_FROM are required")
        if not self.secret:
            path=self.home/"development.key"
            if not path.exists():
                staged=path.with_suffix("."+secrets.token_hex(12)+".tmp")
                try:
                    with os.fdopen(os.open(staged,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),"wb") as f:
                        f.write(secrets.token_bytes(32))
                    try:os.link(staged,path)
                    except FileExistsError:pass
                finally:staged.unlink(missing_ok=True)
            self.secret=path.read_bytes()
        if len(self.secret)!=32:
            raise ValueError("APP_SECRET must encode 32 random bytes")
    @classmethod
    def load(cls):
        env=os.environ
        def flag(key):return env.get(key,"").lower() in ("1","true","yes")
        sec=env.get("APP_SECRET","")
        return cls(home=Path(env.get("DATA_DIR",".data")),origin=env.get("APP_ORIGIN","http://127.0.0.1:8000"),
            database_url=env.get("DATABASE_URL",""),production=env.get("APP_ENV")=="production",
            secret=base64.urlsafe_b64decode(sec) if sec else b"",store=env.get("ASSET_STORE","files"),mail=env.get("MAIL_BACKEND","file"),
            bucket=env.get("S3_BUCKET",""),endpoint=env.get("S3_ENDPOINT",""),smtp_host=env.get("SMTP_HOST",""),smtp_port=int(env.get("SMTP_PORT",587)),
            smtp_user=env.get("SMTP_USER",""),smtp_password=env.get("SMTP_PASSWORD",""),sender=env.get("MAIL_FROM",""),
            privacy_file=env.get("PRIVACY_FILE",""),approved_privacy=flag("PRIVACY_APPROVED"),demo=flag("DEV_SHOWCASE"),analytics=flag("ENABLE_AGGREGATES"),read_limit=int(env.get("READ_LIMIT_PER_MINUTE",1200)),upload_quota=int(env.get("UPLOAD_BYTES_PER_HOUR",104857600)),
            idle=int(env.get("SESSION_IDLE_SECONDS",1800)),lifetime=int(env.get("SESSION_MAX_SECONDS",43200)),
            reset_ttl=int(env.get("RESET_SECONDS",1800)),image_bytes=int(env.get("IMAGE_MAX_BYTES",8388608)),image_pixels=int(env.get("IMAGE_MAX_PIXELS",24000000)))
    def mac(self, purpose, value):
        return hmac.new(self.secret,(purpose+"\0"+value).encode(),hashlib.sha256).hexdigest()
