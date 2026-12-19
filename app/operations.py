"""Offline owner/operator operations. Backups use a separate 32-byte key."""
from base64 import urlsafe_b64decode
from pathlib import Path
from tempfile import TemporaryDirectory
import io,json,os,shutil,zipfile,logging
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from .core import Settings,now,uid,dump,fail
from .db import Database
from .assets import Storage
from .content import marker,audit
TABLES=("admins","sessions","tokens","mail_jobs","film_slots","records","revisions","pointers","assets","revision_assets","receipts","audit","markers","rate_buckets","public_counters")
def protected_open(path):
    return os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb")
def transform(source,target,key,decrypt=False):
    """Authenticate the full file before the caller uses any decrypted bytes."""
    secret=urlsafe_b64decode(key)
    if len(secret)!=32:raise ValueError("BACKUP_KEY must encode 32 random bytes")
    with open(source,"rb") as src,protected_open(target) as dst:
        if decrypt:
            if src.read(4)!=b"ACB1":raise ValueError("Unknown backup format")
            iv=src.read(12);src.seek(-16,2);length=src.tell()-16;tag=src.read(16);src.seek(16)
            ctx=Cipher(algorithms.AES(secret),modes.GCM(iv,tag)).decryptor()
        else:
            iv=os.urandom(12);dst.write(b"ACB1"+iv);length=os.fstat(src.fileno()).st_size
            ctx=Cipher(algorithms.AES(secret),modes.GCM(iv)).encryptor()
        while length:
            block=src.read(min(length,1<<20))
            if not block:raise ValueError("Backup is truncated")
            dst.write(ctx.update(block));length-=len(block)
        dst.write(ctx.finalize())
        if not decrypt:dst.write(ctx.tag)
def backup(db,cfg,dest,key):
    dest=Path(dest);dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():raise ValueError("Choose a new backup filename")
    store=Storage(cfg)
    with TemporaryDirectory() as tmp:
        raw=Path(tmp)/"snapshot.zip"
        with db.tx() as c,zipfile.ZipFile(raw,"w",zipfile.ZIP_DEFLATED) as bundle:
            for table in TABLES:
                bundle.writestr("tables/"+table+".json",dump(c.all("SELECT * FROM "+table)))
            for asset in c.all("SELECT id FROM assets WHERE state='ready'"):
                for variant in ("display","thumb"):
                    bundle.writestr("images/"+asset["id"]+"/"+variant+".webp",store.read(asset["id"],variant))
        try:transform(raw,dest,key)
        except Exception:
            dest.unlink(missing_ok=True);raise
def export_markers(db,dest):
    with db.tx() as c:rows=c.all("SELECT * FROM markers ORDER BY at,id")
    # Use an independently protected destination. Do not publish this file.
    with protected_open(dest) as out:out.write(dump(rows).encode())
def remove_record(c,id_):
    rec=c.one("SELECT kind FROM records WHERE id=?",(id_,))
    if not rec:return set()
    refs={r["asset_id"] for r in c.all("SELECT DISTINCT ra.asset_id FROM revision_assets ra JOIN revisions v ON v.id=ra.revision_id WHERE v.record_id=?",(id_,))}
    c.execute("DELETE FROM pointers WHERE record_id=?",(id_,))
    c.execute("DELETE FROM revisions WHERE record_id=?",(id_,))
    if id_ in ("site","stark"):
        rev=uid();payload={} if id_=="site" else {"title":"Stark","synopsis":"","characters":[],"trailers":[]}
        c.execute("UPDATE records SET first_pub=NULL,version=version+1 WHERE id=?",(id_,))
        c.execute("INSERT INTO revisions VALUES(?,?,?,?,?,?)",(rev,id_,1,None,now(),dump(payload)))
        c.execute("INSERT INTO pointers(record_id,work) VALUES(?,?)",(id_,rev))
    else:c.execute("DELETE FROM records WHERE id=?",(id_,))
    c.execute("DELETE FROM receipts WHERE scope LIKE ?",("%:"+id_,))
    return refs
def erase_record(db,cfg,id_):
    purged=[]
    with db.tx(True) as c:
        if not c.one("SELECT id FROM records WHERE id=?",(id_,)):fail(404,"Record unavailable.")
        for asset in remove_record(c,id_):
            if not c.one("SELECT asset_id FROM revision_assets WHERE asset_id=? LIMIT 1",(asset,)):
                c.execute("UPDATE assets SET state='purged' WHERE id=?",(asset,));purged.append(asset);marker(c,asset,"erase_asset")
        marker(c,id_,"erase");audit(c,"verified_erasure",id_,actor=None)
    for asset in purged:Storage(cfg).remove(asset)
def restore(source,directory,key,ledger):
    target=Path(directory)
    if target.exists() and any(target.iterdir()):raise ValueError("Restore requires a fresh isolated directory")
    target.mkdir(parents=True,exist_ok=True,mode=0o700)
    with TemporaryDirectory() as tmp:
        raw=Path(tmp)/"snapshot.zip";transform(source,raw,key,True)
        events=json.loads(Path(ledger).read_text())
        cfg=Settings(target);db=Database(cfg);db.migrate();store=Storage(cfg)
        # If any step fails this new directory remains quarantined.
        hold=target/"RESTORE_REQUIRES_REVIEW";hold.write_text("Check withdrawals, mailbox, contact and admin access before promotion.\n")
        with zipfile.ZipFile(raw) as bundle,db.tx(True) as c:
            recorded={row["id"]:row for row in events}
            snapshot_events=json.loads(bundle.read("tables/markers.json"))
            if any(recorded.get(row["id"])!=row for row in snapshot_events):
                raise ValueError("Removal ledger is older than this snapshot or belongs to a different site")
            for table in reversed(TABLES):c.execute("DELETE FROM "+table)
            for table in TABLES:
                for row in json.loads(bundle.read("tables/"+table+".json")):
                    columns=tuple(row)
                    import re
                    if not all(re.fullmatch(r"[a-z_]+",s) for s in columns):raise ValueError("Invalid backup column")
                    c.execute("INSERT INTO "+table+"("+",".join(columns)+") VALUES("+",".join("?" for _ in row)+")",row.values())
            for asset in c.all("SELECT id FROM assets WHERE state='ready'"):
                for variant in ("display","thumb"):store.put(asset["id"],variant,bundle.read("images/"+asset["id"]+"/"+variant+".webp"))
            for event in events:
                if c.one("SELECT id FROM markers WHERE id=?",(event["id"],)):continue
                action=event["action"];id_=event["target"]
                if action=="erase":remove_record(c,id_)
                elif action=="erase_asset":
                    c.execute("UPDATE assets SET state='purged' WHERE id=?",(id_,));store.remove(id_)
                elif action=="unpublish":
                    c.execute("UPDATE pointers SET live=NULL WHERE record_id=?",(id_,))
                elif action in ("publish","restore"):
                    rev=event["revision_id"]
                    present=c.one("SELECT id FROM revisions WHERE record_id=? AND id=?",(id_,rev))
                    if present:c.execute("UPDATE pointers SET live=?,previous=? WHERE record_id=?",(rev,rev,id_))
                    else:c.execute("UPDATE pointers SET live=NULL WHERE record_id=?",(id_,))
                c.execute("INSERT INTO markers VALUES(?,?,?,?,?)",(event["id"],event["at"],id_,action,event["revision_id"]))
            c.execute("DELETE FROM sessions");c.execute("DELETE FROM mail_jobs");c.execute("DELETE FROM tokens")
            c.execute("UPDATE admins SET enabled=0,epoch=epoch+1")
    return cfg
def clean(db,cfg):
    with db.tx(True) as c:
        t=now()
        c.execute("DELETE FROM sessions WHERE expires_at<? OR seen_at<?",(t-86400,t-cfg.idle-86400))
        c.execute("DELETE FROM tokens WHERE expires_at<? OR consumed_at<?",(t-86400,t-86400))
        c.execute("DELETE FROM audit WHERE at<?",(t-90*86400,))
        c.execute("DELETE FROM receipts WHERE created_at<? AND scope NOT LIKE 'owner:create:%' AND scope<>'owner:upload'",(t-86400,))
        c.execute("DELETE FROM rate_buckets WHERE expires_at<=?",(t,))
        stale=c.all("SELECT id FROM assets a WHERE state='purged' OR (created_at<? AND NOT EXISTS(SELECT 1 FROM revision_assets ra WHERE ra.asset_id=a.id))",(t-7*86400,))
        for row in stale:c.execute("UPDATE assets SET state='purged' WHERE id=?",(row["id"],))
    storage=Storage(cfg)
    for row in stale:storage.remove(row["id"])
    if storage.s3:
        import re
        paginator=storage.s3.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=cfg.bucket,Prefix="images/"):
            for blob in page.get("Contents",[]):
                match=re.fullmatch(r"images/([a-f0-9]{32})/(?:display|thumb)\.webp",blob["Key"])
                if match and blob["LastModified"].timestamp()<t-7*86400:
                    with db.tx() as c:found=c.one("SELECT state FROM assets WHERE id=?",(match[1],))
                    if not found or found["state"]=="purged":storage.remove(match[1])
    else:
        for folder in (storage.root/"images").glob("*"):
            if folder.stat().st_mtime<t-7*86400:
                with db.tx() as c:found=c.one("SELECT state FROM assets WHERE id=?",(folder.name,))
                if not found or found["state"]=="purged":shutil.rmtree(folder)
    if cfg.mail=="file":
        for f in (cfg.home/"mailbox").glob("*.eml"):
            if f.stat().st_mtime<t-cfg.reset_ttl:f.unlink(missing_ok=True)
