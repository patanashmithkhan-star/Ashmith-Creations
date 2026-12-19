"""Run externally every five minutes or use --watch. Route structured incidents to the operator."""
import argparse,json,logging,os,time
from pathlib import Path
from urllib.request import urlopen
from datetime import datetime, timezone

def check(origin,read=urlopen):
    failed=[]
    for path in ("/","/admin/login","/static/monogram.svg","/health/ready"):
        try:
            with read(origin.rstrip("/")+path,timeout=6) as response:
                if response.status!=200 or not response.read(64):failed.append(path)
        except Exception:failed.append(path)
    return failed
def probe(origin,state,read=urlopen,publish=print,backup=None):
    previous=json.loads(state.read_text()) if state.exists() else {"failures":0}
    failed=check(origin,read)
    if backup is not None and (not backup.is_file() or time.time()-backup.stat().st_mtime>86400):
        failed.append("backup freshness")
    n=previous["failures"]+1 if failed else 0
    if n==3 or (n==0 and previous["failures"]>=3):
        publish(json.dumps({"event":"availability_alert" if n else "availability_recovered","time":datetime.now(timezone.utc).isoformat(),"checks":failed}))
    state.parent.mkdir(parents=True,exist_ok=True)
    pending=state.with_suffix(".next");pending.write_text(json.dumps({"failures":n}));pending.replace(state)
    return failed
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--origin",required=True);p.add_argument("--state",type=Path,required=True);p.add_argument("--watch",action="store_true");p.add_argument("--backup-heartbeat",type=Path)
    args=p.parse_args()
    while True:
        failures=probe(args.origin,args.state,backup=args.backup_heartbeat)
        if not args.watch:raise SystemExit(bool(failures))
        time.sleep(300)
