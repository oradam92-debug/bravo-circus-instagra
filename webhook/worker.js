// Cloudflare Worker – instant replies (Israel 7.12).
// Meta (Instagram + Facebook Page) calls this URL the moment someone comments or messages.
// The worker checks Meta's signature and wakes the GitHub replies workflow, which answers in ~1 minute
// (public reply + private message with the ticket link). No customer data is stored here.
//
// Secrets (wrangler secret put …): META_APP_SECRET, META_VERIFY_TOKEN, GITHUB_TOKEN
// Var: GITHUB_REPO = "oradam92-debug/bravo-circus-instagra"

async function validSignature(request, body, secret) {
  const header = request.headers.get("x-hub-signature-256") || "";
  if (!header.startsWith("sha256=")) return false;
  const key = await crypto.subtle.importKey(
    "raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const mac = await crypto.subtle.sign("HMAC", key, body);
  const hex = [...new Uint8Array(mac)].map(b => b.toString(16).padStart(2, "0")).join("");
  const given = header.slice(7);
  if (given.length !== hex.length) return false;
  let diff = 0;
  for (let i = 0; i < hex.length; i++) diff |= hex.charCodeAt(i) ^ given.charCodeAt(i);
  return diff === 0;
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    // 1) One-time verification when the URL is saved in the Meta App Dashboard
    if (request.method === "GET") {
      if (url.searchParams.get("hub.mode") === "subscribe" &&
          url.searchParams.get("hub.verify_token") === env.META_VERIFY_TOKEN) {
        return new Response(url.searchParams.get("hub.challenge") || "", { status: 200 });
      }
      return new Response("forbidden", { status: 403 });
    }
    if (request.method !== "POST") return new Response("method not allowed", { status: 405 });

    // 2) Event from Meta – verify it really came from Meta
    const body = await request.arrayBuffer();
    if (!(await validSignature(request, body, env.META_APP_SECRET))) {
      return new Response("bad signature", { status: 401 });
    }
    let payload = {};
    try { payload = JSON.parse(new TextDecoder().decode(body)); } catch (_) {}
    const fields = new Set();
    for (const e of payload.entry || []) {
      for (const c of e.changes || []) fields.add(c.field);
      if ((e.messaging || []).length) fields.add("messages");
    }
    // Only comments / messages / mentions wake the agent
    const relevant = [...fields].some(f => ["comments", "feed", "messages", "mentions"].includes(f));
    if (relevant) {
      // Meta expects a fast 200 – dispatch in the background.
      // GitHub keeps at most one pending run per concurrency group, so bursts collapse into one run.
      const dispatch = fetch(`https://api.github.com/repos/${env.GITHUB_REPO}/dispatches`, {
        method: "POST",
        headers: {
          "Authorization": `Bearer ${env.GITHUB_TOKEN}`,
          "Accept": "application/vnd.github+json",
          "User-Agent": "bravo-meta-webhook",
        },
        body: JSON.stringify({ event_type: "meta_event", client_payload: { fields: [...fields] } }),
      });
      ctx.waitUntil(dispatch);
    }
    return new Response("ok", { status: 200 });
  },
};
