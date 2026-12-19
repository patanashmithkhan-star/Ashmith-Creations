import { useEffect, useRef, useState } from "react";
import { ArrowRight } from "lucide-react";
import { changeVisibility, editorUrl, names, page, write } from "./client";
import { FilmDetail, Heading, Home, Navigation, Project, SocialPreview } from "./public";
import { DecisionsProvider, useDecision } from "./dialog";
import { Editor } from "./editor";

function Auth() {
  const mode = page.mode;
  const login = mode === "login";
  const reset = mode === "reset";
  const [token] = useState(() => new URLSearchParams(location.hash.slice(1)).get("token"));
  const [message, setMessage] = useState(reset && !token ? "This reset link is missing or incomplete." : "");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (reset) history.replaceState(null, "", location.pathname);
  }, [reset]);
  async function submit(event) {
    event.preventDefault();
    if (busy) return;
    const form = Object.fromEntries(new FormData(event.currentTarget));
    if (login) form.return_to = new URLSearchParams(location.search).get("next") || "/admin";
    if (reset) form.token = token;
    setBusy(true);
    setMessage("");
    try {
      const result = await write("/api/" + mode, form);
      if (result.redirect) location.replace(result.redirect);
      else setMessage(result.message);
    } catch (error) {
      setMessage(error.message);
    } finally {
      setBusy(false);
    }
  }
  return <section className="auth-box">
    <img src="/static/monogram.svg" width="70" height="70" alt=""/>
    <h1>{login ? "Admin sign in" : reset ? "Choose a new password" : "Reset your password"}</h1>
    <p>{login ? "Sign in to manage the portfolio." : reset ? "Use a passphrase of at least 15 characters." : "Enter the admin email to request a private reset link."}</p>
    <form data-auth={mode} onSubmit={submit}>
      {!reset && <label>Email address<input type="email" name="email" autoComplete="username" required maxLength={254}/></label>}
      {mode !== "forgot" && <label>{reset ? "New password" : "Password"}
        <input type="password" name="password" autoComplete={reset ? "new-password" : "current-password"} required maxLength={256}/>
      </label>}
      {reset && <label>Confirm new password<input type="password" name="confirmation" autoComplete="new-password" required maxLength={256}/></label>}
      <p role="alert" className="form-status">{message}{reset && message && <> <a href="/admin/forgot">Request a new link</a></>}</p>
      <button type="submit" className="btn primary" disabled={busy || (reset && !token)}>
        {busy ? "Submitting…" : login ? "Sign in" : reset ? "Set password" : "Send reset link"}
      </button>
    </form>
    {login ? <a href="/admin/forgot">Forgot password?</a> : <a href="/admin/login">Back to sign in</a>}
  </section>;
}

function Records() {
  if (!page.data.items.length) return <p>No matching items.</p>;
  return <ul className="records">{page.data.items.map(item => <li key={item.id} className="record">
    <div><a href={editorUrl(item)}>{item.title}</a><span>{names[item.kind]}</span></div>
    <div><span className={"badge " + item.state}>{item.state}</span>{item.pending && <small>Unpublished changes</small>}</div>
    <a href={editorUrl(item)} className="line-link">Edit <ArrowRight size={15}/></a>
  </li>)}</ul>;
}

function Dashboard() {
  return <section className="admin-wrap">
    <Heading label="Publishing panel" title="Dashboard"/>
    <div className="studio-tiles">
      {Object.entries(names).map(([kind, name]) =>
        <a key={kind} href={kind === "settings" ? "/admin/settings" : "/admin/content/" + kind}>
          {name}<ArrowRight size={16}/>
        </a>)}
    </div>
    <h2>Content</h2><Records/>
  </section>;
}

function Inventory() {
  const {kind, status, data} = page;
  const create = kind !== "settings" && (kind !== "film" || page.phase2);
  return <section className="admin-wrap">
    <Heading label="Manage content" title={names[kind]} back="/admin" backLabel="Dashboard"/>
    <div className="toolbar">
      <form>
        <label>Visibility<select name="status" defaultValue={status}>
          {["all", "draft", "live", "hidden"].map(state =>
            <option key={state} value={state}>{state[0].toUpperCase() + state.slice(1)}</option>)}
        </select></label>
        <button className="btn">Filter</button>
      </form>
      {create && <a className="btn primary" href={"/admin/content/" + kind + "/new"}>
        Add {kind === "project" ? "project" : kind === "film" ? "film" : "item"}
      </a>}
    </div>
    <Records/>
    {data.next && <a className="btn" href={"?" + new URLSearchParams({status, cursor: data.next})}>Next page →</a>}
  </section>;
}

function Preview() {
  const {record, revision} = page;
  const ask = useDecision();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const current = record.work === revision;
  const Content = {film: FilmDetail, project: Project, settings: Home}[record.kind] || SocialPreview;
  async function publish() {
    const choice = await ask("Publish this revision?", "Visitors will see this saved revision.", ["Cancel", "Publish"]);
    if (choice !== "Publish") return;
    setBusy(true);
    try {
      await changeVisibility(record, "publish");
      location.assign(editorUrl(record));
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }
  return <>
    <div className="preview-bar">
      <strong>Private draft preview</strong><a href={editorUrl(record)}>Back to editor</a>
      <button id="preview-publish" className="btn" disabled={!current || busy} onClick={publish}>
        {current ? "Publish this revision" : "An updated draft exists"}
      </button>
      {error && <span role="alert">{error}</span>}
    </div>
    <Navigation/><main id="main"><Content/></main>
  </>;
}

function Studio() {
  const guard = useRef(null);
  const [error, setError] = useState("");
  const Screen = {auth: Auth, dashboard: Dashboard, inventory: Inventory, editor: Editor}[page.screen];
  async function logout() {
    if (guard.current && !await guard.current()) return;
    try {
      await write("/api/logout", {});
      location.replace("/admin/login");
    } catch (err) {
      setError(err.message);
    }
  }
  async function navigate(event) {
    const link = event.target.closest("a");
    if (!guard.current || !link || event.metaKey || event.ctrlKey || event.shiftKey || link.target === "_blank") return;
    event.preventDefault();
    if (await guard.current()) location.assign(link.href);
  }
  return <div onClick={navigate}>
    <header className="studio-nav">
      <a className="studio-brand" href={page.screen === "auth" ? "/" : "/admin"}><img src="/static/monogram.svg" alt=""/>Ashmith Creations</a>
      <span className="studio-label">Publishing panel</span>
      {page.screen !== "auth" && <nav aria-label="Admin navigation">
        <a href="/admin">Dashboard</a><a href="/admin/settings">Settings</a><a href="/">View site</a>
        <button type="button" className="plain" data-logout onClick={logout}>Sign out</button>
      </nav>}
    </header>
    {error && <p className="toast" role="alert">{error}</p>}
    <main id="main"><Screen guard={guard}/></main>
  </div>;
}

export default function PrivatePage() {
  return <DecisionsProvider>{page.screen === "preview" ? <Preview/> : <Studio/>}</DecisionsProvider>;
}
