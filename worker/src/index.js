// Cloudflare Worker (free plan): the always-on part of the system.
//   GET  /go/:slug?src=tt      tracked redirect to Whop (counts clicks per platform)
//   POST /lead                 "we call you" / contact form (consent stored with exact wording)
//   POST /webhooks/whop        Whop sale events (signature checked)
//   GET  /stats?key=...        simple daily numbers for the owner (key = STATS_KEY secret)
// Secrets: WHOP_WEBHOOK_SECRET, STATS_KEY.  Binding: DB (D1).

const LINKS = {
  // slug -> destination. Fill in the real Whop URLs once the products are live.
  "free-pack": "https://whop.com/",
  "family-pack": "https://whop.com/",
};

const CONSENT_TEXT =
  "I agree to receive one demo phone call from an AI assistant about AI receptionist services at the number above. I can opt out at any time.";

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const p = url.pathname;
    try {
      if (req.method === "GET" && p.startsWith("/go/")) return goLink(url, req, env);
      if (req.method === "POST" && p === "/lead") return lead(req, env);
      if (req.method === "POST" && p === "/webhooks/whop") return whop(req, env);
      if (req.method === "GET" && p === "/stats") return stats(url, env);
      if (req.method === "OPTIONS") return cors(new Response(null, { status: 204 }));
      return new Response("ok", { status: 200 });
    } catch (e) {
      return new Response("error", { status: 500 });
    }
  },
};

function cors(res) {
  res.headers.set("Access-Control-Allow-Origin", "*");
  res.headers.set("Access-Control-Allow-Methods", "GET,POST,OPTIONS");
  res.headers.set("Access-Control-Allow-Headers", "Content-Type");
  return res;
}

async function goLink(url, req, env) {
  const slug = url.pathname.split("/")[2] || "";
  const dest = LINKS[slug];
  if (!dest) return new Response("not found", { status: 404 });
  const src = (url.searchParams.get("src") || "direct").slice(0, 20);
  await env.DB.prepare("INSERT INTO clicks (slug, source, country) VALUES (?, ?, ?)")
    .bind(slug, src, req.cf?.country || null).run();
  const d = new URL(dest);
  d.searchParams.set("ref", src);
  return Response.redirect(d.toString(), 302);
}

async function lead(req, env) {
  const ct = req.headers.get("content-type") || "";
  const b = ct.includes("json") ? await req.json() : Object.fromEntries(await req.formData());
  const phone = String(b.phone || "").replace(/[^\d+]/g, "").slice(0, 20);
  const email = String(b.email || "").slice(0, 200);
  if (!phone && !email) return cors(Response.json({ ok: false, error: "phone or email required" }, { status: 400 }));
  const consent = b.consent_call === true || b.consent_call === "on" || b.consent_call === "true";
  await env.DB.prepare(
    `INSERT INTO leads (brand, name, email, phone, country, business, source, consent_call, consent_text, ip, user_agent)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`)
    .bind(String(b.brand || "B").slice(0, 2), String(b.name || "").slice(0, 120), email, phone,
          req.cf?.country || String(b.country || "").slice(0, 2), String(b.business || "").slice(0, 200),
          String(b.source || "").slice(0, 20), consent ? 1 : 0, consent ? CONSENT_TEXT : null,
          req.headers.get("cf-connecting-ip"), (req.headers.get("user-agent") || "").slice(0, 300))
    .run();
  return cors(Response.json({ ok: true }));
}

async function whop(req, env) {
  const body = await req.text();
  // Whop signs webhooks (Standard Webhooks format): verify before trusting anything.
  if (!(await verifyStandardWebhook(req.headers, body, env.WHOP_WEBHOOK_SECRET)))
    return new Response("bad signature", { status: 401 });
  const ev = JSON.parse(body);
  const d = ev.data || {};
  await env.DB.prepare("INSERT INTO sales (event, product, amount_cents, currency, ref, raw) VALUES (?, ?, ?, ?, ?, ?)")
    .bind(ev.type || ev.action || null, d.product?.title || d.product_id || null,
          Math.round(Number(d.final_amount ?? d.total ?? 0) * 100) || null, d.currency || null,
          d.metadata?.ref || null, body.slice(0, 5000))
    .run();
  return new Response("ok");
}

async function verifyStandardWebhook(h, body, secret) {
  if (!secret) return false;
  const id = h.get("webhook-id"), ts = h.get("webhook-timestamp"), sigs = h.get("webhook-signature") || "";
  if (!id || !ts) return false;
  if (Math.abs(Date.now() / 1000 - Number(ts)) > 600) return false;
  const keyBytes = secret.startsWith("whsec_")
    ? Uint8Array.from(atob(secret.slice(6)), (c) => c.charCodeAt(0))
    : new TextEncoder().encode(secret);
  const key = await crypto.subtle.importKey("raw", keyBytes, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const mac = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(`${id}.${ts}.${body}`));
  const expected = btoa(String.fromCharCode(...new Uint8Array(mac)));
  return sigs.split(" ").some((s) => s.split(",")[1] === expected);
}

async function stats(url, env) {
  if (!env.STATS_KEY || url.searchParams.get("key") !== env.STATS_KEY) return new Response("no", { status: 403 });
  const q = (sql) => env.DB.prepare(sql).all().then((r) => r.results);
  return Response.json({
    clicks_by_source_7d: await q("SELECT source, COUNT(*) n FROM clicks WHERE created_at > datetime('now','-7 day') GROUP BY source"),
    sales_7d: await q("SELECT COUNT(*) n, SUM(amount_cents)/100.0 usd FROM sales WHERE created_at > datetime('now','-7 day')"),
    leads_7d: await q("SELECT brand, COUNT(*) n, SUM(consent_call) consented FROM leads WHERE created_at > datetime('now','-7 day') GROUP BY brand"),
  });
}
