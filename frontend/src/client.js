export const page = JSON.parse(document.getElementById("portfolio-data").textContent);

export const names = {
  film: page.phase2 ? "Films" : "Stark", youtube: "YouTube", instagram: "Instagram",
  project: "Edits", settings: "Site settings",
};

export function imageUrl(id, size = "display", privateImage = page.screen === "preview") {
  if (!id) return "";
  return "/media/" + encodeURIComponent(id) + "/" + size + (privateImage ? "?preview=1" : "");
}

export function editorUrl(record) {
  return record.kind === "settings" ? "/admin/settings" : "/admin/content/" + record.kind + "/" + record.id;
}

export function track(name, dimension) {
  if (!page.analytics) return;
  fetch("/api/events", {
    method: "POST", keepalive: true, credentials: "same-origin",
    headers: {"Content-Type": "application/json", "X-Portfolio-Event": "1"},
    body: JSON.stringify({name, dimension}),
  }).catch(() => {});
}

const inFlight = new Map();
let csrf = document.querySelector('meta[name="csrf-token"]')?.content;

// Retry a lost acknowledgement using the same operation key as the original write.
export async function write(url, data, method = "POST") {
  const binary = data instanceof File;
  const body = binary ? data : JSON.stringify(data);
  const signature = method + url + (binary ? [data.name, data.size, data.lastModified].join("/") : body);
  const key = inFlight.get(signature) || Array.from(crypto.getRandomValues(new Uint32Array(4))).join("-");
  inFlight.set(signature, key);
  const headers = {
    "X-CSRF-Token": csrf, "X-Operation-Key": key,
    "Content-Type": binary ? data.type : "application/json",
  };
  if (binary) headers["X-File-Extension"] = data.name.split(".").pop().toLowerCase();
  let response;
  try {
    response = await fetch(url, {method, headers, body, credentials: "same-origin"});
  } catch {
    throw new Error("Connection interrupted. Repeat the action to check its result.");
  }
  const result = await response.json().catch(() => null);
  if (!result) throw new Error("The server could not confirm this action. Please retry.");
  if (response.status < 500 && response.status !== 429) inFlight.delete(signature);
  if (!response.ok) {
    if (response.status === 401 || response.status === 403) {
      // Signing in on another tab rotates the cookie. Get a matching token on return.
      window.addEventListener("focus", async () => {
        try {
          const refresh = await fetch("/api/session", {credentials: "same-origin"});
          if (refresh.ok) csrf = (await refresh.json()).csrf;
        } catch {
          // The next write displays a connection error if the network is still down.
        }
      }, {once: true});
    }
    const prefix = result.field ? result.field + " — " : "";
    const error = new Error(prefix + (result.error || "Request failed."));
    error.status = response.status;
    throw error;
  }
  return result;
}

export function changeVisibility(record, action) {
  return write("/api/admin/records/" + record.id + "/" + action, {
    version: record.version, revision: action === "publish" ? record.work : "",
  });
}
