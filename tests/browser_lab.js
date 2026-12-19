const frame=document.querySelector("#app"), status=document.querySelector("#status");
const results=[], view=()=>frame.contentWindow, doc=()=>frame.contentDocument;
const pause=(ms)=>new Promise(r=>setTimeout(r,ms));
async function wait(fn,description) {
  const until=performance.now()+14000;
  while(performance.now()<until) {try {if(fn())return;}catch{} await pause(45);}
  throw new Error("Timed out: "+description);
}
function assert(condition,description){if(!condition)throw new Error(description);}
function passed(name,detail){results.push({name,detail});document.querySelector("#results").textContent=results.map(i=>"✓ "+i.name+" · "+i.detail).join("\n");}
function field(label) {
  const node=[...doc().querySelectorAll("label")].find(el=>[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()===label));
  if(!node)throw new Error("Missing field: "+label);return node.querySelector("input,select,textarea");
}
function fill(label,value){const el=field(label);Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el),'value').set.call(el,value);el.dispatchEvent(new (view().Event)("input",{bubbles:true}));}
function findButton(text,root=doc()){return [...root.querySelectorAll("button")].find(el=>el.textContent.trim()===text);}
async function press(text,root){const b=findButton(text,root);if(!b)throw new Error("Missing control: "+text);b.click();await pause(55);}
async function go(path,check){frame.src=path;await wait(()=>view().location.pathname===new URL(path,location.origin).pathname&&doc().readyState==="complete"&&check(),"navigate "+path);}
async function confirm(text){await wait(()=>doc().querySelector("dialog[open]"),"confirmation");await press(text,doc().querySelector("dialog"));}
const guest=(path)=>fetch(path,{credentials:"omit",cache:"no-store"});
async function run() {
  const csrf=(await (await fetch("/api/session")).json()).csrf;
  await fetch("/api/logout",{method:"POST",headers:{"X-CSRF-Token":csrf}});
  const fixture=await (await fetch("/_qa/fixture")).json();
  await wait(()=>doc().querySelectorAll(".tile-symbol").length===4,"home");
  for(const width of [320,390,600,768,1024,1280,1440]) {
    frame.width=String(width);await wait(()=>view().innerWidth===width,"viewport");await pause(90);
    const tiles=[...doc().querySelectorAll(".tile")],tops=tiles.map(t=>Math.round(t.getBoundingClientRect().top));
    assert(tiles.map(x=>x.pathname).join(",")==="/stark,/youtube,/instagram,/edits","section order");
    assert(doc().documentElement.scrollWidth<=width,"horizontal overflow at "+width);
    if(width<=600)assert(tops.every((n,i)=>!i||n>tops[i-1]),"cards must stack");
    if(width>=1024)assert(tops.every(x=>x===tops[0]),"desktop cards share a row");
    assert(tiles.every(tile=>tile.querySelector("img").naturalWidth>0),"missing card image");
    const heading=doc().querySelector(".mast h1");
    assert(heading.offsetHeight<1.6*parseFloat(view().getComputedStyle(heading).fontSize),"wordmark wrapped at "+width);
    passed("Responsive home "+width+" px",tops.join(", ")+" px card tops");
  }
  frame.width="390";await pause(70);doc().querySelector(".mobile-nav summary").click();
  assert(doc().querySelector(".mobile-nav").open,"mobile menu opens");doc().querySelector(".mobile-nav summary").click();
  for(const [path,title] of [["/stark",null],["/youtube","YouTube"],["/instagram","Instagram"],["/edits","Edits"]]) {
    doc().querySelector('a.tile[href="'+path+'"]').click();await wait(()=>(title?doc().querySelector("h1")?.textContent===title:["Content unavailable","Stark"].includes(doc().querySelector("h1")?.textContent)),path);
    await go("/",()=>doc().querySelector(".tile-symbol"));
  }
  passed("Public navigation","Four mobile cards open their own section and return home");
  await go("/admin/login",()=>findButton("Sign in"));fill("Email address",fixture.email);fill("Password",fixture.password);await press("Sign in");
  await wait(()=>doc().querySelector("h1")?.textContent==="Dashboard","admin login");
  passed("Admin sign-in","Real login form and protected dashboard");
  await go("/admin/content/project/new",()=>findButton("Add image"));
  fill("Project title","చిత్రం & Light");fill("Shared description","One shared film edit description.");
  await press("Add image");const data=new Uint8Array([...atob(fixture.image)].map(c=>c.charCodeAt(0)));
  const transfer=new (view().DataTransfer)();transfer.items.add(new (view().File)([data],"light.png",{type:"image/png"}));
  const input=field("Project image");input.files=transfer.files;input.dispatchEvent(new (view().Event)("change",{bubbles:true}));
  await wait(()=>doc().body.textContent.includes("Image ready."),"image upload");fill("Image alternative text","Stage light");
  await press("Add video");fill("Video label","Editorial trailer");fill("Video link","https://www.youtube.com/watch?v=AbC1234_-xy");
  await press("Move up",doc().querySelectorAll(".row-fields")[1]);
  assert(doc().querySelector(".row-fields h3").textContent==="Video 1","move video up");
  await press("Move down",doc().querySelector(".row-fields"));
  await press("Save draft");await wait(()=>doc().querySelector("#editor-status")?.textContent.includes("Draft saved"),"save draft");
  const id=view().location.pathname.split("/").pop(),url="/edits/"+id;
  assert((await guest(url)).status===404,"draft visible to anonymous reader");
  await press("Preview");await wait(()=>doc().readyState==="complete"&&doc().querySelector("#preview-publish")?.disabled===false,"draft preview");
  assert(doc().body.textContent.includes("One shared film edit description."),"preview description");
  await press("Publish this revision");await confirm("Publish");
  await wait(()=>findButton("Unpublish"),"published editor");assert((await guest(url)).status===200,"published page");
  passed("Mixed project publishing","Image upload, YouTube link, draft, private preview, explicit publish and public deep link");
  fill("Project title","A private change");doc().querySelector('a[href="/admin"]').click();
  await wait(()=>doc().querySelector("dialog[open]"),"leave dialog");await press("Stay",doc().querySelector("dialog"));
  assert(doc().documentElement.scrollWidth<=390,"mobile editor overflow");assert(field("Project title").value==="A private change","stay preserves input");await press("Save draft");
  await wait(()=>doc().querySelector("#editor-status")?.textContent.includes("Draft saved"),"save pending change");
  await press("Unpublish");await confirm("Unpublish");await wait(()=>findButton("Restore"),"hidden editor");
  assert((await guest(url)).status===404,"unpublished still visible");
  await press("Restore");await confirm("Restore");await wait(()=>findButton("Unpublish"),"restore");
  assert((await (await guest(url)).text()).includes("చిత్రం &amp; Light"),"restore must select last released revision");
  passed("Unpublish and restore","Last release restored and newer private title preserved");
  async function uploadTo(label) {
    const xfer=new (view().DataTransfer)();xfer.items.add(new (view().File)([data],"portrait.png",{type:"image/png"}));
    const imageInput=field(label);imageInput.files=xfer.files;imageInput.dispatchEvent(new (view().Event)("change",{bubbles:true}));
    await wait(()=>doc().body.textContent.includes("Image ready."),"save image in "+label);
  }
  async function saveAndRelease() {
    await press("Save draft");await wait(()=>doc().querySelector("#editor-status").textContent.includes("Draft saved"),"save content");
    await press("Publish");await confirm("Publish");await wait(()=>doc().querySelector("#editor-status").textContent.includes("Visibility: live"),"publish content");
  }
  await go("/admin/content/film/stark",()=>findButton("Add trailer"));
  fill("Synopsis","A short film about a returning traveller.");await press("Add trailer");fill("Video label","Stark trailer");
  const platform=field("Video platform");platform.value="instagram";platform.dispatchEvent(new (view().Event)("change",{bubbles:true}));
  fill("Video link","https://www.instagram.com/reel/PortfolioTest/");await press("Add character");fill("Character name","Traveller");
  await uploadTo("Character photograph");fill("Photo alternative text","Traveller portrait");await saveAndRelease();
  let html=await (await guest("/stark")).text();
  assert(html.includes("Traveller portrait")&&html.includes("Stark trailer")&&html.includes("instagram.com/reel/PortfolioTest"),"released film");
  passed("Stark editor","Saved a character, photograph and Instagram trailer through the film form");
  for(const [kind,provider] of [["youtube","youtube"],["instagram","youtube"],["instagram","instagram"]]) {
    await go("/admin/content/"+kind+"/new",()=>findButton("Save draft"));fill("Card title",kind+" to "+provider);
    await uploadTo("Thumbnail");fill("Thumbnail alternative text","Thumbnail from the test shoot");
    if(kind==="instagram") {const p=field("Destination platform");p.value=provider;p.dispatchEvent(new (view().Event)("change",{bubbles:true}));}
    fill("Destination link",provider==="youtube"?"https://youtu.be/AbC1234_-xy":"https://www.instagram.com/reel/PortfolioTest/");
    await saveAndRelease();html=await (await guest("/"+kind)).text();assert(html.includes(kind+" to "+provider),"released social card");
  }
  passed("YouTube and Instagram editors","Published a YouTube card and Instagram cards with both supported destinations");
  await go("/admin/settings",()=>findButton("Save draft"));fill("About Ashmith Creations","From the editing room.");
  fill("Business WhatsApp number (international format)","+1 202 555 0142");await press("Save draft");
  await wait(()=>doc().querySelector("#editor-status").textContent.includes("Draft saved"),"settings save");
  await press("Publish");await confirm("Publish");await wait(()=>findButton("Unpublish"),"settings release");
  doc().querySelector("[data-logout]").click();await wait(()=>doc().querySelector("[data-auth=login]"),"sign out");
  assert((await fetch("/api/admin/records")).status===401,"logout invalidates cookie");passed("Settings and sign-out","Owner settings published and private access revoked");
  await go(url,()=>doc().querySelector(".play"));
  assert(!doc().querySelector(".player iframe"),"player loaded before activation");
  const wa=doc().querySelector('a[href^="https://wa.me/"]');
  assert(new URL(wa.href).searchParams.get("text").includes("చిత్రం & Light"),"contextual WhatsApp draft");
  doc().querySelector(".play").click();await wait(()=>doc().querySelector(".player iframe"),"activated player");
  const player=doc().querySelector(".player iframe");assert(player.src.startsWith("https://www.youtube-nocookie.com/embed/"),"official player URL");
  player.dispatchEvent(new (view().Event)("error"));
  await wait(()=>findButton("Retry") && doc().querySelector(".player-status").textContent.includes("could not load"),"player recovery");
  await press("Retry");
  await wait(()=>doc().querySelector(".player iframe")!==player,"new frame after retry");
  assert(doc().querySelector('.player-caption a').href.includes("youtube.com/watch"),"missing original destination");
  passed("Provider activation and enquiry","Tap-to-load, original link, detectable error and Unicode WhatsApp draft");
  await go("/",()=>doc().querySelector(".tile-symbol"));
  assert(doc().querySelector("#about")?.textContent.includes("From the editing room."),"published About text");
  assert(doc().querySelector("#contact a").href.startsWith("https://wa.me/12025550142?"),"business WhatsApp destination");
  passed("Mobile homepage settings","Published biography and general contact handoff");
  return {status:"passed",checks:results,browser:navigator.userAgent};
}
let outcome;
try {outcome=await run();}
catch(e){outcome={status:"failed",checks:results,error:e.message,browser:navigator.userAgent};status.textContent="Browser acceptance failed · "+e.message;}
await fetch("/_qa/result",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(outcome)});
if(outcome.status==="passed")status.textContent="Browser acceptance passed";
