"""Escaped public markup for initial paint and browsers without JavaScript."""
from html import escape
from urllib.parse import quote, urlencode
from .core import ROOT, digest
from . import release

STATIC_VERSION = digest(b"".join(p.read_bytes() for p in
    (ROOT/"static"/"site.css", ROOT/"static"/"build"/"portfolio.js") if p.is_file()))[:12]

def e(value):
    return escape(str(value if value is not None else ""),quote=True)
def img(id_,thumb=False,private=False):
    if not id_:return ""
    return "/media/"+quote(id_,safe="")+"/"+("thumb" if thumb else "display")+("?preview=1" if private else "")
def textblock(value):
    return "".join("<p>"+e(part).replace("\n","<br>")+"</p>" for part in value.split("\n\n") if part.strip())
def head(label,title,back="/",back_title="Home"):
    return f'<div class="section-head"><a class="back" href="{e(back)}">← {e(back_title)}</a><div class="kicker">{e(label)}</div><h1>{e(title)}</h1></div>'
def empty(message,back="/",label="Back to home"):
    return f'<div class="empty"><p>{e(message)}</p><a href="{e(back)}" class="line-link">{e(label)} <span>→</span></a></div>'
def whatsapp(settings,title=""):
    number=settings.get("whatsapp")
    if not number:return '<p class="muted">Enquiries are currently unavailable.</p>'
    wording=("Hi Ashmith Creations, I’m interested in "+title+"." if title else "Hi Ashmith Creations, I’d like to enquire about your work.")
    url="https://wa.me/"+number.lstrip("+")+"?"+urlencode({"text":wording})
    label="Enquire about this edit" if title else "Contact on WhatsApp"
    return f'<a class="btn primary" href="{e(url)}">{e(label)} <span aria-hidden="true">↗</span></a>'
TILES={"stark":("Stark","View film"),"youtube":("YouTube","Explore videos"),"instagram":("Instagram","View gallery"),"edits":("Edits","Discover edits")}
def home_body(settings):
    logo = img(settings.get("logo")) or "/static/monogram.svg"
    tile = []
    for n, (key, (name, action)) in enumerate(TILES.items(), 1):
        custom = (settings.get("cards") or {}).get(key)
        art = img(custom) or f"/static/art/{key}.webp"
        small = img(custom, thumb=True) if custom else f"/static/art/{key}-480.webp"
        sources = f"{e(small)} 500w, {e(art)} 1800w" if custom else f"{small} 480w, {art} 624w"
        priority = 'fetchpriority="high"' if n == 1 else ''
        tile.append(f"""
        <a class="tile {key}" href="/{key}">
          <img class="tile-art" src="{e(art)}" srcset="{sources}"
            sizes="(max-width:600px) 64vw, (max-width:900px) 45vw, 23vw" alt="" width="624" height="624" {priority}>
          <div class="tile-shade"></div><span class="tile-index" aria-hidden="true">0{n}<i></i></span>
          <div class="tile-bottom"><h2>{name}</h2><span class="tile-cta">{action} →</span></div>
        </a>""")
    about_link = '<a href="/#about">About</a>' if settings.get("about") else ""
    about = f'<section class="about" id="about"><h2>About</h2>{textblock(settings["about"])}</section>' if about_link else ""
    contact = "contact" if settings.get("whatsapp") else "contact unconfigured"
    return f"""
      <header class="site-nav"><nav aria-label="Primary">
        <div class="navpair"><a href="/" aria-current="page">Home</a><a href="/#work">Work</a></div>
        <a class="small-brand" href="/"><img src="{e(logo)}" width="88" height="88" alt="Ashmith Creations home"></a>
        <div class="navpair">{about_link}<a href="/#contact">Contact ↗</a></div>
      </nav>
      <details class="mobile-nav"><summary>Menu</summary><nav><a href="/">Home</a><a href="/#work">Work</a>{about_link}<a href="/#contact">Contact</a></nav></details>
      </header>
      <div class="home-wrap">
        <section class="mast"><h1><span>Ashmith</span> Creations</h1>
          <p>Digital artistry <i></i> Cinematic content <i></i> Creative edits</p></section>
        <section class="tiles" id="work" aria-label="Explore the portfolio">{"".join(tile)}</section>
        {about}<section class="{contact}" id="contact"><h2>Contact</h2>{whatsapp(settings)}</section>
      </div>"""


def gallery_card(item):
    kind=item["kind"];pic=item.get("thumbnail") or item.get("cover")
    external=kind in ("youtube","instagram")
    destination=item.get("url") if external else ("/films/" if kind=="film" else "/edits/")+item["id"]
    provider={"instagram":"Instagram","youtube":"YouTube"}.get(item.get("provider",""),"")
    source=img(pic,thumb=True) if pic else "/static/art/"+("stark" if kind=="film" else "edits")+".webp"
    return f'''<a class="gallery-card" data-record="{e(item['id'])}" data-kind="{e(kind)}" data-provider="{e(item.get('provider',''))}" href="{e(destination)}"><img width="500" height="330" loading="lazy" src="{e(source)}" alt="{e(item.get('alt',''))}"><div><h2>{e(item['title'])}</h2><span class="line-link">{'Open on '+provider+' ↗' if external else 'View project →' if kind=='project' else 'View film →'}</span></div></a>'''
def gallery_body(kind,data,cursor=""):
    labels={"youtube":("02 / Social","YouTube"),"instagram":("03 / Social","Instagram"),"project":("04 / Portfolio","Edits"),"film":("Film portfolio","More films")}
    label,title=labels[kind];route={"project":"edits","film":"films"}.get(kind,kind)
    cards=''.join(map(gallery_card,data["items"])) or empty("No "+("edits" if kind=="project" else "additional films" if kind=="film" else title+" items")+" published yet.")
    more=f'<a class="btn" data-more href="/{route}?cursor={e(data["next"])}">Load more</a>' if data["next"] else ""
    return f'<div class="wrap">{head(label,title)}<div class="gallery" id="collection">{cards}</div><div id="pager">{more}</div></div>'
def player(row):
    url=row.get("url","");provider=row.get("provider","youtube");label=row.get("label") or "Video"
    if not url:return '<p class="muted">A video link is needed for this entry.</p>'
    return f'''<div class="player" data-provider="{e(provider)}" data-url="{e(url)}" data-title="{e(label)}"><div class="player-frame"><button type="button" class="play" aria-label="Play {e(label)}"><span aria-hidden="true">▶</span>Play video</button></div><div class="player-caption"><strong>{e(label)}</strong><a href="{e(url)}">Open on {'YouTube' if provider=='youtube' else 'Instagram'} ↗</a></div><p class="player-status" role="status"></p></div>'''
def imagefigure(asset,alt,private=False,caption=""):
    caption_html="<figcaption>"+e(caption)+"</figcaption>" if caption else ""
    return f'<figure><img class="work-image" src="{e(img(asset,private=private))}" alt="{e(alt)}" loading="lazy">{caption_html}</figure>' if asset else '<p class="muted">Image pending.</p>'
def film_body(item,private=False,extras=False):
    d=item["payload"]
    cs="".join(imagefigure(ch.get("asset"),ch.get("alt",""),private,ch.get("name") or "Unnamed character") for ch in d.get("characters",[]))
    trailers="".join(player(t) for t in d.get("trailers",[]))
    more='<a href="/films" class="btn">More films →</a>' if extras else ""
    return f'<article class="wrap detail">{head("Short film",d.get("title") or "Untitled film")}{textblock(d.get("synopsis",""))}{imagefigure(d["poster"],d.get("poster_alt",""),private) if d.get("poster") else ""}<section><h2>Trailers</h2>{trailers or "<p class=muted>No trailers published yet.</p>"}</section><section><h2>Characters</h2><div class="characters">{cs or "<p class=muted>No characters published yet.</p>"}</div></section>{more}</article>'
def edit_body(item,settings,private=False):
    d=item["payload"]
    media="".join(player(m) if m["kind"]=="video" else imagefigure(m.get("asset"),m.get("alt",""),private) for m in d.get("media",[]))
    return f'<article class="wrap detail">{head("Edits",d.get("title") or "Untitled project","/edits","Edits")}{textblock(d.get("description",""))}<div class="media-list">{media or "<p class=muted>No project media yet.</p>"}</div>{whatsapp(settings,d.get("title",""))}</article>'
KINDLABEL={"film":"Films" if release.ADDITIONAL_FILMS else "Stark","youtube":"YouTube","instagram":"Instagram","project":"Edits","settings":"Site settings"}
