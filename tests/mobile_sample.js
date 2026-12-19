(() => {
  let last=0;
  if (PerformanceObserver.supportedEntryTypes.includes("largest-contentful-paint")) {
    new PerformanceObserver(list=>{
      for(const p of list.getEntries()) last=Math.max(last,p.startTime);
    }).observe({type:"largest-contentful-paint",buffered:true});
  }
  window.addEventListener("load",async()=>{
    for(let n=0;n<8;n++){await new Promise(r=>setTimeout(r,300));if(n>=2&&last)break;}
    const reportingWindow=window===top?window.opener:window.parent;
    if(reportingWindow)reportingWindow.postMessage({kind:"lcp-sample",ms:Math.round(last),width:innerWidth,height:innerHeight,visibility:document.visibilityState},location.origin);
  },{once:true});
})();
