import test from "node:test";
import assert from "node:assert/strict";
import worker from "../src/index.js";

const UPSTREAM = "https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app";
const WORKER = "https://ai-council-streamlit-compat.example.workers.dev";

function withFetch(mock, run) {
  const original = globalThis.fetch;
  globalThis.fetch = mock;
  return Promise.resolve()
    .then(run)
    .finally(() => { globalThis.fetch = original; });
}

test("health endpoint is local and does not call the upstream", async () => {
  await withFetch(async () => { throw new Error("unexpected upstream fetch"); }, async () => {
    const response = await worker.fetch(new Request(`${WORKER}/__compat_health`));
    assert.equal(response.status, 200);
    const body = await response.json();
    assert.equal(body.ok, true);
    assert.equal(body.service, "ai-council-streamlit-compat");
    assert.equal(body.mode, "isolated-upstream-proxy");
  });
});

test("proxy target remains fixed even when a client supplies an external URL parameter", async () => {
  await withFetch(async (request) => {
    assert.equal(new URL(request.url).origin, UPSTREAM);
    assert.equal(new URL(request.url).pathname, "/_stcore/stream");
    assert.equal(new URL(request.url).searchParams.get("url"), "https://attacker.example/");
    return new Response("proxied", { status: 200 });
  }, async () => {
    const response = await worker.fetch(new Request(`${WORKER}/_stcore/stream?url=https%3A%2F%2Fattacker.example%2F`));
    assert.equal(response.status, 200);
    assert.equal(await response.text(), "proxied");
  });
});

test("same-origin and referer headers are mapped to the fixed upstream while public host is retained", async () => {
  await withFetch(async (request) => {
    assert.equal(request.headers.get("origin"), UPSTREAM);
    assert.equal(request.headers.get("x-forwarded-host"), new URL(WORKER).host);
    assert.equal(request.headers.get("referer"), `${UPSTREAM}/chat/123`);
    assert.equal(request.headers.get("cookie"), "session=abc");
    return new Response("ok");
  }, async () => {
    const request = new Request(`${WORKER}/api/v1/message`, {
      headers: {
        origin: WORKER,
        referer: `${WORKER}/chat/123`,
        cookie: "session=abc",
      },
    });
    const response = await worker.fetch(request);
    assert.equal(response.status, 200);
  });
});

test("upstream redirects and cookie domains are rewritten for the workers.dev host", async () => {
  await withFetch(async () => {
    const headers = new Headers({ location: `${UPSTREAM}/login?next=%2F` });
    headers.append("set-cookie", "session=abc; Domain=streamlit.app; Path=/; Secure; HttpOnly; SameSite=Lax");
    return new Response(null, { status: 302, headers });
  }, async () => {
    const response = await worker.fetch(new Request(`${WORKER}/`));
    assert.equal(response.status, 302);
    assert.equal(response.headers.get("location"), `${WORKER}/login?next=%2F`);
    assert.doesNotMatch(response.headers.get("set-cookie") || "", /Domain=streamlit\.app/i);
    assert.match(response.headers.get("set-cookie") || "", /session=abc/);
  });
});

test("custom domains and non-HTTPS requests fail closed", async () => {
  await withFetch(async () => { throw new Error("unexpected upstream fetch"); }, async () => {
    const custom = await worker.fetch(new Request("https://example.com/"));
    const insecure = await worker.fetch(new Request("http://ai-council-streamlit-compat.example.workers.dev/"));
    assert.equal(custom.status, 421);
    assert.equal(insecure.status, 421);
  });
});

test("WebSocket upgrade is forwarded for Streamlit transport without a hop-by-hop Connection header", async () => {
  await withFetch(async (request) => {
    assert.equal(request.method, "GET");
    assert.equal(request.headers.get("upgrade"), "websocket");
    assert.equal(request.headers.get("connection"), null);
    assert.equal(request.headers.get("origin"), UPSTREAM);
    return new Response("upgrade forwarded", { status: 200 });
  }, async () => {
    const request = new Request(`${WORKER}/_stcore/stream`, {
      headers: { upgrade: "websocket", connection: "Upgrade" },
    });
    const response = await worker.fetch(request);
    assert.equal(response.status, 200);
  });
});

test("unsupported methods are rejected before upstream access", async () => {
  await withFetch(async () => { throw new Error("unexpected upstream fetch"); }, async () => {
    const response = await worker.fetch({ url: `${WORKER}/`, method: "TRACE", headers: new Headers() });
    assert.equal(response.status, 405);
  });
});

test("upstream failures return a sanitized 502", async () => {
  await withFetch(async () => { throw new Error("sensitive upstream details"); }, async () => {
    const response = await worker.fetch(new Request(`${WORKER}/`));
    assert.equal(response.status, 502);
    assert.deepEqual(await response.json(), {
      ok: false,
      service: "ai-council-streamlit-compat",
      error: "upstream_unavailable",
    });
  });
});
