import base64
import json
import re
from .core import now,uid,digest,dump,fail
from .schemas import validate
from . import release

def audit(c,action,target=None,actor="owner",outcome="ok",correlation=None):
    c.execute("INSERT INTO audit VALUES(?,?,?,?,?,?,?)",(uid(),now(),actor,action,target,outcome,correlation))
def marker(c,target,action,revision=None):
    import time
    last=c.one("SELECT MAX(at) AS n FROM markers")["n"] or 0
    at=max(last+1,time.time_ns()//1000)
    c.execute("INSERT INTO markers VALUES(?,?,?,?,?)",(uid(),at,target,action,revision))
def keyed(c,scope,key,raw,fn):
    if not isinstance(key,str) or not re.fullmatch(r"[A-Za-z0-9_-]{12,96}",key):fail(422,"Supply a unique operation key.","X-Operation-Key")
    fingerprint=digest(dump(raw))
    old=c.one("SELECT * FROM receipts WHERE scope=? AND key=?",(scope,key))
    if old:
        if old["fingerprint"]!=fingerprint:fail(409,"That request identifier already has different input.")
        if now()-old["created_at"]>86400:fail(409,"The retry window expired. Reload the record or inventory to reconcile.")
        return json.loads(old["response"])
    result=fn()
    c.execute("INSERT INTO receipts VALUES(?,?,?,?,?)",(scope,key,fingerprint,dump(result),now()))
    return result
def cursor_decode(token):
    if not token:return None
    try:
        if len(token)>180:raise ValueError
        val=json.loads(base64.urlsafe_b64decode(token+"="*(-len(token)%4)))
        if not isinstance(val,list) or len(val)!=2 or type(val[0])!=int or not isinstance(val[1],str) or not re.fullmatch(r"[a-z0-9]{1,32}",val[1]):raise ValueError
        return val
    except (ValueError,TypeError):fail(400,"The page cursor is invalid.")
def cursor_encode(num,id_):return base64.urlsafe_b64encode(dump([num,id_]).encode()).decode().rstrip("=")
def state(x):return "live" if x["live"] else "hidden" if x["previous"] else "draft"
JOIN=" FROM records r JOIN pointers p ON p.record_id=r.id "
SELECT="SELECT r.id,r.kind,r.first_pub,r.version,p.work,p.live,p.previous"
class Content:
    def __init__(self,db):self.db=db
    def record(self,c,id_):
        result=c.one(SELECT+JOIN+"WHERE r.id=?",(id_,))
        if not result or (result["kind"]=="film" and id_!="stark" and not release.ADDITIONAL_FILMS):fail(404,"This item is unavailable.")
        result["state"]=state(result)
        result["pending"]=bool(result["live"] and result["live"]!=result["work"])
        return result
    def revision(self,c,id_,rev):
        item=c.one("SELECT payload FROM revisions WHERE record_id=? AND id=?",(id_,rev))
        if not item:fail(404,"This item is unavailable.")
        return json.loads(item["payload"])
    def add_revision(self,c,id_,serial,kind,raw):
        data,refs=validate(kind,raw)
        self.ready(c,refs)
        rev=uid()
        c.execute("INSERT INTO revisions VALUES(?,?,?,?,?,?)",(rev,id_,serial,"owner",now(),dump(data)))
        for asset in refs:c.execute("INSERT INTO revision_assets VALUES(?,?)",(rev,asset))
        return rev
    def ready(self,c,refs):
        ordered=sorted(refs)
        for start in range(0,len(ordered),200):
            batch=ordered[start:start+200]
            query="SELECT COUNT(*) AS n FROM assets WHERE state='ready' AND id IN ("+",".join("?" for _ in batch)+")"
            if c.one(query,batch)["n"]!=len(batch):fail(422,"Replace the missing or unavailable image.","image")
    def create(self,c,kind,payload,key):
        if kind not in ("youtube","instagram","project") and not (kind=="film" and release.ADDITIONAL_FILMS):fail(403,"This content type cannot be created in this release.")
        def make():
            id_=uid()
            if kind=="film":c.execute("INSERT INTO film_slots VALUES(?)",(id_,))
            c.execute("INSERT INTO records(id,kind,film_slot,created_at,version) VALUES(?,?,?,?,1)",(id_,kind,id_ if kind=="film" else None,now()))
            rev=self.add_revision(c,id_,1,kind,payload)
            c.execute("INSERT INTO pointers(record_id,work) VALUES(?,?)",(id_,rev))
            audit(c,"create",id_,correlation=key)
            return self.record(c,id_)
        return keyed(c,"owner:create:"+kind,key,payload,make)
    def save(self,c,id_,kind,payload,version,key):
        def write():
            rec=self.record(c,id_)
            if rec["kind"]!=kind:fail(422,"The content type cannot change.","kind")
            if version!=rec["version"]:fail(409,"A newer change exists. Reload before saving.")
            rev=self.add_revision(c,id_,version+1,kind,payload)
            c.execute("UPDATE pointers SET work=? WHERE record_id=?",(rev,id_))
            c.execute("UPDATE records SET version=version+1 WHERE id=?",(id_,))
            audit(c,"draft_saved",id_,correlation=key)
            return self.record(c,id_)
        return keyed(c,"owner:save:"+id_,key,[kind,payload,version],write)
    def transition(self,c,id_,action,version,revision,key):
        if action not in ("publish","unpublish","restore"):fail(404,"Unknown action.")
        def change():
            r=self.record(c,id_)
            if r["version"]!=version:fail(409,"A newer change exists. Reload this item.")
            if action=="unpublish":
                if not r["live"]:fail(409,"Only a live item can be unpublished.")
                c.execute("UPDATE pointers SET live=NULL WHERE record_id=?",(id_,))
                target=None
            else:
                if action=="restore" and r["state"]!="hidden":fail(409,"Only a hidden release can be restored.")
                target=r["work"] if action=="publish" else r["previous"]
                if action=="publish" and target!=revision:fail(409,"Preview and publish the latest saved draft.")
                _,refs=validate(r["kind"],self.revision(c,id_,target),True);self.ready(c,refs)
                c.execute("UPDATE pointers SET live=?,previous=? WHERE record_id=?",(target,target,id_))
                c.execute("UPDATE records SET first_pub=COALESCE(first_pub,?) WHERE id=?",(now(),id_))
            c.execute("UPDATE records SET version=version+1 WHERE id=?",(id_,))
            marker(c,id_,action,target);audit(c,action,id_,correlation=key)
            return self.record(c,id_)
        return keyed(c,"owner:"+action+":"+id_,key,[version,revision],change)
    def detail(self,c,id_,kind=None):
        r=c.one("SELECT r.id,r.kind,v.payload"+JOIN+"JOIN revisions v ON v.id=p.live WHERE r.id=?",(id_,))
        if not r or (kind and r["kind"]!=kind) or (r["kind"]=="film" and id_!="stark" and not release.ADDITIONAL_FILMS):fail(404,"This item is unavailable.")
        return {"id":r["id"],"kind":r["kind"],"payload":json.loads(r["payload"])}
    def settings(self,c):
        r=c.one("SELECT v.payload FROM pointers p JOIN revisions v ON v.id=p.live WHERE p.record_id='site'")
        return json.loads(r["payload"]) if r else {}
    def listing(self,c,kind,cursor="",admin=False,status="all",limit=24):
        if kind not in ("film","youtube","instagram","project","settings","all"):fail(400,"Unknown section.")
        if not admin and kind in ("all","settings"):fail(404,"This section is unavailable.")
        if status not in ("all","draft","hidden","live"):fail(400,"Unknown status.")
        private=admin
        conditions=[];args=[]
        if not release.ADDITIONAL_FILMS:conditions.append("(r.kind<>'film' OR r.id='stark')")
        if kind!="all":conditions.append("r.kind=?");args.append(kind)
        if not private:
            conditions.append("p.live IS NOT NULL")
            if kind=="film":
                if not release.ADDITIONAL_FILMS:fail(404,"This section is unavailable.")
                conditions.append("r.id<>'stark'")
        elif status!="all":
            conditions.append({"draft":"p.previous IS NULL","hidden":"p.previous IS NOT NULL AND p.live IS NULL","live":"p.live IS NOT NULL"}[status])
        order="r.created_at" if private else "r.first_pub"
        if token:=cursor_decode(cursor):
            conditions.append("("+order+"<? OR ("+order+"=? AND r.id>?))");args.extend([token[0],token[0],token[1]])
        query=SELECT+",v.payload,"+order+" AS sort_at"+JOIN+"JOIN revisions v ON v.id="+("p.work" if private else "p.live")
        if conditions:query+=" WHERE "+" AND ".join(conditions)
        rows=c.all(query+" ORDER BY "+order+" DESC,r.id ASC LIMIT ?",[*args,limit+1])
        items=[]
        for row in rows[:limit]:
            data=json.loads(row["payload"]);kind_=row["kind"]
            item={"id":row["id"],"kind":kind_,"title":data.get("title") or ("Site settings" if kind_=="settings" else "Untitled draft")}
            if private:item.update(state=state(row),pending=bool(row["live"] and row["live"]!=row["work"]),version=row["version"],work=row["work"],previous=row["previous"])
            elif kind_ in ("youtube","instagram"):item.update({k:data[k] for k in ("thumbnail","alt","url","provider")})
            elif kind_=="project":
                first=next((m for m in data["media"] if m["kind"]=="image"),{})
                item.update(cover=first.get("asset",""),alt=first.get("alt",""))
            elif kind_=="film":item["cover"]=data.get("poster","")
            items.append(item)
        return {"items":items,"next":cursor_encode(rows[limit-1]["sort_at"],rows[limit-1]["id"]) if len(rows)>limit else None}
