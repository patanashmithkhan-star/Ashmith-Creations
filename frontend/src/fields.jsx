import { useRef, useState } from "react";
import { imageUrl, names, page, write } from "./client";
import { withinTextLimit } from "../../app/static/providers";

function Text({label, value = "", change, max = 120, type = "text"}) {
  const Input = type === "textarea" ? "textarea" : "input";
  const invalid = !withinTextLimit(value, max);
  return <label>{label}
    <Input type={type === "textarea" ? undefined : type} value={value} aria-invalid={invalid}
      onChange={event => change(event.target.value)}/>
    {invalid && <span className="error">Use at most {max} characters.</span>}
  </label>;
}

function Upload({label, value, change, onBusy}) {
  const [note, setNote] = useState("");
  const input = useRef(null);
  async function upload(event) {
    const file = event.target.files[0];
    if (!file) return;
    input.current.value = "";
    if (file.size > page.maxBytes) {
      setNote("Choose a file smaller than " + (page.maxBytes / 1048576).toFixed(1) + " MB.");
      return;
    }
    onBusy(true);
    setNote("Uploading and checking image…");
    try {
      const asset = await write("/api/uploads", file);
      change(asset.id);
      setNote("Image ready.");
    } catch (err) {
      setNote(err.message);
    } finally {
      onBusy(false);
    }
  }
  return <div className="field">
    <label>{label}<input ref={input} type="file" accept="image/jpeg,image/png,image/webp" onChange={upload}/></label>
    {value && <img className="asset-preview" alt="Selected image" src={imageUrl(value, "thumb", true)}/>}
    <span className="hint" role="status">{note}</span>
    {value && <button className="btn" type="button" onClick={() => {change(""); setNote("");}}>Remove image</button>}
  </div>;
}

function Provider({label, value, change}) {
  return <label>{label}
    <select value={value} onChange={event => change(event.target.value)}>
      <option value="youtube">YouTube</option><option value="instagram">Instagram</option>
    </select>
  </label>;
}

function Video({row, update}) {
  return <>
    <Text label="Video label" value={row.label} max={160} change={label => update({label})}/>
    <Provider label="Video platform" value={row.provider} change={provider => update({provider, confirmed_video: false})}/>
    <Text label="Video link" type="url" max={2048} value={row.url} change={url => update({url, confirmed_video: false})}/>
    {row.provider === "instagram" && row.url?.includes("/p/") &&
      <label className="check"><input type="checkbox" checked={!!row.confirmed_video}
        onChange={event => update({confirmed_video: event.target.checked})}/>
        I verified that this Instagram post contains video.
      </label>}
  </>;
}

const templates = {
  video: {kind: "video", label: "", provider: "youtube", url: "", confirmed_video: false},
  image: {kind: "image", asset: "", alt: ""},
  character: {name: "", asset: "", alt: ""},
};

function Rows({title, list = [], change, choices, onBusy}) {
  function move(index, delta) {
    const next = [...list];
    const [entry] = next.splice(index, 1);
    next.splice(index + delta, 0, entry);
    change(next);
  }
  return <section className="editor-group"><h2>{title}</h2>
    {list.map((row, index) => {
      const character = !row.kind;
      const update = fields => change(list.map((item, i) => i === index ? {...item, ...fields} : item));
      return <div className="row-fields" key={index}>
        <h3>{character ? "Character" : row.kind === "video" ? "Video" : "Image"} {index + 1}</h3>
        {row.kind === "video" ? <Video row={row} update={update}/> : <>
          {character && <Text label="Character name" value={row.name} change={name => update({name})}/>}
          <Upload label={character ? "Character photograph" : "Project image"} value={row.asset}
            onBusy={onBusy} change={asset => update({asset})}/>
          <Text label={character ? "Photo alternative text" : "Image alternative text"} max={250} value={row.alt} change={alt => update({alt})}/>
        </>}
        <div className="row-actions">
          <button type="button" className="btn" disabled={!index} onClick={() => move(index, -1)}>Move up</button>
          <button type="button" className="btn" disabled={index === list.length - 1} onClick={() => move(index, 1)}>Move down</button>
          <button type="button" className="btn" onClick={() => change(list.filter((_, i) => i !== index))}>Remove entry</button>
        </div>
      </div>;
    })}
    <div className="row-actions">
      {Object.entries(choices).map(([label, type]) =>
        <button className="btn" type="button" key={type} disabled={list.length >= 500}
          onClick={() => change([...list, {...templates[type]}])}>Add {label}</button>)}
    </div>
  </section>;
}

export function Fields({data, update, onBusy}) {
  function bind(key) {
    return {value: data[key], change: value => update({[key]: value})};
  }
  if (page.kind === "film") return <>
    <section className="editor-group"><h2>Film information</h2>
      <Text label="Film title" {...bind("title")}/>
      <Text label="Synopsis" type="textarea" max={5000} {...bind("synopsis")}/>
      <Upload label="Poster (optional)" onBusy={onBusy} {...bind("poster")}/>
      <Text label="Poster alternative text" max={250} {...bind("poster_alt")}/>
    </section>
    <Rows title="Trailers" list={data.trailers} change={trailers => update({trailers})} choices={{trailer: "video"}} onBusy={onBusy}/>
    <Rows title="Characters" list={data.characters} change={characters => update({characters})} choices={{character: "character"}} onBusy={onBusy}/>
  </>;
  if (page.kind === "project") return <>
    <section className="editor-group"><h2>Project</h2>
      <Text label="Project title" {...bind("title")}/>
      <Text label="Shared description" type="textarea" max={5000} {...bind("description")}/>
    </section>
    <Rows title="Project media" list={data.media} change={media => update({media})}
      choices={{image: "image", video: "video"}} onBusy={onBusy}/>
  </>;
  if (page.kind === "settings") return <>
    <section className="editor-group"><h2>Public contact</h2>
      <Text label="Business WhatsApp number (international format)" type="tel" max={36} {...bind("whatsapp")}/>
      <span className="hint">Start with + and your country code. Publishing makes this number visible in WhatsApp links.</span>
      <Text label="About Ashmith Creations" type="textarea" max={5000} {...bind("about")}/>
    </section>
    <section className="editor-group"><h2>Homepage artwork</h2>
      <Upload label="Circular logo" onBusy={onBusy} {...bind("logo")}/>
      {Object.entries({stark: "Stark", youtube: names.youtube, instagram: names.instagram, edits: "Edits"}).map(([key, title]) =>
        <Upload key={key} label={title + " artwork"} value={data.cards?.[key]} onBusy={onBusy}
          change={asset => update({cards: {...data.cards, [key]: asset}})}/>)}
    </section>
  </>;
  return <section className="editor-group"><h2>Gallery card</h2>
    <Text label="Card title" {...bind("title")}/>
    <Upload label="Thumbnail" onBusy={onBusy} {...bind("thumbnail")}/>
    <Text label="Thumbnail alternative text" max={250} {...bind("alt")}/>
    {page.kind === "instagram" && <Provider label="Destination platform" {...bind("provider")}/>}
    <Text label="Destination link" type="url" max={2048} {...bind("url")}/>
  </section>;
}
