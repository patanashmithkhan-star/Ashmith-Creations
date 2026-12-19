import argparse, getpass, json, os, time
from pathlib import Path
from .core import Settings, Problem,now
from .db import Database
from .identity import Identity
from .mail import run_one
from .operations import backup,restore,export_markers,erase_record,clean
from .content import audit,marker

def main():
    parser=argparse.ArgumentParser(description="Ashmith Creations administration")
    commands=parser.add_subparsers(dest="command",required=True)
    for name in ("migrate","check","clean","openapi","release-reviewed-restore","metrics"):commands.add_parser(name)
    for name in ("provision","recover"):
        cmd=commands.add_parser(name);cmd.add_argument("--email",required=True)
        cmd.add_argument("--prompt-password",action="store_true",help="Set an initial passphrase at a private terminal")
    commands.add_parser("disable")
    cmd=commands.add_parser("worker");cmd.add_argument("--once",action="store_true")
    cmd=commands.add_parser("backup");cmd.add_argument("file")
    cmd=commands.add_parser("markers");cmd.add_argument("file")
    cmd=commands.add_parser("restore");cmd.add_argument("file");cmd.add_argument("--into",required=True);cmd.add_argument("--markers",required=True)
    cmd=commands.add_parser("erase");cmd.add_argument("record");cmd.add_argument("--confirmed-record",required=True)
    cmd=commands.add_parser("import-reviewed");cmd.add_argument("--from-directory",required=True)
    cmd=commands.add_parser("where-used");cmd.add_argument("asset")
    args=parser.parse_args()
    try:
        cfg=Settings.load();db=Database(cfg);db.migrate()
        if args.command=="release-reviewed-restore":
            hold=cfg.home/"RESTORE_REQUIRES_REVIEW"
            if not hold.is_file():raise ValueError("This is not a quarantined restore")
            with db.tx(True) as c:
                if not c.one("SELECT id FROM admins WHERE enabled=1"):raise ValueError("Recover the verified owner first")
                audit(c,"restore_reviewed",actor=None)
            hold.unlink();print("Restore review recorded.");return
        if args.command=="metrics":
            from .monitoring import report
            print(json.dumps(report(db),indent=2));return
        if args.command=="migrate":print("Schema is current.");return
        if args.command=="openapi":
            from .web import create_app
            print(json.dumps(create_app(cfg).openapi(),indent=2));return
        if args.command=="check":
            with db.tx() as c:
                print("Database reachable. Production configuration", "active." if cfg.production else "pending.")
                print("Admin provisioned:",bool(c.one("SELECT id FROM admins WHERE enabled=1")))
                print("Approved privacy notice configured:",bool(cfg.approved_privacy and cfg.privacy_file and Path(cfg.privacy_file).is_file()))
            return
        if args.command=="import-reviewed":
            from .promotion import copy_reviewed
            copy_reviewed(args.from_directory,cfg);print("Reviewed data copied to the fresh target.");return
        if args.command=="where-used":
            with db.tx() as c:
                print(json.dumps(c.all("SELECT DISTINCT v.record_id, CASE WHEN p.live=v.id THEN 1 ELSE 0 END AS is_live FROM revision_assets a JOIN revisions v ON v.id=a.revision_id JOIN pointers p ON p.record_id=v.record_id WHERE a.asset_id=?",(args.asset,)),indent=2))
            return
        if args.command=="backup":backup(db,cfg,args.file,os.environ["BACKUP_KEY"]);return
        if args.command=="markers":export_markers(db,args.file);return
        if args.command=="restore":restore(args.file,args.into,os.environ["BACKUP_KEY"],args.markers);print("Isolated restore complete. Review required.");return
        if args.command=="clean":clean(db,cfg);return
        if args.command=="erase":
            if args.record!=args.confirmed_record:raise ValueError("Record confirmation must match")
            erase_record(db,cfg,args.record);return
        identity=Identity(db,cfg)
        if args.command=="disable":
            with db.tx(True) as c:
                c.execute("UPDATE admins SET enabled=0, epoch=epoch+1");c.execute("DELETE FROM sessions");c.execute("DELETE FROM tokens")
                marker(c,"owner","revoke");audit(c,"admin_disabled",actor=None)
            return
        if args.command in ("provision","recover"):
            password=getpass.getpass("Initial passphrase: ") if args.prompt_password else None
            if args.command=="provision":identity.provision(args.email,password)
            else:
                from .identity import valid_email,valid_password,password_hash
                import secrets
                address=valid_email(args.email)
                if password:valid_password(password)
                with db.tx(True) as c:
                    if not c.one("SELECT id FROM admins"):raise ValueError("Provision an account first")
                    c.execute("UPDATE admins SET email=?,enabled=1,epoch=epoch+1,password_hash=?",(address,password_hash(password or secrets.token_urlsafe(50))))
                    c.execute("DELETE FROM sessions");c.execute("DELETE FROM tokens")
                    if not password:identity.enqueue(c,address)
                    marker(c,"owner","revoke");audit(c,"admin_recovered",actor=None)
            print("Account configured."+(" Initial password set." if password else " Run the mail worker to deliver the one-time link."));return
        if args.command=="worker":
            while True:
                did_work=run_one(identity)
                if args.once and not did_work:break
                if not did_work:time.sleep(3)
    except (Problem, ValueError,KeyError) as err:
        parser.exit(1,"Operation could not complete: "+str(err)+"\n")
if __name__=="__main__":main()
