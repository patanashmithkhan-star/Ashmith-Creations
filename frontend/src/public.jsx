import { useEffect, useRef, useState } from "react";
import {
  ArrowLeft, ArrowRight, ArrowUpRight, ChevronUp, Clapperboard, Film,
  Menu, MessageCircle, Play, Scissors, X,
} from "lucide-react";
import { imageUrl, names, page, track } from "./client";
import { playerURL } from "../../app/static/providers";

const cards = [
  ["stark", "Stark", "View film", Clapperboard],
  ["youtube", "YouTube", "Explore videos", VideoMark],
  ["instagram", "Instagram", "View gallery", InstagramMark],
  ["edits", "Edits", "Discover edits", Scissors],
];

function VideoMark() {
  return <svg aria-hidden="true" viewBox="0 0 32 24" fill="currentColor">
    <path fillRule="evenodd" d="M2 4 Q3 1 7 1 Q16 0 25 1 Q30 1 31 6 Q32 12 31 18 Q30 23 25 23 Q16 24 7 23 Q2 23 1 18 Q0 10 2 4 M13 6.5 V17.5 L22 12 Z"/>
  </svg>;
}

function InstagramMark() {
  return <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.3">
    <rect x="2" y="2" width="20" height="20" rx="6"/>
    <circle cx="12" cy="12" r="4.7"/><circle cx="18" cy="6.2" r="1.3" fill="currentColor" stroke="none"/>
  </svg>;
}

export function Heading({label, title, back = "/", backLabel = "Home"}) {
  return <div className="section-head">
    <a className="back" href={back}><ArrowLeft size={16}/> {backLabel}</a>
    <div className="kicker">{label}</div>
    <h1>{title}</h1>
  </div>;
}

function Text({value}) {
  return (value || "").split(/\n\n+/).map((p, index) => p.trim() && <p className="copy" key={index}>{p}</p>);
}

function Logo() {
  const [failed, setFailed] = useState(false);
  return <a className="small-brand" href="/" aria-label="Ashmith Creations home">
    <img src={(!failed && imageUrl(page.site.logo)) || "/static/monogram.svg"} width="88" height="88" alt="" onError={() => setFailed(true)}/>
  </a>;
}

export function Navigation() {
  const [open, setOpen] = useState(false);
  const isHome = page.screen === "home";
  const left = <><a href="/" aria-current={isHome ? "page" : undefined}>Home</a><a href="/#work">Work</a></>;
  const right = <>{page.site.about && <a href="/#about">About</a>}<a href="/#contact">Contact <ArrowUpRight size={16}/></a></>;
  return <header className="site-nav" onKeyDown={e => {if (e.key === "Escape") setOpen(false);}}>
    <nav aria-label="Primary"><div className="navpair">{left}</div><Logo/><div className="navpair">{right}</div></nav>
    <details className="mobile-nav" open={open} onToggle={e => setOpen(e.currentTarget.open)}>
      <summary aria-label={open ? "Close menu" : "Menu"}>{open ? <X/> : <Menu/>}</summary>
      <nav aria-label="Mobile navigation" onClick={() => setOpen(false)}>{left}{right}</nav>
    </details>
  </header>;
}

function Enquiry({title = ""}) {
  const number = page.site.whatsapp;
  if (!number) return <p className="muted">Enquiries are currently unavailable.</p>;
  const message = title ? "Hi Ashmith Creations, I’m interested in " + title + "."
    : "Hi Ashmith Creations, I’d like to enquire about your work.";
  const href = "https://wa.me/" + number.replace(/^\+/, "") + "?" + new URLSearchParams({text: message});
  return <a className="btn primary" href={href} onClick={() => track("whatsapp_open", title ? "project" : "general")}>
    <MessageCircle size={19}/>{title ? "Enquire about this edit" : "Contact on WhatsApp"} <ArrowUpRight size={19}/>
  </a>;
}

function Tile({card, number}) {
  const [key, name, action, Icon] = card;
  const [failed, setFailed] = useState(false);
  const asset = !failed && page.site.cards?.[key];
  const fallback = "/static/art/" + key;
  const src = imageUrl(asset) || fallback + ".webp";
  const sources = asset ? imageUrl(asset, "thumb") + " 500w, " + src + " 1800w"
    : fallback + "-480.webp 480w, " + src + " 624w";
  return <a className={"tile " + key} href={"/" + key} onClick={() => track("section_open", key)}>
    <img className="tile-art" width="624" height="624" alt="" src={src} srcSet={sources}
      sizes="(max-width:600px) 64vw, (max-width:900px) 45vw, 23vw"
      fetchPriority={number === 1 ? "high" : "auto"} onError={() => setFailed(true)}/>
    <div className="tile-shade"/>
    <span className="tile-index" aria-hidden="true">0{number}<i/></span>
    <div className="tile-bottom">
      <div className="tile-symbol" aria-hidden="true"><Icon strokeWidth={1.8}/></div>
      <h2>{name}</h2>
      <span className="tile-cta">{action}<ArrowRight size={17} aria-hidden="true"/></span>
    </div>
  </a>;
}

export function Home() {
  return <div className="home-wrap">
    <section className="mast">
      <h1><span>Ashmith</span> Creations</h1>
      <p>Digital artistry <i/> Cinematic content <i/> Creative edits</p>
    </section>
    <section className="tiles" id="work" aria-label="Explore the portfolio">
      {cards.map((card, i) => <Tile key={card[0]} card={card} number={i + 1}/>)}
    </section>
    {page.site.about && <section className="about" id="about"><h2>About</h2><Text value={page.site.about}/></section>}
    <section className={"contact" + (!page.site.whatsapp ? " unconfigured" : "")} id="contact" tabIndex={-1}>
      <h2>Contact</h2><Enquiry/>
    </section>
  </div>;
}

function GalleryCard({item}) {
  const {id, title, kind, url, provider, thumbnail, cover, alt} = item;
  const href = url || (kind === "film" ? "/films/" : "/edits/") + id;
  const art = imageUrl(thumbnail || cover, "thumb") || "/static/art/" + (kind === "film" ? "stark" : "edits") + ".webp";
  return <a className="gallery-card" data-record={id} data-kind={kind} data-provider={provider} href={href}
    onClick={() => url && track("social_open", kind + "." + provider)}>
    <img src={art} width="500" height="330" loading="lazy" alt={alt || ""}/>
    <div><h2>{title}</h2>
      <span className="line-link">{url ? "Open on " + names[provider] : kind === "film" ? "View film" : "View project"}
        {url ? <ArrowUpRight size={16}/> : <ArrowRight size={16}/>}</span>
    </div>
  </a>;
}

function Gallery() {
  const {kind, data} = page;
  const [items, setItems] = useState(data.items);
  const [cursor, setCursor] = useState(data.next);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const title = kind === "film" ? "More films" : names[kind];
  const empty = {film: "additional films", project: "edits", instagram: "Instagram posts", youtube: "YouTube videos"};
  async function more() {
    setLoading(true);
    try {
      const response = await fetch("/api/sections/" + kind + "?cursor=" + encodeURIComponent(cursor));
      if (!response.ok) throw new Error();
      const result = await response.json();
      const ids = new Set(items.map(item => item.id));
      const fresh = result.items.filter(item => !ids.has(item.id));
      setItems([...items, ...fresh]);
      setCursor(result.next);
      setMessage(fresh.length + " more items loaded.");
    } catch {
      setMessage("Could not load this page. Try again.");
    } finally {
      setLoading(false);
    }
  }
  return <div className="wrap">
    <Heading label="Ashmith Creations" title={title}/>
    <div className="gallery" id="collection">
      {items.map(item => <GalleryCard item={item} key={item.id}/>)}
      {!items.length && <div className="empty"><Film size={32} aria-hidden="true"/>
        <p>No {empty[kind]} published yet.</p><a className="line-link" href="/#work">Explore other work <ArrowRight size={16}/></a>
      </div>}
    </div>
    <div id="pager">{cursor && <button className="btn" onClick={more} disabled={loading}>{loading ? "Loading…" : "Load more"}</button>}
      <span role="status">{message}</span></div>
  </div>;
}

function Player({row, kind}) {
  const [attempt, setAttempt] = useState(0);
  const [status, setStatus] = useState("idle");
  const frame = useRef(null);
  useEffect(() => {
    const element = frame.current;
    if (!element) return;
    // Frame errors do not bubble, and a provider may render an error document as a successful load.
    const failed = () => setStatus("failed");
    element.addEventListener("error", failed);
    return () => element.removeEventListener("error", failed);
  }, [attempt]);
  useEffect(() => {
    if (status !== "loading") return;
    const timer = setTimeout(() => setStatus("failed"), 10000);
    return () => clearTimeout(timer);
  }, [attempt, status]);
  if (!row.url) return <p className="muted">A video link is needed for this entry.</p>;
  const title = row.label || "Video";
  const provider = names[row.provider];
  const load = () => {
    setStatus("loading");
    setAttempt(n => n + 1);
    track("play_request", kind + "." + row.provider);
  };
  return <div className="player" data-provider={row.provider}>
    <div className="player-frame">
      {attempt ? <iframe key={attempt} ref={frame} title={title} allow="autoplay; encrypted-media; picture-in-picture; fullscreen"
        allowFullScreen referrerPolicy="strict-origin-when-cross-origin" src={playerURL(row.provider, new URL(row.url))}
        onLoad={() => setStatus(old => old === "loading" ? "ready" : old)}/>
        : <button className="play" aria-label={"Play " + title} onClick={load}><Play size={17} fill="currentColor"/>Play video</button>}
    </div>
    <div className="player-caption"><strong>{title}</strong><a href={row.url}>Open on {provider} ↗</a></div>
    <div className="player-status" role="status">
      {status === "loading" && "Loading the " + provider + " player…"}
      {status === "failed" && "The player could not load. Open the original or "}
      {(status === "ready" || status === "failed") && <button className="plain" onClick={load}>Retry</button>}
    </div>
  </div>;
}

function Photo({asset, alt, name}) {
  if (!asset) return <p className="muted">Image pending.</p>;
  return <figure><img className="work-image" src={imageUrl(asset)} loading="lazy" alt={alt || ""}/>
    {name && <figcaption>{name}</figcaption>}</figure>;
}

export function FilmDetail() {
  const film = page.item.payload;
  return <article className="wrap detail">
    <Heading label="Short film" title={film.title || "Untitled film"}/>
    <Text value={film.synopsis}/>
    {film.poster && <Photo asset={film.poster} alt={film.poster_alt}/>}
    <section><h2>Trailers</h2>
      {film.trailers?.length ? film.trailers.map((row, index) => <Player key={index} row={row} kind="film"/>)
        : <p className="muted">No trailers published yet.</p>}
    </section>
    <section><h2>Characters</h2><div className="characters">
      {film.characters?.length ? film.characters.map((row, index) => <Photo key={index} {...row}/>)
        : <p className="muted">No characters published yet.</p>}
    </div></section>
    {page.moreFilms && <a className="btn" href="/films">More films <ArrowRight size={16}/></a>}
  </article>;
}

export function Project() {
  const project = page.item.payload;
  useEffect(() => {track("edit_detail_view", "project");}, []);
  return <article className="wrap detail">
    <Heading label="Edits" title={project.title || "Untitled project"} back="/edits" backLabel="Edits"/>
    <Text value={project.description}/>
    <div className="media-list">
      {project.media?.length ? project.media.map((row, index) => row.kind === "video"
        ? <Player key={index} row={row} kind="project"/> : <Photo key={index} {...row}/>)
        : <p className="muted">No project media yet.</p>}
    </div>
    <Enquiry title={project.title}/>
  </article>;
}

export function SocialPreview() {
  const {title, thumbnail, alt, url, provider} = page.item.payload;
  return <article className="wrap detail">
    <Heading label="Social card preview" title={title || "Untitled card"}/>
    <Photo asset={thumbnail} alt={alt}/>
    {url ? <a className="btn" href={url}>Open on {names[provider]} ↗</a> : <p>Destination pending.</p>}
  </article>;
}

function Unavailable() {
  const isStark = location.pathname === "/stark" && page.status === 404;
  const title = page.status === 404 ? (isStark ? "Stark" : "Content unavailable") : "Please try again";
  const label = page.back === "/edits" ? "Edits" : "Home";
  return <div className="wrap">
    <Heading title={title} label={isStark ? "Short film" : "Portfolio"} back={page.back} backLabel={label}/>
    <div className="empty">
      <Film size={32} aria-hidden="true"/><p>{isStark ? "Film details are currently unavailable." : page.message}</p>
      <a href={page.back} className="line-link">Return to {label} <ArrowRight size={16}/></a>
      {page.moreFilms && <a href="/films" className="btn">More films →</a>}
      {(page.status >= 500 || page.status === 429) && <button className="btn" onClick={() => location.reload()}>Retry</button>}
    </div>
  </div>;
}

export function PublicPage() {
  switch (page.screen) {
    case "home": return <Home/>;
    case "film": return <FilmDetail/>;
    case "project": return <Project/>;
    case "gallery": return <Gallery/>;
    case "privacy": return <article className="wrap detail"><Heading label="Ashmith Creations" title="Privacy"/><Text value={page.notice}/></article>;
    default: return <Unavailable/>;
  }
}

export function Footer() {
  return <footer className="foot">
    <span>© {new Date().getFullYear()} <a href="/">Ashmith Creations</a></span>
    <a href="/privacy">Privacy</a>
    <a className="top" href="#top" aria-label="Back to top"><ChevronUp size={17}/></a>
  </footer>;
}
