const UPSTREAM = "https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app";
const SERVICE = "ai-council-streamlit-compat";
const RELEASE = "api23-streamlit-compat-preflight.1";
const METHODS = new Set(["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]);
const HOP = ["connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailer", "transfer-encoding", "host"];

function json(body, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: {
    "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-content-type-options": "nosniff"
  }});
}

function rewriteLocation(location, publicOrigin) {
  if (!location) return location;
  try {
    const target = new URL(location, UPSTREAM);
    return target.origin === UPSTREAM ? `${publicOrigin}${target.pathname}${target.search}${target.hash}` : location;
  } catch { return location; }
}

function getCookies(headers) {
  if (typeof headers.getSetCookie === "function") return headers.getSetCookie();
  const cookie = headers.get("set-cookie");
  return cookie ? [cookie] : [];
}

export default {
  async fetch(request) {
    const incoming = new URL(request.url);
    if (!incoming.hostname.toLowerCase().endsWith(".workers.dev") || incoming.protocol !== "https:") {
      return new Response("workers.dev HTTPS only", { status: 421, headers: { "cache-control": "no-store" } });
    }
    if (!METHODS.has(request.method)) {
      return new Response("Method Not Allowed", { status: 405, headers: { allow: [...METHODS].join(", "), "cache-control": "no-store" } });
    }

    const path = incoming.pathname.replace(/\/+$/, "") || "/";
    if (path === "/__compat_health") {
      if (request.method !== "GET" && request.method !== "HEAD") {
        return new Response("Method Not Allowed", { status: 405, headers: { allow: "GET, HEAD", "cache-control": "no-store" } });
      }
      return request.method === "HEAD"
        ? new Response(null, { status: 200, headers: { "cache-control": "no-store" } })
        : json({ ok: true, service: SERVICE, release: RELEASE, mode: "isolated-upstream-proxy" });
    }

    try {
      const target = new URL(`${incoming.pathname}${incoming.search}`, UPSTREAM);
      const websocket = request.headers.get("upgrade")?.toLowerCase() === "websocket";
      const headers = new Headers(request.headers);
      for (const name of HOP) headers.delete(name);
      headers.set("origin", UPSTREAM);
      headers.set("x-forwarded-host", incoming.host);
      headers.set("x-forwarded-proto", incoming.protocol.slice(0, -1));
      const referer = headers.get("referer");
      if (referer) {
        try {
          const ref = new URL(referer);
          if (ref.host === incoming.host) headers.set("referer", `${UPSTREAM}${ref.pathname}${ref.search}${ref.hash}`);
        } catch { headers.delete("referer"); }
      }
      if (websocket) {
        headers.set("upgrade", "websocket");
        headers.delete("sec-websocket-key");
        headers.delete("sec-websocket-version");
        headers.delete("sec-websocket-extensions");
      } else {
        headers.delete("upgrade");
      }

      const copied = new Request(target, request);
      const upstreamRequest = new Request(copied, { headers, redirect: "manual" });
      const upstream = await fetch(upstreamRequest);
      if (upstream.status === 101) return upstream;

      const responseHeaders = new Headers(upstream.headers);
      const location = responseHeaders.get("location");
      if (location) responseHeaders.set("location", rewriteLocation(location, incoming.origin));
      const cookies = getCookies(responseHeaders);
      if (cookies.length) {
        responseHeaders.delete("set-cookie");
        for (const cookie of cookies) responseHeaders.append("set-cookie", cookie.replace(/;\s*domain=(?:"[^"]+"|[^;]*)/gi, ""));
      }
      return new Response(upstream.body, { status: upstream.status, statusText: upstream.statusText, headers: responseHeaders });
    } catch {
      return json({ ok: false, service: SERVICE, error: "upstream_unavailable" }, 502);
    }
  }
};
