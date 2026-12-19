"""Copy reviewed recovery data into a newly provisioned, unused target."""
from pathlib import Path
from .assets import Storage
from .content import audit
from .core import Settings
from .db import Database
from .operations import TABLES

def copy_reviewed(source_home,dest):
    source_home=Path(source_home).resolve()
    if source_home==dest.home or not (source_home/"portfolio.sqlite3").is_file():
        raise ValueError("Choose the separate directory of a reviewed portable restore")
    if (source_home/"RESTORE_REQUIRES_REVIEW").exists():raise ValueError("Release the reviewed restore first")
    source=Settings(source_home);old=Database(source);new=Database(dest);new.migrate()
    old_store=Storage(source);new_store=Storage(dest)
    with old.tx() as original,new.tx(True) as c:
        if not original.one("SELECT id FROM admins WHERE enabled=1"):
            raise ValueError("Recover the verified owner with a private passphrase first")
        if not original.one("SELECT id FROM audit WHERE action='restore_reviewed' LIMIT 1"):
            raise ValueError("A recorded restore review is required")
        if original.one("SELECT id FROM mail_jobs WHERE envelope IS NOT NULL LIMIT 1"):
            raise ValueError("Finish the recovery mailbox operation first")
        if c.one("SELECT id FROM admins") or c.one("SELECT id FROM audit") or c.one("SELECT id FROM assets") or c.one("SELECT id FROM records WHERE id NOT IN ('site','stark') OR version<>1"):
            raise ValueError("The target already contains data. Choose a new database and an empty private storage namespace.")
        for table in reversed(TABLES):c.execute("DELETE FROM "+table)
        for table in TABLES:
            if table in ("sessions","tokens","mail_jobs","rate_buckets"):continue
            for row in original.all("SELECT * FROM "+table):
                keys=list(row)
                c.execute("INSERT INTO "+table+"("+",".join(keys)+") VALUES("+",".join("?" for _ in keys)+")",row.values())
        for asset in original.all("SELECT id FROM assets WHERE state='ready'"):
            for variant in ("thumb","display"):
                new_store.put(asset["id"],variant,old_store.read(asset["id"],variant))
        audit(c,"reviewed_restore_copied",actor=None)
