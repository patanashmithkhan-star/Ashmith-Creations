const status=document.querySelector("#status"), start=document.querySelector("#start");
const path=()=>"/_speed/"+crypto.randomUUID()+"/";
const framed=location.pathname.endsWith("/frame");
let frame,popup,deadline;const samples=[];
async function finish(reason) {
  clearTimeout(deadline);
  const success=samples.length===5&&samples.every(x=>x.ms>0);
  const result={status:success?"measured":"unmeasured",samples,
    median_ms:success?[...samples.map(x=>x.ms)].sort((a,b)=>a-b)[2]:null,
    profile:(framed?"390px Chrome child document, ":"Independent top-level Chrome navigations, ")+" shared 1.6 Mbps server response link, 150 ms request delay, cold URLs, no CPU emulation, no provider playback.",browser:navigator.userAgent};
  if(reason)result.reason=reason;
  await fetch("/_measure/result",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(result)});
  status.textContent=success?"Five cold loads complete. Median "+result.median_ms+" ms. Viewport "+samples[0].width+" px.":"Measurement unavailable. "+reason;
}
function timer(){clearTimeout(deadline);deadline=setTimeout(()=>finish("The browser did not report a sample."),18000);}
start.onclick=()=>{start.disabled=true;
  if(framed){frame=document.createElement("iframe");frame.width="390";frame.height="740";frame.title="Mobile site performance";document.body.prepend(frame);popup=frame.contentWindow;frame.src=path();}
  else popup=window.open(path(),"ashmith-mobile-profile","popup,width=390,height=780");if(!popup){finish("Browser popup unavailable");return;}status.textContent="Measuring five cold loads…";timer();};
window.addEventListener("message",event=>{
  if(event.origin!==location.origin||event.source!==popup||event.data.kind!=="lcp-sample")return;
  const {ms,width,height,visibility}=event.data;samples.push({ms,width,height,visibility});
  if(!ms){finish("No paint entry recorded");return;}
  if(samples.length===5){finish();return;}
  status.textContent="Measured "+samples.length+" cold loads";if(framed){frame.src=path();}else{popup.location.replace(path());}timer();
});
