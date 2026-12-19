"""Isolated browser acceptance runner. It only uses a temporary site and a synthetic admin."""
import argparse,base64,json,os
from pathlib import Path
from tempfile import TemporaryDirectory
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.routing import Route, Mount
from starlette.responses import HTMLResponse, JSONResponse, Response
from .support import Harness,image_bytes
import uvicorn

class FrameForTests:
    """Permit the local test runner to size the site. Production keeps DENY and frame-ancestors none."""
    def __init__(self,app):self.app=app
    async def __call__(self,scope,receive,send):
        async def response(msg):
            if msg["type"]=="http.response.start":
                headers=[]
                for k,v in msg["headers"]:
                    if k.lower()==b"x-frame-options":v=b"SAMEORIGIN"
                    if k.lower()==b"content-security-policy":
                        v=v.replace(b"frame-ancestors 'none'",b"frame-ancestors 'self'").replace(b"frame-src https://www.youtube-nocookie.com https://www.instagram.com",b"frame-src 'none'")
                    headers.append((k,v))
                msg={**msg,"headers":headers}
            await send(msg)
        await self.app(scope,receive,response)

def laboratory(directory,origin,output):
    h=Harness(directory,origin=origin)
    def runner(request):
        return HTMLResponse("""<!doctype html><html lang="en"><title>Portfolio browser acceptance</title>
        <meta charset="utf-8"><style>body{font:16px system-ui;color:#efeada;background:#151b20}iframe{border:1px solid #879193;max-width:none;height:740px;display:block}pre{white-space:pre-wrap}</style>
        <h1>Portfolio browser acceptance</h1><p id="status" role="status">Running isolated checks…</p><pre id="results"></pre>
        <iframe id="app" title="Isolated portfolio under test" width="390" src="/"></iframe><script type="module" src="/_qa/runner.js"></script></html>""")
    def script(request):return Response((Path(__file__).parent/"browser_lab.js").read_text(),media_type="text/javascript")
    def info(request):return JSONResponse({"email":"publisher@example.test","password":h.password,"image":base64.b64encode(image_bytes()).decode()})
    async def result(r:Request):
        data=await r.json()
        if data.get("status") not in ("passed","failed"):return Response(status_code=400)
        if output:Path(output).write_text(json.dumps(data,indent=2)+"\n")
        return Response(status_code=204)
    from .mobile_profile import profile_routes
    return Starlette(routes=[
        Route("/_qa", runner),
        Route("/_qa/runner.js", script),
        Route("/_qa/fixture", info),
        Route("/_qa/result", result, methods=["POST"]),
        *profile_routes(h.guest, output),
        Mount("/", app=FrameForTests(h.app)),
    ])
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8101);p.add_argument("--host",default="127.0.0.1")
    p.add_argument("--strictPort",action="store_true");p.add_argument("--output",default=os.environ.get("QA_RESULT_FILE",""))
    a=p.parse_args()
    if a.host not in ("127.0.0.1","localhost","0.0.0.0"):p.error("This test runner is for local use")
    with TemporaryDirectory(prefix="ashmith-browser-qa-") as directory:
        app=laboratory(directory,"http://127.0.0.1:"+str(a.port),a.output)
        uvicorn.run(app,host="127.0.0.1",port=a.port,proxy_headers=False,access_log=False)
