const UPSTREAM = "https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app";
const UPSTREAM_ORIGIN = new URL(UPSTREAM).origin;
const SHARE_AUTH_ORIGIN = "https://share.streamlit.io";
const SHARE_AUTH_PREFIX = "/_compat_upstream/share.streamlit.io";
const SHARE_COOKIE_PREFIX = "__aic_share_";
const SERVICE = "ai-council-streamlit-compat";
const RELEASE = "api23-streamlit-compat.3-android-update-relay";
const GITHUB_RELEASES_FEED = "https://github.com/Mamoussa1966/free-chat-app/releases.atom";
const ANDROID_RELEASE_TAG = /^android-v1\.0\.\d+$/;
const ANDROID_RELEASE_ASSETS = new Set(["app-debug.apk", "app-debug.apk.sha256"]);
const METHODS = new Set(["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]);
const HOP = ["connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailer", "transfer-encoding", "host"];

function json(body, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: {
    "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-content-type-options": "nosniff"
  }});
}

function mapTargetToPublicUrl(target, publicOrigin) {
  if (target.origin === UPSTREAM_ORIGIN) {
    return `${publicOrigin}${target.pathname}${target.search}${target.hash}`;
  }
  if (target.origin === SHARE_AUTH_ORIGIN) {
    return `${publicOrigin}${SHARE_AUTH_PREFIX}${target.pathname}${target.search}${target.hash}`;
  }
  return null;
}

function rewriteEmbeddedRedirectUri(value, publicOrigin) {
  try {
    const target = new URL(value);
    return mapTargetToPublicUrl(target, publicOrigin) || value;
  } catch {
    return value;
  }
}

function rewriteLocation(location, publicOrigin, sourceOrigin = UPSTREAM_ORIGIN) {
  if (!location) return location;
  try {
    const base = sourceOrigin === SHARE_AUTH_ORIGIN ? SHARE_AUTH_ORIGIN : UPSTREAM;
    const target = new URL(location, base);
    for (const [key, value] of target.searchParams.entries()) {
      if (key === "redirect_uri") {
        target.searchParams.set(key, rewriteEmbeddedRedirectUri(value, publicOrigin));
      }
    }
    return mapTargetToPublicUrl(target, publicOrigin) || location;
  } catch {
    return location;
  }
}

function mapPublicUrlToTarget(value, publicOrigin) {
  try {
    const parsed = new URL(value);
    if (parsed.origin !== publicOrigin) return value;
    if (parsed.pathname === SHARE_AUTH_PREFIX || parsed.pathname.startsWith(`${SHARE_AUTH_PREFIX}/`)) {
      const path = parsed.pathname.slice(SHARE_AUTH_PREFIX.length) || "/";
      return `${SHARE_AUTH_ORIGIN}${path}${parsed.search}${parsed.hash}`;
    }
    return `${UPSTREAM_ORIGIN}${parsed.pathname}${parsed.search}${parsed.hash}`;
  } catch {
    return value;
  }
}

function resolveUpstreamTarget(incoming) {
  const isShareAuth = incoming.pathname === SHARE_AUTH_PREFIX
    || incoming.pathname.startsWith(`${SHARE_AUTH_PREFIX}/`);
  const path = isShareAuth
    ? (incoming.pathname.slice(SHARE_AUTH_PREFIX.length) || "/")
    : incoming.pathname;
  const target = new URL(`${path}${incoming.search}`, isShareAuth ? SHARE_AUTH_ORIGIN : UPSTREAM);
  for (const [key, value] of target.searchParams.entries()) {
    if (key === "redirect_uri") {
      target.searchParams.set(key, mapPublicUrlToTarget(value, incoming.origin));
    }
  }
  return { target, isShareAuth };
}

function rewriteRequestCookies(cookieHeader, isShareAuth, isAppAuthCallback = false) {
  if (!cookieHeader) return "";
  const parts = cookieHeader.split(";").map(part => part.trim()).filter(part => part.includes("="));
  const nameOf = part => part.slice(0, part.indexOf("=")).trim();
  const unnamespace = part => {
    const equals = part.indexOf("=");
    const name = nameOf(part);
    return `${name.slice(SHARE_COOKIE_PREFIX.length)}${part.slice(equals)}`;
  };

  if (isShareAuth) {
    return parts
      .filter(part => nameOf(part).startsWith(SHARE_COOKIE_PREFIX))
      .map(unnamespace)
      .join("; ");
  }

  if (isAppAuthCallback) {
    // Streamlit's /-/login endpoint completes the Share Auth handoff. The browser
    // stores Share Auth cookies on the public Worker host under this namespace, so
    // the callback must receive those cookies under their original names. Restrict
    // this un-namespacing to the exact fixed-upstream callback; all other app routes
    // continue to exclude Share Auth cookies.
    const merged = new Map();
    // Share Auth cookies are authoritative for the callback; insert them first
    // and retain only non-conflicting ordinary app cookies afterwards.
    for (const part of parts) {
      const name = nameOf(part);
      if (name.startsWith(SHARE_COOKIE_PREFIX)) {
        const restored = unnamespace(part);
        merged.set(nameOf(restored), restored);
      }
    }
    for (const part of parts) {
      const name = nameOf(part);
      if (!name.startsWith(SHARE_COOKIE_PREFIX) && !merged.has(name)) merged.set(name, part);
    }
    return [...merged.values()].join("; ");
  }

  return parts.filter(part => !nameOf(part).startsWith(SHARE_COOKIE_PREFIX)).join("; ");
}

function namespaceShareCookie(cookie) {
  const parts = cookie.split(";");
  const first = parts[0] || "";
  const equals = first.indexOf("=");
  if (equals <= 0) return cookie;
  const name = first.slice(0, equals).trim();
  const value = first.slice(equals + 1);
  parts[0] = `${SHARE_COOKIE_PREFIX}${name}=${value}`;
  return parts.filter(part => !part.trim().toLowerCase().startsWith("domain=")).join(";");
}

function getCookies(headers) {
  if (typeof headers.getSetCookie === "function") return headers.getSetCookie();
  const cookie = headers.get("set-cookie");
  return cookie ? [cookie] : [];
}


async function fetchPublishedAndroidReleaseTags() {
  const response = await fetch(GITHUB_RELEASES_FEED, {
    method: "GET",
    headers: {
      "accept": "application/atom+xml, application/xml;q=0.9, */*;q=0.1",
      "user-agent": "AI-Council-Android-Update-Relay"
    }
  });
  if (!response.ok) {
    return {
      ok: false,
      status: response.status,
      contentType: response.headers.get("content-type") || "unknown",
      rateLimitRemaining: response.headers.get("x-ratelimit-remaining") || "unknown"
    };
  }
  const contentType = response.headers.get("content-type") || "";
  if (!/atom|xml/i.test(contentType) || /html/i.test(contentType)) {
    return { ok: false, status: 502, contentType, reason: "unexpected_feed_content_type" };
  }
  const xml = await response.text();
  const tags = new Set();
  const linkPattern = /<link\b[^>]*\bhref=["']https:\/\/github\.com\/Mamoussa1966\/free-chat-app\/releases\/tag\/(android-v1\.0\.\d+)["'][^>]*>/gi;
  const idPattern = /<id>tag:github\.com,2008:Repository\/\d+\/(android-v1\.0\.\d+)<\/id>/gi;
  for (const match of xml.matchAll(linkPattern)) {
    if (ANDROID_RELEASE_TAG.test(match[1])) tags.add(match[1]);
  }
  for (const match of xml.matchAll(idPattern)) {
    if (ANDROID_RELEASE_TAG.test(match[1])) tags.add(match[1]);
  }
  const orderedTags = [...tags].sort((left, right) => {
    const leftVersion = Number(left.slice("android-v1.0.".length));
    const rightVersion = Number(right.slice("android-v1.0.".length));
    return rightVersion - leftVersion;
  });
  return { ok: true, tags: orderedTags };
}

function safeReleaseAssetRedirect(location) {
  try {
    const target = new URL(location);
    return target.protocol === "https:"
      && target.hostname === "release-assets.githubusercontent.com"
      && target.port === ""
      && target.username === ""
      && target.password === ""
      && target.pathname.startsWith("/github-production-release-asset/");
  } catch {
    return false;
  }
}

async function fetchPublicReleaseAsset(tag, assetName) {
  const sourceUrl = "https://github.com/Mamoussa1966/free-chat-app/releases/download/"
    + tag + "/" + assetName;
  const headers = {
    "accept": "application/octet-stream",
    "user-agent": "AI-Council-Android-Update-Relay"
  };
  let upstream = await fetch(sourceUrl, {
    method: "GET",
    redirect: "manual",
    headers
  });

  if (upstream.status >= 300 && upstream.status < 400) {
    const location = upstream.headers.get("location");
    if (!location || !safeReleaseAssetRedirect(location)) {
      return {
        ok: false,
        status: upstream.status,
        stage: "asset_redirect_rejected",
        redirectHost: location ? (() => { try { return new URL(location).host; } catch { return "invalid"; } })() : "missing"
      };
    }
    upstream = await fetch(location, {
      method: "GET",
      redirect: "manual",
      headers
    });
  }

  const contentType = upstream.headers.get("content-type") || "unknown";
  if (!upstream.ok || /application\/json|text\/html/i.test(contentType)
      || (upstream.status >= 300 && upstream.status < 400)) {
    return {
      ok: false,
      status: upstream.status,
      stage: "asset_fetch",
      contentType
    };
  }
  return { ok: true, response: upstream };
}

async function handleAndroidUpdateRequest(request, incoming, path) {
  if (path === "/__updates/releases") {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", {
        status: 405, headers: { allow: "GET, HEAD", "cache-control": "no-store" }
      });
    }
    try {
      const feedResult = await fetchPublishedAndroidReleaseTags();
      if (!feedResult.ok) {
        return json({
          ok: false,
          service: SERVICE,
          error: "release_metadata_unavailable",
          stage: "release_feed",
          upstream_status: feedResult.status,
          upstream_content_type: feedResult.contentType || "unknown",
          upstream_rate_limit_remaining: feedResult.rateLimitRemaining || "unknown",
          reason: feedResult.reason || "upstream_feed_error"
        }, 502);
      }
      const safeReleases = feedResult.tags.map(tag => ({
        draft: false,
        prerelease: false,
        tag_name: tag,
        assets: [...ANDROID_RELEASE_ASSETS].map(name => ({
          name,
          browser_download_url: incoming.origin + "/__updates/assets/" + tag + "/" + name
        }))
      }));
      const headers = {
        "cache-control": "public, max-age=120",
        "x-content-type-options": "nosniff",
        "content-type": "application/json; charset=utf-8"
      };
      return new Response(
        request.method === "HEAD" ? null : JSON.stringify(safeReleases),
        { status: 200, headers }
      );
    } catch (error) {
      return json({
        ok: false,
        service: SERVICE,
        error: "release_metadata_unavailable",
        stage: "feed_exception",
        error_name: error && error.name ? error.name : "Error"
      }, 502);
    }
  }

  const assetMatch = path.match(
    /^\/__updates\/assets\/(android-v1\.0\.\d+)\/(app-debug\.apk(?:\.sha256)?)$/
  );
  if (assetMatch) {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", {
        status: 405, headers: { allow: "GET, HEAD", "cache-control": "no-store" }
      });
    }
    const tag = assetMatch[1];
    const assetName = assetMatch[2];
    if (!ANDROID_RELEASE_TAG.test(tag) || !ANDROID_RELEASE_ASSETS.has(assetName)) {
      return new Response("Not Found", { status: 404, headers: { "cache-control": "no-store" } });
    }
    try {
      const result = await fetchPublicReleaseAsset(tag, assetName);
      if (!result.ok) {
        return json({
          ok: false,
          service: SERVICE,
          error: "release_asset_unavailable",
          stage: result.stage,
          upstream_status: result.status,
          upstream_content_type: result.contentType || "unknown",
          redirect_host: result.redirectHost || "not_applicable"
        }, 502);
      }
      const upstream = result.response;
      const headers = new Headers({
        "cache-control": "public, max-age=31536000, immutable",
        "x-content-type-options": "nosniff",
        "content-type": assetName.endsWith(".sha256")
          ? "text/plain; charset=utf-8"
          : "application/vnd.android.package-archive"
      });
      const length = upstream.headers.get("content-length");
      if (length && /^\d+$/.test(length)) headers.set("content-length", length);
      return new Response(
        request.method === "HEAD" ? null : upstream.body,
        { status: 200, headers }
      );
    } catch (error) {
      return json({
        ok: false,
        service: SERVICE,
        error: "release_asset_unavailable",
        stage: "asset_exception",
        error_name: error && error.name ? error.name : "Error"
      }, 502);
    }
  }

  if (path === "/__updates" || path.startsWith("/__updates/")) {
    return new Response("Not Found", { status: 404, headers: { "cache-control": "no-store" } });
  }
  return null;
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
    const updateResponse = await handleAndroidUpdateRequest(request, incoming, path);
    if (updateResponse) return updateResponse;
    if (path === "/__compat_health") {
      if (request.method !== "GET" && request.method !== "HEAD") {
        return new Response("Method Not Allowed", { status: 405, headers: { allow: "GET, HEAD", "cache-control": "no-store" } });
      }
      return request.method === "HEAD"
        ? new Response(null, { status: 200, headers: { "cache-control": "no-store" } })
        : json({ ok: true, service: SERVICE, release: RELEASE, mode: "isolated-upstream-proxy" });
    }

    try {
      const { target, isShareAuth } = resolveUpstreamTarget(incoming);
      const isAppAuthCallback = !isShareAuth
        && target.origin === UPSTREAM_ORIGIN
        && target.pathname === "/-/login";
      const websocket = request.headers.get("upgrade")?.toLowerCase() === "websocket";
      const headers = new Headers(request.headers);
      for (const name of HOP) headers.delete(name);
      // Preserve browser navigation semantics: ordinary document GETs have no Origin.
      // The fixed upstream host is used for forwarded routing, not the public proxy host.
      if (request.headers.has("origin")) headers.set("origin", target.origin);
      else headers.delete("origin");
      headers.set("x-forwarded-host", target.host);
      headers.set("x-forwarded-proto", target.protocol.slice(0, -1));
      headers.delete("forwarded");
      const filteredCookies = rewriteRequestCookies(
        headers.get("cookie"),
        isShareAuth,
        isAppAuthCallback
      );
      if (filteredCookies) headers.set("cookie", filteredCookies);
      else headers.delete("cookie");
      const referer = headers.get("referer");
      if (referer) {
        try {
          const ref = new URL(referer);
          if (ref.origin === incoming.origin) {
            headers.set("referer", mapPublicUrlToTarget(ref.toString(), incoming.origin));
          }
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
      if (location) responseHeaders.set("location", rewriteLocation(location, incoming.origin, target.origin));
      const cookies = getCookies(responseHeaders);
      if (cookies.length) {
        responseHeaders.delete("set-cookie");
        for (const cookie of cookies) {
          responseHeaders.append(
            "set-cookie",
            isShareAuth
              ? namespaceShareCookie(cookie)
              : cookie.replace(/;\s*domain=(?:"[^"]+"|[^;]*)/gi, "")
          );
        }
      }
      return new Response(upstream.body, { status: upstream.status, statusText: upstream.statusText, headers: responseHeaders });
    } catch {
      return json({ ok: false, service: SERVICE, error: "upstream_unavailable" }, 502);
    }
  }
};
