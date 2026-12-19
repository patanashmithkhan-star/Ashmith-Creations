import { useEffect, useRef, useState } from "react";
import { changeVisibility, editorUrl, names, page, write } from "./client";
import { useDecision } from "./dialog";
import { Fields } from "./fields";
import { Heading } from "./public";

const messages = {
  publish: "Publish the latest saved revision for visitors?",
  unpublish: "Hide this item from visitors? You can restore its last release.",
  restore: "Restore the last published version? A newer working draft stays private.",
};

export function Editor({guard}) {
  const [item, setItem] = useState(page.record);
  const [data, setData] = useState(page.payload);
  const [status, setStatus] = useState("");
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);
  const dirty = useRef(false);
  const statusNode = useRef(null);
  const ask = useDecision();
  const {kind} = page;
  const title = page.payload.title || ({settings: "Site settings", project: "New project", film: "New film"}[kind] || "New item");

  function update(changes) {
    setData(current => ({...current, ...changes}));
    dirty.current = true;
    setStatus("Unsaved changes");
    setError(null);
  }

  useEffect(() => {
    function protect(event) {
      if (dirty.current) {
        event.preventDefault();
        event.returnValue = "";
      }
    }
    window.addEventListener("beforeunload", protect);
    return () => window.removeEventListener("beforeunload", protect);
  }, []);

  async function save() {
    if (item && !dirty.current) return item;
    const params = {kind, payload: data};
    if (item) params.version = item.version;
    const next = await write("/api/admin/records" + (item ? "/" + item.id : ""), params, item ? "PUT" : "POST");
    setItem(next);
    dirty.current = false;
    if (!item) history.replaceState(null, "", editorUrl(next));
    setStatus("Draft saved. The public version stays the same.");
    return next;
  }

  async function perform(task) {
    if (busy) return false;
    setBusy(true);
    setError(null);
    try {
      await task();
      return true;
    } catch (err) {
      setError(err);
      statusNode.current?.focus();
      return false;
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    guard.current = async () => {
      if (busy) return false;
      if (!dirty.current) return true;
      const choice = await ask("Leave the editor?", "You have unsaved changes.", ["Stay", "Discard changes", "Save draft"]);
      if (choice === "Save draft") return perform(save);
      if (choice !== "Discard changes") return false;
      dirty.current = false;
      return true;
    };
    return () => {guard.current = null;};
  });

  async function preview() {
    let saved;
    const ok = await perform(async () => {saved = await save();});
    if (ok) location.assign("/admin/preview/" + saved.id + "/" + saved.work);
  }

  async function visibility(action) {
    if (dirty.current) {
      setError(new Error("Save or discard your unsaved changes before changing visibility."));
      return;
    }
    const label = action[0].toUpperCase() + action.slice(1);
    if (await ask(label + "?", messages[action], ["Cancel", label]) !== label) return;
    await perform(async () => {
      const next = await changeVisibility(item, action);
      setItem(next);
      setStatus("Visibility: " + next.state + (next.pending ? ". A newer draft is private." : "."));
    });
  }

  return <section className="admin-wrap">
    <Heading label={names[kind]} title={title} back="/admin" backLabel="Dashboard"/>
    <form id="editor" noValidate onSubmit={event => {event.preventDefault(); perform(save);}}>
      <fieldset id="fields" disabled={busy}>
        <Fields data={data} update={update} onBusy={setBusy}/>
      </fieldset>
      <div className="savebar">
        <div id="editor-status" tabIndex="-1" ref={statusNode} role="alert" className={error ? "error" : ""}>
          {error?.message || status}
          {error?.status === 401 && <a target="_blank" rel="noopener" href="/admin/login"> Sign in again</a>}
          {error?.status === 409 && <button type="button" className="btn" onClick={() => {
            dirty.current = false;
            location.reload();
          }}>Reload saved version</button>}
        </div>
        <div id="commands">
          <button className="btn primary" disabled={busy}>Save draft</button>
          <button className="btn" type="button" onClick={preview} disabled={busy}>Preview</button>
          {item && <>
            <button className="btn" type="button" onClick={() => visibility("publish")} disabled={busy}>Publish</button>
            {item.state === "live" && <button type="button" className="btn" disabled={busy} onClick={() => visibility("unpublish")}>Unpublish</button>}
            {item.state === "hidden" && <button type="button" className="btn" disabled={busy} onClick={() => visibility("restore")}>Restore</button>}
            <span className={"badge " + item.state}>{item.state}{item.pending && " · unpublished changes"}</span>
          </>}
        </div>
      </div>
    </form>
  </section>;
}
