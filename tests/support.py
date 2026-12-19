import io,secrets,socket,threading,time
from contextlib import contextmanager
from pathlib import Path
from PIL import Image
from starlette.testclient import TestClient
import uvicorn
from app.core import Settings,uid
from app.web import create_app

YT="https://www.youtube.com/watch?v=AbC1234_-xy"
IG="https://www.instagram.com/reel/PortfolioTest/"
EMAIL="publisher@example.test"
def image_bytes(color="navy"):
    b=io.BytesIO();Image.new("RGB",(32,22),color).save(b,"PNG");return b.getvalue()
def video(provider="youtube"):
    return {"kind":"video","label":"Trailer","provider":provider,"url":YT if provider=="youtube" else IG}
def project(title="Personal edit",asset=""):
    media=[video()]
    if asset:media.insert(0,{"kind":"image","asset":asset,"alt":"Stage light"})
    return {"title":title,"description":"One shared description for the sequence.","media":media}
def social(asset,provider="youtube"):
    return {"title":"Gallery card","thumbnail":asset,"alt":"Stage light","provider":provider,"url":YT if provider=="youtube" else IG}
class Harness:
    def __init__(self,home,**options):
        self.cfg=Settings(Path(home),**options);self.app=create_app(self.cfg)
        self.client=TestClient(self.app,base_url=self.cfg.origin)
        self.guest=TestClient(self.app,base_url=self.cfg.origin)
        self.password=secrets.token_urlsafe(30);self.ident=self.app.state.identity
        self.db=self.app.state.db
        self.ident.provision(EMAIL,self.password);self.login()
    def login(self):
        res=self.req("POST","/api/login",{"email":EMAIL,"password":self.password})
        assert res.status_code==200,res.text
    def req(self,method,path,body=None,key=None,client=None):
        h=client or self.client
        csrf=h.get("/api/session").json()["csrf"]
        return h.request(method,path,json=body,headers={"X-CSRF-Token":csrf,"X-Operation-Key":key or uid(),"Origin":self.cfg.origin})
    def record(self,id_):return self.client.get("/api/admin/records/"+id_).json()
    def create(self,kind,data):
        r=self.req("POST","/api/admin/records",{"kind":kind,"payload":data});assert r.status_code==201,r.text;return r.json()
    def save(self,r,data):
        out=self.req("PUT","/api/admin/records/"+r["id"],{"kind":r["kind"],"version":r["version"],"payload":data});assert out.status_code==200,out.text;return out.json()
    def act(self,r,action):
        out=self.req("POST","/api/admin/records/"+r["id"]+"/"+action,{"version":r["version"],"revision":r["work"]});assert out.status_code==200,out.text;return out.json()
    def upload(self,color="navy"):
        csrf=self.client.get("/api/session").json()["csrf"]
        r=self.client.post("/api/uploads",content=image_bytes(color),headers={"X-CSRF-Token":csrf,"X-File-Extension":"png","Content-Type":"image/png","X-Operation-Key":uid()})
        assert r.status_code==201,r.text;return r.json()["id"]
@contextmanager
def live_server(app):
    sock=socket.socket();sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
    server=uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=port,log_level="error",access_log=False,proxy_headers=False))
    thread=threading.Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
    thread.start()
    for _ in range(250):
        if server.started:break
        if not thread.is_alive():raise RuntimeError("Test server did not start")
        time.sleep(.02)
    if not server.started:raise TimeoutError("Test server startup timed out")
    try:yield "http://127.0.0.1:"+str(port)
    finally:server.should_exit=True;thread.join(8);sock.close()
