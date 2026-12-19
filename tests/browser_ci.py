"""Portable Playwright run against a new private web process, including actual keyboard input."""
import argparse,json,statistics
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright,expect
from .browser_lab import laboratory
from .support import live_server

def check(engine,measure=False):
    with TemporaryDirectory() as home:
        output=Path(home)/"browser.json"
        app=laboratory(Path(home)/"data","http://127.0.0.1:8101",output)
        with live_server(app) as origin,sync_playwright() as pw:
            browser=getattr(pw,engine).launch()
            context=browser.new_context(viewport={"width":1280,"height":900},reduced_motion="reduce")
            context.route("https://**",lambda route:route.abort())
            page=context.new_page();page.goto(origin)
            expect(page.locator(".tile-symbol")).to_have_count(4)
            page.keyboard.press("Tab")
            expect(page.get_by_role("link",name="Skip to content")).to_be_focused()
            page.keyboard.press("Enter")
            if not page.url.endswith("#main"):raise AssertionError("Skip link failed")
            page.goto(origin+"/_qa")
            expect(page.locator("#status")).to_have_text("Browser acceptance passed",timeout=65000)
            result=json.loads(output.read_text());assert result["status"]=="passed"
            result["keyboard_skip_link"]="passed"
            if measure:
                if engine!="chromium":raise ValueError("CDP mobile measurements require Chromium")
                times=[]
                for _ in range(5):
                    cold=browser.new_context(viewport={"width":390,"height":780},is_mobile=True,device_scale_factor=2)
                    tab=cold.new_page();session=cold.new_cdp_session(tab);session.send("Network.enable")
                    session.send("Network.setCacheDisabled",{"cacheDisabled":True})
                    session.send("Network.emulateNetworkConditions",{"offline":False,"latency":150,"downloadThroughput":200000,"uploadThroughput":100000})
                    session.send("Emulation.setCPUThrottlingRate",{"rate":4})
                    tab.add_init_script("window.lastLcp=0;new PerformanceObserver(l=>{for(const e of l.getEntries())window.lastLcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});")
                    tab.goto(origin,wait_until="networkidle");tab.wait_for_function("window.lastLcp > 0")
                    times.append(tab.evaluate("window.lastLcp"));cold.close()
                result["mobile_lcp_ms"]={"five_cold_loads":times,"median":statistics.median(times),"profile":"390px, DPR 2, 4x CPU slowdown, 150ms RTT, 1.6Mbps down"}
            browser.close()
            return result
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--engine",choices=("chromium","firefox","webkit"),default="chromium");p.add_argument("--mobile",action="store_true");p.add_argument("--output",type=Path)
    a=p.parse_args();details=check(a.engine,a.mobile);report=json.dumps(details,indent=2)
    if a.output:a.output.write_text(report+"\n")
    print(report)
    if a.mobile and details["mobile_lcp_ms"]["median"]>2500:raise SystemExit("Mobile LCP exceeded the proposed 2500 ms release threshold")
