
from io import BytesIO
from pathlib import Path
import re

from PIL import Image, ImageOps, UnidentifiedImageError

from .core import uid, now, digest, fail
from .content import keyed, audit
from . import release


class Storage:
    def __init__(self, cfg):
        self.cfg = cfg
        self.root = cfg.home / "private-images"
        self.root.mkdir(exist_ok=True, mode=0o700)
        self.s3 = None

        if cfg.store == "s3":
            import boto3
            from botocore.config import Config

            self.s3 = boto3.client(
                "s3",
                endpoint_url=cfg.endpoint or None,
                config=Config(
                    connect_timeout=4,
                    read_timeout=8,
                    retries={"max_attempts": 2},
                    s3={"addressing_style": "virtual"}
                )
            )

    def key(self, id_, variant):
        if not re.fullmatch(r"[a-f0-9]{32}", id_) or variant not in ("display", "thumb"):
            raise ValueError("Invalid derivative key")

        return "images/" + id_ + "/" + variant + ".webp"

    def put(self, id_, variant, blob):
        key = self.key(id_, variant)

        if self.s3:
            self.s3.put_object(
                Bucket=self.cfg.bucket,
                Key=key,
                Body=blob,
                ContentType="image/webp"
            )
            return

        dest = self.root / key
        dest.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        temp = dest.with_suffix("." + uid() + ".tmp")

        try:
            with temp.open("xb") as out:
                out.write(blob)
            temp.replace(dest)
        finally:
            temp.unlink(missing_ok=True)

    def read(self, id_, variant):
        if self.s3:
            response = self.s3.get_object(
                Bucket=self.cfg.bucket,
                Key=self.key(id_, variant)
            )
            with response["Body"] as stream:
                return stream.read()

        return (self.root / self.key(id_, variant)).read_bytes()

    def remove(self, id_):
        for variant in ("display", "thumb"):
            key = self.key(id_, variant)

            if self.s3:
                self.s3.delete_object(Bucket=self.cfg.bucket, Key=key)
            else:
                (self.root / key).unlink(missing_ok=True)


class Assets:
    def __init__(self, db, cfg):
        self.db, self.cfg = db, cfg
        self.store = Storage(cfg)

    def upload(self, c, blob, mime, ext, key):
        if len(blob) > self.cfg.image_bytes:
            fail(413, "The image exceeds the configured upload limit.")

        formats = {
            "image/jpeg": ("JPEG", {"jpg", "jpeg"}),
            "image/png": ("PNG", {"png"}),
            "image/webp": ("WEBP", {"webp"})
        }

        if mime not in formats or ext.lower().lstrip(".") not in formats[mime][1]:
            fail(422, "Choose a JPEG, PNG or WebP image with its matching file extension.", "image")

        def process():
            try:
                with Image.open(BytesIO(blob)) as original:
                    if original.format != formats[mime][0] or original.width * original.height > self.cfg.image_pixels:
                        fail(422, "Image format or dimensions are invalid.", "image")
                    original.verify()

                with Image.open(BytesIO(blob)) as original:
                    im = ImageOps.exif_transpose(original).convert(
                        "RGBA" if original.mode in ("RGBA", "LA") or "transparency" in original.info else "RGB"
                    )
                    im.info.clear()

            except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError):
                fail(422, "The file could not be decoded as a supported image.", "image")

            id_ = uid()
            w, h = im.size

            try:
                for variant, size in [("display", 1800), ("thumb", 500)]:
                    im.thumbnail((size, size))
                    out = BytesIO()
                    im.save(out, format="WEBP", quality=85, method=4)
                    self.store.put(id_, variant, out.getvalue())

                    if variant == "display":
                        n = out.tell()

            except Exception:
                self.store.remove(id_)
                raise

            c.execute(
                "INSERT INTO assets VALUES(?,'image/webp',?,?,?,?,'ready')",
                (id_, n, w, h, now())
            )

            audit(c, "image_ready", id_, correlation=key)

            return {
                "id": id_,
                "state": "ready",
                "width": w,
                "height": h,
                "size": n
            }

        return keyed(c, "owner:upload", key, [digest(blob), mime, ext.lower()], process)

    def metadata(self, c, id_, private):
        row = c.one(
            "SELECT id,state,width,height,size FROM assets WHERE id=? AND state='ready'",
            (id_,)
        )

        proof = (
            "SELECT p.record_id FROM revision_assets a "
            "JOIN pointers p ON p.live=a.revision_id "
            "JOIN records r ON r.id=p.record_id WHERE a.asset_id=?"
        )

        if not release.ADDITIONAL_FILMS:
            proof += " AND (r.kind<>'film' OR r.id='stark')"

        if not row or not private and not c.one(proof + " LIMIT 1", (id_,)):
            fail(404, "This image is unavailable.")

        return row
