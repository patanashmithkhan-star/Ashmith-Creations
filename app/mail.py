from email.message import EmailMessage
from email.utils import make_msgid
from pathlib import Path
from urllib.parse import urlsplit
import json, logging, os, smtplib, ssl
from .core import now
from .content import audit
from .monitoring import increment
LOG=logging.getLogger("portfolio")
def deliver(config,id_,entry):
    m=EmailMessage()
    m["To"]=entry["to"];m["From"]=config.sender or "portfolio@localhost.invalid"
    m["Subject"]="Reset your Ashmith Creations password"
    m["Message-ID"]="<"+id_+"@"+urlsplit(config.origin).hostname+">"
    m.set_content("Use this private link to choose your admin password:\n\n"+entry["url"]+"\n\nIt expires after "+str(config.reset_ttl//60)+" minutes. If you did not request this, you can ignore this email.")
    if config.mail=="file":
        directory=config.home/"mailbox";directory.mkdir(exist_ok=True,mode=0o700)
        path=directory/(id_+".eml")
        try:fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        except FileExistsError:return
        with os.fdopen(fd,"wb") as f:f.write(m.as_bytes())
        return
    with smtplib.SMTP(config.smtp_host,config.smtp_port,timeout=8) as client:
        client.starttls(context=ssl.create_default_context())
        if config.smtp_user:client.login(config.smtp_user,config.smtp_password)
        client.send_message(m)
def run_one(identity,transport=deliver):
    db,cfg=identity.db,identity.cfg
    with db.tx(True) as c:
        c.execute("UPDATE mail_jobs SET state='failed',envelope=NULL WHERE envelope IS NOT NULL AND expires_at<=?",(now(),))
        row=c.one("SELECT j.* FROM mail_jobs j JOIN tokens t ON j.token_ref=t.digest JOIN admins a ON a.id=t.admin_id WHERE j.state='queued' AND j.next_at<=? AND j.expires_at>? AND t.consumed_at IS NULL AND a.enabled=1 ORDER BY j.next_at,j.id LIMIT 1",(now(),now()))
        if not row:return False
        # Claim before network I/O. Uncertain deliveries require a fresh user request.
        c.execute("UPDATE mail_jobs SET state='failed',attempts=attempts+1,next_at=? WHERE id=?",(now()+60,row["id"]))
    try:
        payload=json.loads(identity.cipher.decrypt(row["envelope"].encode()))
        transport(cfg,row["id"],payload)
    except (smtplib.SMTPConnectError,ConnectionRefusedError,smtplib.SMTPAuthenticationError,smtplib.SMTPRecipientsRefused) as err:
        retry=isinstance(err,(ConnectionRefusedError,smtplib.SMTPConnectError)) and row["attempts"]<3
        with db.tx(True) as c:
            c.execute("UPDATE mail_jobs SET state=?,next_at=?,envelope=CASE WHEN ?=1 THEN envelope ELSE NULL END WHERE id=?",
                      ("queued" if retry else "failed",now()+min(300,15*2**row["attempts"]),int(retry),row["id"]))
            increment(c,"reset_delivery","server")
            audit(c,"mail_retry" if retry else "mail_failed",row["id"],actor=None,outcome="error")
        LOG.error("reset_delivery_attempt_failed correlation=%s",row["id"]);return True
    except Exception:
        with db.tx(True) as c:
            c.execute("UPDATE mail_jobs SET envelope=NULL WHERE id=?",(row["id"],))
            increment(c,"reset_delivery","server")
            audit(c,"mail_uncertain",row["id"],actor=None,outcome="error")
        LOG.error("reset_delivery_outcome_uncertain correlation=%s",row["id"]);return True
    with db.tx(True) as c:
        increment(c,"reset_delivery","ok")
        c.execute("UPDATE mail_jobs SET state='sent',envelope=NULL WHERE id=?",(row["id"],));audit(c,"mail_sent",row["id"],actor=None)
    return True
