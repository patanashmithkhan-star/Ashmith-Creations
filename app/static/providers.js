/** @typedef {"youtube"|"instagram"} VideoProvider */
/**
 * Construct the official player URL from the canonical URL returned by the server.
 * @param {VideoProvider} provider
 * @param {URL} url
 * @returns {string}
 */
export function playerURL(provider, url) {
  if (provider === "youtube" && url.origin === "https://www.youtube.com") {
    const id = url.searchParams.get("v");
    if (id && /^[A-Za-z0-9_-]{11}$/.test(id)) {
      return "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1";
    }
  }
  if (provider === "instagram" && url.origin === "https://www.instagram.com" &&
      /^\/(?:p|reel)\/[A-Za-z0-9_-]{1,64}\/$/.test(url.pathname)) {
    return url.origin + url.pathname + "embed/";
  }
  throw new TypeError("Unsupported video reference");
}
/** @param {string} value @param {number} maximum */
export function withinTextLimit(value, maximum) {
  return Array.from(value).length <= maximum;
}
