"""Create encrypted snapshots and an independently rotated withdrawal ledger."""
import argparse,os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from app.core import Settings
from app.db import Database
from app.operations import backup, clean, export_markers

def maintain(cfg,snapshots,ledgers,key,ledger_only=False):
    db=Database(cfg);db.migrate()
    snapshots=Path(snapshots).resolve();ledgers=Path(ledgers).resolve()
    if snapshots==ledgers:raise ValueError("Use separate protected backup and removal ledger directories")
    for directory in (snapshots,ledgers):directory.mkdir(parents=True,exist_ok=True,mode=0o700)
    tag=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    if not ledger_only:
        backup(db,cfg,snapshots/("portfolio-"+tag+".acb"),key)
    export_markers(db,ledgers/("ledger-"+tag+".json"))
    if not ledger_only:
        (snapshots/"last-success").touch(mode=0o600)
        clean(db,cfg)
    cutoff=(datetime.now(timezone.utc)-timedelta(days=30)).timestamp()
    for directory,pattern in ((snapshots,"portfolio-*.acb"),(ledgers,"ledger-*.json")):
        files=sorted(directory.glob(pattern))
        for old in files[:-1]:
            if old.stat().st_mtime<cutoff:old.unlink()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--snapshots",required=True);p.add_argument("--ledgers",required=True);p.add_argument("--ledger-only",action="store_true")
    a=p.parse_args();maintain(Settings.load(),a.snapshots,a.ledgers,os.environ.get("BACKUP_KEY",""),a.ledger_only)
