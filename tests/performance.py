"""Run python -m tests.performance --seconds 300 --output docs/performance.json."""
import argparse,json,os,statistics,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import httpx
from app.core import uid
from .support import Harness,live_server,social,project

def measure(seconds):
    with TemporaryDirectory() as temp:
        # All readers share one loopback IP in this run.
        h=Harness(temp,read_limit=9000);asset=h.upload();service=h.app.state.content
        ids=[]
        with h.db.tx(True) as db:
            for kind,n in (("youtube",100),("instagram",100),("project",50)):
                for i in range(n):
                    data=project("Test project "+str(i),asset) if kind=="project" else social(asset,"instagram" if kind=="instagram" and i%2 else "youtube")
                    r=service.create(db,kind,data,uid());service.transition(db,r["id"],"publish",r["version"],r["work"],uid())
                    if kind=="project":ids.append(r["id"])
        with live_server(h.app) as origin:
            urls=["/","/api/sections/youtube","/api/sections/instagram","/edits","/edits/"+ids[0],"/media/"+asset+"/thumb"]
            for kind,total in (("youtube",100),("instagram",100),("project",50)):
                seen=[];cursor="";starts=[]
                with httpx.Client(base_url=origin,trust_env=False) as check:
                    while True:
                        page=check.get("/api/sections/"+kind,params={"cursor":cursor});page.raise_for_status()
                        data=page.json();seen.extend(x["id"] for x in data["items"]);cursor=data["next"]
                        if cursor and not starts:urls.append("/api/sections/"+kind+"?cursor="+cursor);starts.append(cursor)
                        if not cursor:break
                if len(seen)!=total or len(set(seen))!=total:raise AssertionError("Pagination lost or repeated a record")
            start=time.monotonic();end=start+seconds
            def reader(number):
                times=[];errors=0
                with httpx.Client(base_url=origin,timeout=5,trust_env=False) as client:
                    n=number
                    while time.monotonic()<end:
                        t=time.perf_counter()
                        try:
                            response=client.get(urls[n%len(urls)])
                            if response.status_code!=200:errors+=1
                        except httpx.HTTPError:errors+=1
                        times.append(1000*(time.perf_counter()-t));n+=1;time.sleep(.32)
                return times,errors
            with ThreadPoolExecutor(20) as pool:res=list(pool.map(reader,range(20)))
            elapsed=time.monotonic()-start
        times=sorted(v for lat,_ in res for v in lat);errors=sum(e for _,e in res)
        result={"profile":"Loopback HTTP/1.1, Uvicorn, SQLite WAL, 20 clients, 0.32 s think time per reader. Synthetic media, no provider requests.","duration_seconds":round(elapsed,2),"concurrent_readers":20,"published":{"youtube":100,"instagram":100,"projects":50},"requests":len(times),"non_200_or_transport_errors":errors,"pagination_complete_unique":True,"requests_per_second":round(len(times)/elapsed,2),"latency_ms":{"p50":round(statistics.median(times),2),"p95":round(times[int(.95*(len(times)-1))],2),"p99":round(times[int(.99*(len(times)-1))],2),"max":round(times[-1],2)}}
        try:
            import resource,sys
            peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            result["combined_server_and_load_driver_peak_rss_mib"]=round(peak/(1048576 if sys.platform=="darwin" else 1024),1)
        except ImportError:pass
        return result
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seconds",type=int,default=300);p.add_argument("--output",type=Path)
    args=p.parse_args();result=measure(args.seconds);serialized=json.dumps(result,indent=2)
    if args.output:args.output.write_text(serialized+"\n")
    print(serialized);raise SystemExit(bool(result["non_200_or_transport_errors"]))
