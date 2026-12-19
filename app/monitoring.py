"""Daily aggregate counters and short-lived, per-worker read protection."""
from collections import defaultdict
from datetime import datetime, timezone
from threading import Lock
from time import monotonic
from .core import fail

SECTIONS=("stark","youtube","instagram","edits")
PROVIDERS=("youtube","instagram")
BUSINESS={
    "section_open":set(SECTIONS),
    "social_open":{a+"."+b for a in PROVIDERS for b in PROVIDERS if a=="instagram" or b=="youtube"},
    "play_request":{a+"."+b for a in ("film","project") for b in PROVIDERS},
    "whatsapp_open":{"general","project"},
    "edit_detail_view":{"project"},
}
def increment(c,operation,outcome):
    day=datetime.now(timezone.utc).date().isoformat()
    c.execute("INSERT INTO public_counters VALUES(?,?,?,1) ON CONFLICT(day,operation,outcome) DO UPDATE SET hits=public_counters.hits+1",(day,operation,outcome))
def count(db,operation,outcome):
    with db.tx(True) as c:increment(c,operation,outcome)
def business(db,name,dimension):
    if name not in BUSINESS or dimension not in BUSINESS[name]:
        fail(422,"Unknown event or dimension.")
    count(db,name,dimension)
def report(db):
    with db.tx() as c:
        rows=c.all("SELECT day,operation,outcome,hits FROM public_counters ORDER BY day,operation,outcome")
    grouped=defaultdict(dict)
    for row in rows:grouped[(row["day"],row["operation"])][row["outcome"]]=row["hits"]
    rates=[{"day":day,"operation":op,"attempts":sum(counts.values()),"validation_or_denied":counts.get("client",0),
            "server_failures":counts.get("server",0),"failure_percent":100*counts.get("server",0)/sum(counts.values())}
           for (day,op),counts in grouped.items() if op not in BUSINESS]
    ratios=[]
    for day in sorted({r["day"] for r in rows}):
        views=grouped.get((day,"edit_detail_view"),{}).get("project",0)
        clicks=grouped.get((day,"whatsapp_open"),{}).get("project",0)
        ratios.append({"day":day,"project_enquiry_intent_percent":100*clicks/views if views else None})
    return {"daily_counts":rows,"operation_rates":rates,"enquiry_intent":ratios}
class ReadLimiter:
    def __init__(self,limit):
        self.limit,self.slot,self.counts,self.lock=limit,-1,{},Lock()
    def allowed(self,key):
        slot=int(monotonic()//60)
        with self.lock:
            if self.slot!=slot:self.slot,self.counts=slot,{}
            if key not in self.counts and len(self.counts)>=20000:return False
            n=self.counts.get(key,0)+1
            self.counts[key]=n
            return n<=self.limit
def category(path,method):
    if path=="/api/uploads" and method=="POST":return "upload"
    if path.startswith("/api/admin/records/") and method=="POST":return "publication"
    if path.startswith("/api/admin/") and method!="GET":return "draft"
    if path in ("/api/login","/api/forgot","/api/reset","/api/logout"):return path.split("/")[-1]
    if path.startswith("/media/"):return "asset_read"
    if path.startswith("/api/sections/") or path.startswith("/api/content/"):return "public_read"
    return None
