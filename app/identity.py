import base64
import hmac
import json
import re
import secrets
import threading
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
from cryptography.exceptions import InvalidKey
from cryptography.fernet import Fernet
from .core import digest,now,uid,dump,fail
from .content import audit,marker
from .schemas import Credentials

def password_hash(password):
    return Argon2id(salt=secrets.token_bytes(16),length=32,iterations=2,lanes=1,memory_cost=19456).derive_phc_encoded(password.encode())
def valid_password(value):
    if not 15<=len(value)<=256:fail(422,"Use a password or passphrase of 15 to 256 characters.","password")
    common={"passwordpassword","password123456789","123456789012345","qwertyuiopasdfgh","letmeinletmeinletmein","iloveyouiloveyou"}
    if len(set(value.casefold()))<4 or value.casefold() in common:fail(422,"Choose a less predictable passphrase.","password")
def valid_email(value):
    value=value.strip().lower()
    if len(value)>254 or not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+",value):fail(422,"Enter a valid email address.","email")
    return value
def check_hash(phc,password):
    try:Argon2id.verify_phc_encoded(password.encode(),phc);return True
    except (InvalidKey,ValueError):return False
def throttle(db,cfg,bucket,identity,maximum,window,units=1):
    slot=now()//window;key=cfg.mac("rate",bucket+":"+identity)
    with db.tx(True) as c:
        c.execute("INSERT INTO rate_buckets(bucket,slot,hits,expires_at) VALUES(?,?,?,?) ON CONFLICT(bucket,slot) DO UPDATE SET hits=rate_buckets.hits+excluded.hits",(key,slot,units,(slot+1)*window))
        hits=c.one("SELECT hits FROM rate_buckets WHERE bucket=? AND slot=?",(key,slot))["hits"]
    if hits>maximum:fail(429,"Too many requests. Wait before trying again.")
class Identity:
    def __init__(self,db,cfg):
        self.db,self.cfg=db,cfg
        self.dummy=password_hash(secrets.token_urlsafe(30))
        self.cipher=Fernet(base64.urlsafe_b64encode(bytes.fromhex(cfg.mac("keys","mail-envelope-v1"))))
    def csrf(self,value=None):
        if value:
            parts=value.split(".")
            if len(parts)==2 and len(parts[0])==32 and hmac.compare_digest(parts[1],self.cfg.mac("csrf",parts[0])):return value
        salt=uid();return salt+"."+self.cfg.mac("csrf",salt)
    def check_csrf(self,cookie,header):
        if not cookie or not header or len(header)>130 or not hmac.compare_digest(cookie,header) or self.csrf(cookie)!=cookie:
            fail(403,"Refresh this page and try again.")
    def session(self,c,token,required=True):
        u=None
        if token and len(token)<160:
            u=c.one("SELECT a.id,a.email,s.seen_at,s.digest FROM sessions s JOIN admins a ON a.id=s.admin_id WHERE s.digest=? AND a.enabled=1 AND s.epoch=a.epoch AND s.expires_at>? AND s.seen_at>?",(digest(token),now(),now()-self.cfg.idle))
        if not u and required:fail(401,"Sign in to continue.")
        return u
    def touch(self,token):
        with self.db.tx() as c:u=self.session(c,token)
        if u["seen_at"]<now()-60:
            with self.db.tx(True) as c:c.execute("UPDATE sessions SET seen_at=? WHERE digest=?",(now(),u["digest"]))
        return u
    def login(self,form,origin):
        email=valid_email(form.email)
        throttle(self.db,self.cfg,"login-origin",origin,40,900)
        throttle(self.db,self.cfg,"login",email+"|"+origin,5,900)
        with self.db.tx() as c:user=c.one("SELECT * FROM admins WHERE email=?",(email,))
        good=check_hash(user["password_hash"] if user else self.dummy,form.password)
        with self.db.tx(True) as c:
            if good and user and user["enabled"]:
                fresh=c.one("SELECT epoch,enabled FROM admins WHERE id=?",(user["id"],))
                good=bool(fresh and fresh["enabled"] and fresh["epoch"]==user["epoch"])
            else:good=False
            if good:
                token=secrets.token_urlsafe(38)
                c.execute("INSERT INTO sessions VALUES(?,?,?,?,?,?)",(digest(token),user["id"],now(),now(),now()+self.cfg.lifetime,user["epoch"]))
                c.execute("DELETE FROM rate_buckets WHERE bucket=?",(self.cfg.mac("rate","login:"+email+"|"+origin),))
                audit(c,"login");return token
            audit(c,"login_denied",actor=None,outcome="denied")
        fail(401,"Email or password is incorrect.")
    def logout(self,token):
        with self.db.tx(True) as c:
            if token and c.execute("DELETE FROM sessions WHERE digest=?",(digest(token),)).rowcount:
                audit(c,"logout")
    def provision(self,email,password=None):
        email=valid_email(email)
        if password:valid_password(password)
        phc=password_hash(password or secrets.token_urlsafe(54))
        with self.db.tx(True) as c:
            if c.one("SELECT id FROM admins"):fail(409,"An admin is already provisioned.")
            c.execute("INSERT INTO admins(id,email,password_hash,created_at) VALUES('owner',?,?,?)",(email,phc,now()))
            audit(c,"admin_provisioned",actor=None)
            if not password:self.enqueue(c,email)
    def enqueue(self,c,email):
        token=secrets.token_urlsafe(36);td=digest(token);id_=uid();exp=now()+self.cfg.reset_ttl
        c.execute("INSERT INTO tokens VALUES(?,'owner',?,?,NULL)",(td,now(),exp))
        envelope=self.cipher.encrypt(dump({"to":email,"url":self.cfg.origin+"/admin/reset#token="+token}).encode()).decode()
        c.execute("INSERT INTO mail_jobs VALUES(?,?,?,'queued',0,?,?)",(id_,td,envelope,now(),exp))
    def forgot(self,email,ip,key):
        email=valid_email(email)
        throttle(self.db,self.cfg,"reset-source",ip,20,3600)
        # Per-mailbox suppression has the same public receipt, even for unknown accounts.
        from .core import Problem
        try:throttle(self.db,self.cfg,"reset-mailbox",email,3,3600)
        except Problem as e:
            if e.status==429:return
            raise
        with self.db.tx(True) as c:
            if key:
                from .content import keyed
                def issue():
                    if c.one("SELECT id FROM admins WHERE email=? AND enabled=1",(email,)):self.enqueue(c,email)
                    return {"accepted":True}
                keyed(c,"reset:"+self.cfg.mac("email",email),key,{"request":"reset"},issue)
            elif c.one("SELECT id FROM admins WHERE email=? AND enabled=1",(email,)):self.enqueue(c,email)
    def reset(self,form,ip):
        throttle(self.db,self.cfg,"reset-complete",ip,18,900)
        valid_password(form.password)
        if form.password!=form.confirmation:fail(422,"The passwords must match.","confirmation")
        phc=password_hash(form.password)
        with self.db.tx(True) as c:
            row=c.one("SELECT t.admin_id FROM tokens t JOIN admins a ON a.id=t.admin_id WHERE t.digest=? AND t.consumed_at IS NULL AND t.expires_at>? AND a.enabled=1",(digest(form.token),now()))
            if not row:fail(400,"This link is invalid or expired. Request a new reset email.")
            c.execute("UPDATE admins SET password_hash=?,epoch=epoch+1 WHERE id=?",(phc,row["admin_id"]))
            c.execute("DELETE FROM sessions WHERE admin_id=?",(row["admin_id"],))
            c.execute("UPDATE tokens SET consumed_at=? WHERE admin_id=? AND consumed_at IS NULL",(now(),row["admin_id"]))
            c.execute("UPDATE mail_jobs SET envelope=NULL,state='failed' WHERE envelope IS NOT NULL")
            marker(c,"owner","revoke");audit(c,"password_reset")
