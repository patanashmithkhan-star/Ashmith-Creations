"""Test-only shared bandwidth and latency model for five independent browser cold loads."""
import asyncio
import gzip
import json
import re
import time
from pathlib import Path
from starlette.routing import Route
from starlette.responses import HTMLResponse,Response,StreamingResponse

def profile_routes(client,report_path):
    clocks={}
    def profile(request):
        return HTMLResponse("""<!doctype html><html lang="en"><meta charset="utf-8"><title>Mobile loading measurements</title>
        <style>body{margin:2rem;font:16px system-ui}button{font:inherit;padding:.6rem 1rem}</style>
        <h1>Mobile loading measurements</h1><p>Five independent cold loads in a dedicated browser window.</p>
        <button id="start">Start measurement</button><pre id="status">Ready</pre>
        <script type="module" src="/_measure/driver.js"></script></html>""")
    def js(request):return Response((Path(__file__).parent/"mobile_profile.js").read_text(),media_type="text/javascript")
    async def result(request):
        payload = await request.json()
        if report_path:
            samples = payload.get("samples", [])
            mobile = bool(samples) and all(x.get("width") == 390 for x in samples)
            name = "mobile-local.json" if mobile else "desktop-local.json"
            Path(report_path).with_name(name).write_text(json.dumps(payload, indent=2) + "\n")
        return Response(status_code=204)
    async def delayed(request):
        run, resource = request.path_params["run"], request.path_params["resource"]
        if not re.fullmatch(r"[a-z0-9-]{8,60}",run):return Response(status_code=404)
        if resource and not resource.startswith("static/"):return Response(status_code=404)
        initial=client.get("/"+resource)
        if initial.status_code!=200:return Response(status_code=404)
        content=initial.content
        if not resource or resource.endswith((".js", ".css")):
            content=content.replace(b"/static/",("/_speed/"+run+"/static/").encode())
        if not resource:
            sampler=(Path(__file__).parent/"mobile_sample.js").read_bytes()
            content=content.replace(b"<head>",b"<head><script>"+sampler+b"</script>",1)
        headers={"Cache-Control": "no-store"}
        if resource.endswith((".js", ".css", ".svg")):
            content=gzip.compress(content)
            headers["Content-Encoding"]="gzip"
        # The RTT applies to each request. All resources in one navigation share one 1.6 Mbps link.
        lock,clock=clocks.setdefault(run,(asyncio.Lock(),[time.monotonic()]))
        await asyncio.sleep(.15)
        async def chunks():
            for offset in range(0,len(content),4096):
                block=content[offset:offset+4096]
                async with lock:
                    clock[0]=max(clock[0],time.monotonic())+len(block)/200000
                    await asyncio.sleep(max(0,clock[0]-time.monotonic()))
                yield block
        return StreamingResponse(chunks(),media_type=initial.headers["content-type"].split(";")[0],headers=headers)
    return [
        Route("/_measure", profile),
        Route("/_measure/frame", profile),
        Route("/_measure/driver.js", js),
        Route("/_measure/result", result, methods=["POST"]),
        Route("/_speed/{run}/{resource:path}", delayed),
    ]
