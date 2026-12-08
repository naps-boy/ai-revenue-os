// Cloudflare Worker (free plan): the always-on part of the system.
//   GET  /go/:slug?src=tt      tracked redirect to Whop (counts clicks per platform)
//   POST /lead                 "we call you" / contact form (consent stored with exact wording)
//   POST /webhooks/whop        Whop sale events (signature checked)
//   POST /telegram/webhook     Telegram message -> GitHub Actions ops agent (instant, no polling)
//   GET  /stats?key=...        simple daily numbers for the owner (key = STATS_KEY secret)
// Secrets: WHOP_WEBHOOK_SECRET, STATS_KEY, TELEGRAM_WEBHOOK_SECRET, GH_DISPATCH_TOKEN.
// Binding: DB (D1).

const LINKS = {
  // slug -> destination. Fill in the real Whop URLs once the products are live.
  "free-pack": "https://whop.com/hollyhop-village/free-christmas-mini-pack-10-printable-pages/",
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
      if (req.method === "POST" && p === "/telegram/webhook") return telegram(req, env);
      if (req.method === "GET" && p === "/stats") return stats(url, env);
      if (req.method === "OPTIONS") return cors(new Response(null, { status: 204 }));
      if (req.method === "GET" && p === "/") return html(HOME);
      if (req.method === "GET" && p === "/privacy") return html(PRIVACY);
      if (req.method === "GET" && p === "/t/29J08o6DuTrY") return tiktokPage();
      if (req.method === "GET" && p === "/health") return new Response("ok", { status: 200 });
      return new Response("not found", { status: 404 });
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

// Telegram -> GitHub Actions ops agent. Telegram sets its webhook with a
// `secret_token`, which it echoes back on every request as the
// X-Telegram-Bot-Api-Secret-Token header -- that's how we know a request is
// really from Telegram rather than someone hitting this URL directly.
const OWNER_CHAT_ID = "6056952793";

async function telegram(req, env) {
  if (!env.TELEGRAM_WEBHOOK_SECRET ||
      req.headers.get("x-telegram-bot-api-secret-token") !== env.TELEGRAM_WEBHOOK_SECRET) {
    return new Response("unauthorized", { status: 401 });
  }
  let update;
  try { update = await req.json(); } catch (e) { return new Response("ok"); } // ignore garbage, still 200
  const msg = update.message || update.edited_message;
  const chatId = msg?.chat?.id;
  const text = (msg?.text || "").trim();
  // Nothing to act on (a photo, a sticker, a non-text update, etc.) -- just acknowledge.
  if (!chatId || !text) return new Response("ok");
  // Private bot: only the owner's chat can command it. Everyone else is ignored (no reply, no dispatch).
  if (String(chatId) !== String(env.OWNER_CHAT_ID || OWNER_CHAT_ID)) return new Response("ok");

  // Store the full message here (private). GitHub only gets the row id: its run logs are public.
  const ins = await env.DB.prepare(
    "INSERT INTO telegram_messages (chat_id, from_user, text, dispatched) VALUES (?, ?, ?, ?)")
    .bind(String(chatId), msg.from?.username || msg.from?.first_name || null, text.slice(0, 8000), 0)
    .run().catch(() => null);
  const rowId = ins?.meta?.last_row_id || null;

  if (env.GH_DISPATCH_TOKEN) {
    try {
      await fetch("https://api.github.com/repos/naps-boy/ai-revenue-os/dispatches", {
        method: "POST",
        headers: {
          "authorization": `Bearer ${env.GH_DISPATCH_TOKEN}`,
          "accept": "application/vnd.github+json",
          "user-agent": "hollyhop-worker",
          "content-type": "application/json",
        },
        body: JSON.stringify({
          event_type: "telegram-message",
          // text only travels if the D1 insert failed (fallback), so the bot still answers
          client_payload: rowId ? { chat_id: String(chatId), msg_id: rowId }
                                : { chat_id: String(chatId), text },
        }),
      });
    } catch (e) { /* GitHub hiccup -- the owner will notice no reply and can ask again */ }
  }
  // Always 200 fast so Telegram doesn't retry-storm us; the real reply comes later via sendMessage.
  return new Response("ok");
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

// ---- Owner's posting page: today's videos + captions, for posting TikTok by hand from any device ----
const VIDEO_REPO = "naps-boy/hollyhop-videos";
const SLOT_TIME = { 1: "9:00 AM", 2: "2:00 PM", 3: "6:00 PM", 4: "9:00 PM", 5: "3:00 AM (next day)", 6: "12:00 midnight" };
async function tiktokPage() {
  const r = await fetch(`https://api.github.com/repos/${VIDEO_REPO}/releases?per_page=5`, {
    headers: { "user-agent": "hollyhop-worker", accept: "application/vnd.github+json" }, cf: { cacheTtl: 300, cacheEverything: true } });
  const rels = r.ok ? await r.json() : [];
  const esc = (t) => String(t || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  let out = `<h1>Hollyhop · videos to post</h1><p>Times are Cameroon time. Tap <b>Download</b>, then <b>Copy caption</b>, then post on TikTok with
  "AI-generated content" switched on.</p>`;
  if (!rels.length) out += "<p>No videos yet.</p>";
  for (const rel of rels) {
    let metas = [];
    try { metas = JSON.parse((rel.body || "[]").replace(/^\uFEFF/, "")); } catch (e) {}
    const assets = Object.fromEntries((rel.assets || []).map((a) => [a.name, a.browser_download_url]));
    out += `<h2>${esc(rel.name || rel.tag_name)}</h2>`;
    for (const m of metas.sort((a, b) => (a.slot || 0) - (b.slot || 0))) {
      const cap = `${m.caption || ""}\n\n${(m.hashtags || []).join(" ")} #fyp`;
      const vid = assets[`${m.id}.mp4`];
      out += `<div class="card"><div class="t">${esc(m.time || SLOT_TIME[m.slot] || "")} · ${esc(m.title)}</div>
        ${vid ? `<video src="${vid}" controls playsinline preload="none"></video>
        <a class="btn" href="${vid}" download>Download video</a>` : "<p>(video missing)</p>"}
        <textarea readonly>${esc(cap)}</textarea>
        <button class="btn" onclick="navigator.clipboard.writeText(this.previousElementSibling.value);this.textContent='Copied!'">Copy caption</button></div>`;
    }
  }
  out += `<style>.card{background:#fff;border-radius:14px;padding:14px;margin:14px 0;box-shadow:0 1px 4px #0002}.t{font-weight:bold;margin-bottom:8px}
  video{width:100%;max-height:60vh;border-radius:10px;background:#000}textarea{width:100%;height:110px;margin-top:8px;font:14px sans-serif}
  .btn{display:inline-block;margin:8px 8px 0 0;padding:10px 16px;background:#c8102e;color:#fff;border:0;border-radius:10px;text-decoration:none;font:bold 15px sans-serif}</style>`;
  return new Response(html(out).body, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store", "x-robots-tag": "noindex" } });
}

function html(body) {
  return new Response(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hollyhop Village</title><style>body{font-family:Georgia,serif;max-width:720px;margin:40px auto;padding:0 20px;color:#1d2b4f;background:#fff8ee;line-height:1.6}h1{color:#c8102e}a{color:#1f6f50}</style></head><body>${body}</body></html>`,
    { headers: { "content-type": "text/html; charset=utf-8" } });
}

const HOME = `<h1>Hollyhop Village</h1>
<p>Cozy Christmas stories from a tiny snowy village, with Mira, Bramble the fox and Grandpa Otto. New short episodes every day on
<a href="https://www.youtube.com/@HollyhopVillage">YouTube</a>, <a href="https://www.instagram.com/hollyhopvillage/">Instagram</a>,
<a href="https://www.tiktok.com/@hollyhopvillage">TikTok</a> and Facebook, plus printable family Christmas activities.</p>
<p>Videos are made with the help of AI and labelled as such.</p>
<p>Contact: <a href="mailto:hollyhopvillage@gmail.com">hollyhopvillage@gmail.com</a> · <a href="/privacy">Privacy policy</a></p>`;

const PRIVACY = `<h1>Privacy policy</h1><p>Last updated: 5 December 2026</p>
<p><b>Who we are.</b> Hollyhop Village publishes short animated videos and printable activities. Contact: hollyhopvillage@gmail.com.</p>
<p><b>Our publishing tool.</b> "Hollyhop Publisher" is our own internal tool. It uses Google's YouTube Data API only to upload videos to our own
YouTube channel and to read that channel's basic details. It does not access, collect or store data about any other person.
Use of information received from Google APIs adheres to the Google API Services User Data Policy, including the Limited Use requirements.</p>
<p><b>Information you give us.</b> If you contact us, sign up for a free download, or submit a form, we keep your name, email or phone number
only to reply, deliver what you asked for, or (where you ticked the consent box) make the one call you requested. We never sell personal data.</p>
<p><b>Purchases</b> are handled by Whop; we receive order details needed to deliver the product.</p>
<p><b>Your choices.</b> Email us to see, correct or delete your data, or to withdraw consent. We delete lead data after 24 months.</p>`;
