#!/usr/bin/env python3
"""
Hollyhop ops agent v2 -- the owner runs the business by chatting with this Telegram bot.

Flow for every Telegram message (fired by the Cloudflare Worker -> repository_dispatch):
  1. Owner-only: messages from any other chat are ignored.
  2. The message text is read from Cloudflare D1 by row id (never passed through GitHub,
     whose run logs are public on this repo). Recent conversation is read from D1 too.
  3. Fresh FACTS are computed in code (time, today's/tomorrow's schedule with built/posted
     status, recent workflow runs, daily build on/off) -- the model is told to trust these.
  4. Tool loop (max ROUNDS): the model asks for tools (read or act), we run them with strict
     validation, feed back the real results, and only then does it write the reply.
  5. The reply always ends with a "Done in this message" list generated from the actual tool
     results (not by the model), so the bot cannot claim things it did not do.
  6. File changes are committed and pushed; the reply is stored back in D1.

Safety: tools are a fixed list with validated arguments. No shell, no workflow/secret edits,
no money, no deletions. Video content goes through the same video() builder as Claude's
content (content/build_dec.py), into content/bot_videos.json.
"""
import json, os, re, subprocess, sys, time, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone

ROOT = os.environ.get("GITHUB_WORKSPACE") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPO = os.environ.get("GITHUB_REPOSITORY", "naps-boy/ai-revenue-os")
DRY = os.environ.get("DRY_RUN") == "1"          # local testing: no Telegram, no writes, no commits
ROUNDS = 4


def env(name, default=""):
    return (os.environ.get(name) or default).replace("﻿", "").strip()


OWNER = env("OWNER_CHAT_ID", "6056952793")
TG_TOKEN = env("TELEGRAM_BOT_TOKEN")
GROQ_KEY, GEMINI_KEY, NVIDIA_KEY = env("GROQ_API_KEY"), env("GEMINI_API_KEY"), env("NVIDIA_API_KEY")
CF_ACCOUNT, CF_TOKEN = env("CF_ACCOUNT_ID"), env("CF_API_TOKEN")
D1_ID = env("D1_DATABASE_ID", "75409c05-7952-4a20-8c39-60e41814a47d")
KAGGLE_TOKEN, KAGGLE_USER = env("KAGGLE_API_TOKEN"), env("KAGGLE_USERNAME", "mehnapoelionfuh")
UA = "Mozilla/5.0 (X11; Linux x86_64) hollyhop-ops-agent/2.0"   # Groq's Cloudflare 403s the default urllib UA
WAT = timezone(timedelta(hours=1))
SLOT_UTC = {1: "08:00", 2: "13:00", 3: "17:00", 4: "20:00", 5: "02:00 next day", 6: "23:00"}
SLOT_WAT = {1: "09:00", 2: "14:00", 3: "18:00", 4: "21:00", 5: "03:00 next day", 6: "00:00 next day"}


# ------------------------------------------------------------------ helpers
def sh(*cmd, timeout=90):
    try:
        p = subprocess.run(list(cmd), cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()
    except Exception as e:  # noqa: BLE001
        return 1, "", repr(e)


def http_json(url, body=None, headers=None, timeout=60, method=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Content-Type": "application/json", "User-Agent": UA}
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h, method=method or ("POST" if data else "GET"))
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def d1(sql, params=()):
    if not (CF_ACCOUNT and CF_TOKEN):
        raise RuntimeError("D1 not configured")
    r = http_json(f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/d1/database/{D1_ID}/query",
                  {"sql": sql, "params": list(params)}, {"Authorization": f"Bearer {CF_TOKEN}"}, timeout=30)
    if not r.get("success"):
        raise RuntimeError(f"D1 error: {r.get('errors')}")
    return r["result"][0]["results"]


def clip(t, n):
    t = str(t)
    return t if len(t) <= n else t[:n] + f"… [+{len(t) - n} chars]"


# ------------------------------------------------------------------ messages + memory (D1)
def ensure_tables():
    d1("CREATE TABLE IF NOT EXISTS ops_replies (id INTEGER PRIMARY KEY AUTOINCREMENT, "
       "created_at TEXT NOT NULL DEFAULT (datetime('now')), chat_id TEXT, msg_id INTEGER, text TEXT, actions TEXT)")


def load_message():
    """-> (chat_id, msg_row_id or None, text)"""
    row = env("TG_MSG_ID")
    if row.isdigit():
        r = d1("SELECT id, chat_id, text FROM telegram_messages WHERE id = ?", [int(row)])
        if r:
            return str(r[0]["chat_id"]), int(r[0]["id"]), r[0]["text"] or ""
    return env("TG_CHAT_ID"), None, os.environ.get("TG_TEXT", "").replace("﻿", "")


def history(chat_id, before_id, n=12):
    try:
        ins = d1("SELECT id, created_at, text FROM telegram_messages WHERE chat_id = ? AND id < ? ORDER BY id DESC LIMIT ?",
                 [chat_id, before_id or 10 ** 9, n])
        outs = d1("SELECT created_at, text, actions FROM ops_replies WHERE chat_id = ? ORDER BY id DESC LIMIT ?", [chat_id, n])
    except Exception as e:  # noqa: BLE001
        return f"(conversation history unavailable: {e})"
    items = [(r["created_at"], "OWNER", r["text"]) for r in ins] + [(r["created_at"], "BOT", r["text"]) for r in outs]
    items.sort()
    items = items[-n:]
    return "\n".join(f"[{t} UTC] {who}: {clip(txt, 900)}" for t, who, txt in items) or "(no earlier messages)"


def save_reply(chat_id, msg_id, text, done):
    if DRY:
        return
    try:
        d1("INSERT INTO ops_replies (chat_id, msg_id, text, actions) VALUES (?, ?, ?, ?)",
           [chat_id, msg_id, text[:8000], json.dumps(done)[:4000]])
        if msg_id:
            d1("UPDATE telegram_messages SET dispatched = 2 WHERE id = ?", [msg_id])
    except Exception as e:  # noqa: BLE001
        print("could not save reply to D1:", e, file=sys.stderr)


def send_telegram(chat_id, text):
    if DRY:
        print("\n===== TELEGRAM REPLY =====\n" + text); return
    for i in range(0, len(text), 3900):  # Telegram's limit is 4096 chars per message
        try:
            http_json(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage", {"chat_id": chat_id, "text": text[i:i + 3900]}, timeout=20)
        except Exception as e:  # noqa: BLE001
            print("telegram send failed:", e, file=sys.stderr)


# ------------------------------------------------------------------ content plan
def plan_videos():
    sys.path.insert(0, os.path.join(ROOT, "pipeline"))
    import make_jobs  # noqa: E402
    return make_jobs.all_videos()


def release_assets(date):
    rc, out, _ = sh("gh", "release", "view", f"videos-{date}", "-R", REPO, "--json", "assets", "--jq", ".assets[].name")
    return set(out.split()) if rc == 0 else None


def schedule(date):
    vids = sorted([v for v in plan_videos() if v["date"] == date], key=lambda v: v["slot"])
    if not vids:
        return f"{date}: nothing planned."
    assets = release_assets(date)
    lines = [f"{date} (release videos-{date}: {'exists' if assets is not None else 'NOT built yet'})"]
    for v in vids:
        built = assets is not None and f"{v['id']}.mp4" in assets
        posted = assets is not None and f"{v['id']}.posted" in assets
        lines.append(f"  slot {v['slot']} | {SLOT_WAT.get(v['slot'])} WAT ({SLOT_UTC.get(v['slot'])} UTC) | {v['id']} | "
                     f"{v.get('format', '')} | {v['title']} | built: {'yes' if built else 'no'} | posted: {'yes' if posted else 'no'}")
    return "\n".join(lines)


def runs(workflow="", limit=8):
    args = ["gh", "run", "list", "-R", REPO, "--limit", str(min(int(limit or 8), 20)),
            "--json", "databaseId,workflowName,status,conclusion,createdAt,event"]
    if workflow:
        args += ["--workflow", workflow]
    rc, out, err = sh(*args)
    if rc:
        return f"error: {err}"
    rows = json.loads(out or "[]")
    return "\n".join(f"  {r['createdAt']} | {r['workflowName']} | run {r['databaseId']} | {r['status']} {r.get('conclusion') or ''} | {r['event']}"
                     for r in rows) or "(no runs)"


def daily_build_state():
    rc, out, _ = sh("gh", "api", f"repos/{REPO}/actions/workflows/daily.yml", "--jq", ".state")
    return out if rc == 0 else "unknown"


SLOT_HOUR = {1: 8, 2: 13, 3: 17, 4: 20, 5: 26, 6: 23}  # UTC hour on the video's date (5 = 02:00 next day)


def next_posts(now, n=3):
    """The next n scheduled posts, worked out in code (so the model never guesses)."""
    out = []
    for v in plan_videos():
        d = datetime.fromisoformat(v["date"]).replace(tzinfo=timezone.utc)
        t = d + timedelta(hours=SLOT_HOUR.get(v["slot"], 0))
        if t > now:
            out.append((t, v))
    out.sort(key=lambda x: x[0])
    return "\n".join(f"  {t.astimezone(WAT):%a %d %b %H:%M} WAT | {v['id']} | slot {v['slot']} {v.get('format', '')} | {v['title']}"
                     for t, v in out[:n]) or "  (nothing scheduled)"


def facts():
    now = datetime.now(timezone.utc)
    today = now.date().isoformat()
    tomorrow = (now + timedelta(days=1)).date().isoformat()
    yesterday = (now - timedelta(days=1)).date().isoformat()
    parts = [f"NOW: {now:%Y-%m-%d %H:%M} UTC = {now.astimezone(WAT):%Y-%m-%d %H:%M} WAT (owner's time, Cameroon)",
             f"Daily video build (daily.yml, runs 15:00 UTC to make TOMORROW's videos): {daily_build_state()}",
             "NEXT SCHEDULED POSTS (computed):\n" + next_posts(now)]
    for d in (yesterday, today, tomorrow):
        try:
            parts.append(schedule(d))
        except Exception as e:  # noqa: BLE001
            parts.append(f"{d}: schedule error {e}")
    parts.append("Recent workflow runs (newest first):\n" + runs(limit=10))
    return "\n\n".join(parts)


def read_text(path, n):
    try:
        return open(os.path.join(ROOT, path), encoding="utf-8").read()[:n]
    except Exception:  # noqa: BLE001
        return f"({path} missing)"


# ------------------------------------------------------------------ tools
ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
DATE_RE = re.compile(r"^2026-1[12]-\d\d$|^2027-\d\d-\d\d$")
READABLE = re.compile(r"^(docs/.+|content/.+|CREATIVE_GUIDELINES\.md|pipeline/.+\.py|\.github/workflows/.+\.ya?ml|products/.+\.md|brand/.+)$")
WRITABLE = re.compile(r"^(CREATIVE_GUIDELINES\.md|docs/notes/.+\.md|products/.+\.(md|txt|json)|brand/.+\.(md|txt|json)|content/notes/.+\.md)$")
CHANGED = set()  # repo paths changed this run (committed at the end)


def safe_path(p):
    p = (p or "").replace("\\", "/").lstrip("/")
    return None if ".." in p.split("/") else p


def t_schedule(a):
    d = a.get("date", "")
    return schedule(d) if DATE_RE.match(d) else "❌ date must be YYYY-MM-DD"


def t_runs(a):
    wf = a.get("workflow", "")
    if wf and not re.match(r"^[a-z0-9_-]+\.ya?ml$", wf):
        return "❌ workflow must be a file name like post.yml"
    return runs(wf, a.get("limit", 8))


def t_run_log(a):
    rid = str(a.get("run_id", ""))
    if not rid.isdigit():
        return "❌ run_id must be a number"
    rc, out, err = sh("gh", "run", "view", rid, "-R", REPO, "--log-failed", timeout=120)
    if rc or not out:
        rc, out, err = sh("gh", "run", "view", rid, "-R", REPO, timeout=60)
    lines = [re.sub(r"^\S+\t\S+\t\S+Z ", "", l) for l in (out or err).splitlines()]
    return "\n".join(lines[-60:])


def t_read_file(a):
    p = safe_path(a.get("path"))
    if not p or not READABLE.match(p):
        return "❌ not a readable path (allowed: docs/, content/, CREATIVE_GUIDELINES.md, pipeline/*.py, .github/workflows/, products/, brand/)"
    try:
        s = open(os.path.join(ROOT, p), encoding="utf-8").read()
    except FileNotFoundError:
        return f"❌ {p} does not exist"
    start = int(a.get("start", 0) or 0)
    return f"{p} (chars {start}-{start + 6000} of {len(s)}):\n" + s[start:start + 6000]


def t_kaggle(a):
    if not KAGGLE_TOKEN:
        return "❌ no Kaggle token configured"
    try:
        r = http_json(f"https://www.kaggle.com/api/v1/kernels/status?userName={KAGGLE_USER}&kernelSlug=hollyhop-day",
                      headers={"Authorization": f"Bearer {KAGGLE_TOKEN}"}, timeout=30)
        return f"Kaggle art job hollyhop-day: {r.get('status')} {r.get('failureMessage') or ''}".strip()
    except Exception as e:  # noqa: BLE001
        return f"❌ Kaggle status check failed: {e}"


def t_post_video(a):
    vid = a.get("video_id", "")
    v = next((x for x in plan_videos() if x["id"] == vid), None)
    if not ID_RE.match(vid) or not v:
        return f"❌ {vid!r} is not a video in the plan"
    only = [p.strip() for p in (a.get("only") or "instagram,facebook").split(",") if p.strip()]
    if not only or any(p not in ("youtube", "instagram", "facebook") for p in only):
        return "❌ only must be a subset of youtube,instagram,facebook"
    assets = release_assets(v["date"]) or set()
    if f"{vid}.mp4" not in assets:
        return f"❌ {vid} is not built yet (no {vid}.mp4 in videos-{v['date']}). Build it first with build_videos."
    if f"{vid}.posted" in assets and not a.get("force"):
        return f"❌ {vid} was already posted. Not posting twice."
    if DRY:
        return f"✅ (dry run) would post {vid} to {','.join(only)}"
    rc, out, err = sh("gh", "workflow", "run", "post.yml", "-R", REPO, "-f", f"video_id={vid}", "-f", f"tag=videos-{v['date']}", "-f", f"only={','.join(only)}")
    return f"✅ posting {vid} to {','.join(only)} started (takes ~1-2 min)" if rc == 0 else f"❌ could not start posting: {err}"


def t_build_videos(a):
    d = a.get("date", "")
    if not DATE_RE.match(d):
        return "❌ date must be YYYY-MM-DD"
    slots = str(a.get("slots", "") or "").replace(" ", "")
    if slots and not re.match(r"^[1-6](,[1-6])*$", slots):
        return "❌ slots must look like 2 or 2,3,6"
    vids = [v for v in plan_videos() if v["date"] == d and (not slots or str(v["slot"]) in slots.split(","))]
    if not vids:
        return f"❌ nothing planned for {d}{' slots ' + slots if slots else ''}"
    if DRY:
        return f"✅ (dry run) would build {len(vids)} video(s) for {d}"
    args = ["gh", "workflow", "run", "daily.yml", "-R", REPO, "-f", f"date={d}"] + (["-f", f"slots={slots}"] if slots else [])
    rc, out, err = sh(*args)
    return (f"✅ build started for {d} ({len(vids)} videos: {', '.join(v['id'] for v in vids)}). Takes ~1-3 hours "
            "(Kaggle GPU art, then rendering). Builds queue one at a time.") if rc == 0 else f"❌ could not start build: {err}"


def t_cancel_run(a):
    rid = str(a.get("run_id", ""))
    if not rid.isdigit():
        return "❌ run_id must be a number"
    rc, out, err = sh("gh", "run", "view", rid, "-R", REPO, "--json", "workflowName,status")
    if rc:
        return f"❌ run {rid} not found"
    info = json.loads(out)
    if info["workflowName"] not in ("daily-content", "post-videos", "post-celebrate"):
        return f"❌ I can only cancel video build/post runs, not {info['workflowName']}"
    if info["status"] == "completed":
        return f"❌ run {rid} already finished"
    if DRY:
        return f"✅ (dry run) would cancel run {rid}"
    rc, out, err = sh("gh", "run", "cancel", rid, "-R", REPO)
    return f"✅ cancelled run {rid} ({info['workflowName']})" if rc == 0 else f"❌ cancel failed: {err}"


def t_set_daily_build(a):
    on = a.get("enabled")
    if not isinstance(on, bool):
        return "❌ enabled must be true or false"
    if DRY:
        return f"✅ (dry run) would turn the daily build {'on' if on else 'off'}"
    rc, out, err = sh("gh", "workflow", "enable" if on else "disable", "daily.yml", "-R", REPO)
    return f"✅ daily video build turned {'ON' if on else 'OFF'}" if rc == 0 else f"❌ failed: {err}"


def _load_bot_videos():
    p = os.path.join(ROOT, "content", "bot_videos.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []


CAT_ALIAS = {"biblical": "bible", "bible story": "bible", "emotion": "emotional", "what if": "whatif", "what-if": "whatif",
             "what_if": "whatif", "2027": "whatif", "flexible": "flex", "comedy": "flex", "romance": "flex", "quiz": "flex",
             "dilemma": "flex", "scary": "horror", "mystery": "horror", "santa wish": "wish", "santa": "wish", "wishes": "wish",
             "hollyhop village": "hollyhop", "hollyhop": "hollyhop", "mira": "hollyhop", "village": "hollyhop"}


def t_add_videos(a):
    """Create or replace videos. Each: date, category (bible|emotional|whatif|flex|horror|wish), title, hook,
    question, caption, shots [{prompt, narration, (sfx/light/tint/flash/shake/warm)}]."""
    sys.path.insert(0, os.path.join(ROOT, "content"))
    import build_dec  # noqa: E402  (same builder Claude uses -> same look/voice/music/hashtags)
    items, res = a.get("videos") or [], []
    if not isinstance(items, list) or not items:
        return "❌ videos must be a non-empty list"
    bot = _load_bot_videos()
    for it in items[:8]:
        try:
            cat, d = CAT_ALIAS.get(str(it.get("category", "")).strip().lower(), it.get("category")), it.get("date", "")
            if cat not in build_dec.CAT:
                raise ValueError(f"category must be one of {sorted(build_dec.CAT)}")
            if not DATE_RE.match(d):
                raise ValueError("date must be YYYY-MM-DD")
            hook = (it.get("hook") or "").strip()
            if not hook or len(hook) > 60:
                raise ValueError("hook must be 1-60 characters")
            shots = it.get("shots") or []
            lo = 3 if cat == "wish" else 5
            if not (lo <= len(shots) <= 10) or any(not s.get("prompt") or not s.get("narration") for s in shots):
                raise ValueError(f"need {lo}-10 shots, each with prompt and narration")
            slot = build_dec.SLOT[cat]
            vid = f"T-{d[5:7]}{d[8:]}-{slot}"
            fx = ("sfx", "light", "tint", "flash", "shake", "warm", "beat")
            S = [build_dec.S(s["prompt"], s["narration"], **{k: s[k] for k in fx if k in s}) for s in shots]
            if cat == "wish":
                v = build_dec.video(vid, d, cat, it["title"], hook, it.get("question") or "Send this to someone you love", S, it.get("caption") or it["title"])
                v["card_sub"] = it.get("card_sub") or "Send it now"
            else:
                v = build_dec.video(vid, d, cat, it["title"], hook, it.get("question") or "What would you do?", S, it.get("caption") or it["title"])
            bot = [x for x in bot if not (x["date"] == d and x["slot"] == slot)] + [v]
            res.append(f"✅ {vid} saved: {d} slot {slot} ({build_dec.CAT[cat][0]}) \"{v['title']}\" - replaces whatever was planned there")
        except Exception as e:  # noqa: BLE001
            res.append(f"❌ video \"{it.get('title', '?')}\" rejected: {e}")
    if any(r.startswith("✅") for r in res) and not DRY:
        bot.sort(key=lambda x: (x["date"], x["slot"]))
        json.dump(bot, open(os.path.join(ROOT, "content", "bot_videos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        CHANGED.add("content/bot_videos.json")
    res.append("(not built yet: use build_videos for that date if its daily build already ran)")
    return "\n".join(res)


def t_retire_videos(a):
    ids = [i for i in (a.get("ids") or []) if ID_RE.match(str(i))]
    known = {v["id"] for v in plan_videos()}
    bad = [i for i in ids if i not in known]
    ids = [i for i in ids if i in known]
    if not ids:
        return f"❌ no known video ids given {bad or ''}"
    if not DRY:
        p = os.path.join(ROOT, "content", "bot_retired.txt")
        old = open(p).read().split() if os.path.exists(p) else []
        open(p, "w").write("\n".join(sorted(set(old) | set(ids))) + "\n")
        CHANGED.add("content/bot_retired.txt")
    return f"✅ retired {', '.join(ids)} (they will not be built or posted)" + (f"; unknown ids ignored: {bad}" if bad else "")


def t_write_file(a):
    p = safe_path(a.get("path"))
    content = a.get("content")
    if not p or not WRITABLE.match(p):
        return "❌ not a writable path (allowed: CREATIVE_GUIDELINES.md, docs/notes/*.md, content/notes/*.md, products/*, brand/*)"
    if not isinstance(content, str) or not content.strip() or len(content) > 120000:
        return "❌ content must be the full new file text"
    full = os.path.join(ROOT, p)
    if p == "CREATIVE_GUIDELINES.md" and os.path.exists(full) and len(content) < 0.6 * len(open(full, encoding="utf-8").read()):
        return "❌ refused: that would delete more than 40% of the strategy guide. Use append_to_file to add rules."
    if not DRY:
        os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
        open(full, "w", encoding="utf-8").write(content)
        CHANGED.add(p)
    return f"✅ wrote {p} ({len(content)} chars)"


def t_append_to_file(a):
    p = safe_path(a.get("path"))
    text = a.get("text")
    if not p or not WRITABLE.match(p):
        return "❌ not a writable path"
    if not isinstance(text, str) or not text.strip():
        return "❌ text is empty"
    if not DRY:
        full = os.path.join(ROOT, p)
        os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
        with open(full, "a", encoding="utf-8") as f:
            f.write("\n" + text.strip() + "\n")
        CHANGED.add(p)
    return f"✅ added {len(text)} chars to {p}"


def t_log(a):
    text = (a.get("text") or "").strip().replace("\n", " ")
    if not text:
        return "❌ empty log line"
    if not DRY:
        with open(os.path.join(ROOT, "docs", "MASTER_PLAN.md"), "a", encoding="utf-8") as f:
            f.write(f"\n- {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC (ops bot, via Telegram): {text[:600]}")
        CHANGED.add("docs/MASTER_PLAN.md")
    return "✅ logged in MASTER_PLAN"


TOOLS = {  # name: (function, does it change something?, how to call it)
    "schedule": (t_schedule, False, '{"tool":"schedule","date":"YYYY-MM-DD"} - videos planned that day: slot, time, id, title, built?, posted?'),
    "runs": (t_runs, False, '{"tool":"runs","workflow":"post.yml|daily.yml|post-celebrate.yml|ops-agent.yml (optional)","limit":8} - recent runs'),
    "run_log": (t_run_log, False, '{"tool":"run_log","run_id":123} - the error log of a run (use when something failed)'),
    "read_file": (t_read_file, False, '{"tool":"read_file","path":"CREATIVE_GUIDELINES.md","start":0} - read a repo file 6000 chars at a time'),
    "kaggle_status": (t_kaggle, False, '{"tool":"kaggle_status"} - is the Kaggle GPU art job queued/running/complete/error'),
    "post_video": (t_post_video, True, '{"tool":"post_video","video_id":"B-W2-02","only":"instagram,facebook"} - post a BUILT video now'),
    "build_videos": (t_build_videos, True, '{"tool":"build_videos","date":"YYYY-MM-DD","slots":"2,6 (optional)"} - make the videos for a date'),
    "cancel_run": (t_cancel_run, True, '{"tool":"cancel_run","run_id":123} - stop a running video build or post'),
    "set_daily_build": (t_set_daily_build, True, '{"tool":"set_daily_build","enabled":false} - turn the automatic daily build off/on'),
    "add_videos": (t_add_videos, True, '{"tool":"add_videos","videos":[{"date":"YYYY-MM-DD","category":"bible|emotional|whatif|flex|horror|wish","title":"","hook":"<=60 chars","question":"end-card comment question","caption":"","shots":[{"prompt":"anime image description with 1boy/1girl/no humans tags","narration":"one or two short sentences","beat":0.6,"sfx":["heartbeat@0"]}]}]} - write NEW or REPLACEMENT videos (replaces that date+slot). 7-9 shots (wish: 3). beat/sfx optional (sfx: heartbeat, riser, drone, thump, sting, gasp, glow, bell, whoosh, sparkle). Max 8 per call'),
    "retire_videos": (t_retire_videos, True, '{"tool":"retire_videos","ids":["B-W2-07"]} - cancel planned videos'),
    "write_file": (t_write_file, True, '{"tool":"write_file","path":"CREATIVE_GUIDELINES.md","content":"FULL new text"} - replace a whole file'),
    "append_to_file": (t_append_to_file, True, '{"tool":"append_to_file","path":"CREATIVE_GUIDELINES.md","text":"new rule"} - add to the end of a file'),
    "log": (t_log, True, '{"tool":"log","text":"one line"} - add a line to the project log (MASTER_PLAN)'),
}


def run_tool(a):
    name = a.get("tool")
    if name not in TOOLS:
        return name, False, f"❌ unknown tool {name!r}"
    fn, writes, _ = TOOLS[name]
    try:
        return name, writes, fn(a)
    except Exception as e:  # noqa: BLE001
        return name, writes, f"❌ {name} crashed: {e}"


# ------------------------------------------------------------------ LLM
SYSTEM = """You are the Hollyhop Village operations bot. The owner (Cameroon, WAT = UTC+1) runs a Christmas \
anime short-video business entirely by chatting with you on Telegram. You can see the real state of the \
system and act on it through TOOLS. Claude (an AI engineer) built this and may not be available; you must \
get things done yourself whenever a tool allows it.

HOW YOU WORK
- Reply with ONE JSON object only: {"actions":[ ...tool calls... ], "reply":""}
- To look something up or do something, put tool calls in "actions" and leave "reply" empty. You will get the
  real results back and can call more tools. You have at most %(rounds)d rounds; use 1-2 when you can.
- When finished, return {"actions":[], "reply":"<your message to the owner>"}.

HONESTY RULES (most important)
- Only say something was done if a tool result in THIS conversation shows ✅. A ❌ means it was NOT done - say so plainly.
- Never invent numbers, views, sales, follower counts, post status or file contents. Use FACTS or a tool. If no tool
  gives it (e.g. views/followers - not connected yet), say you can't see that yet.
- If something needs a capability you don't have (secrets, workflow files, payments, new accounts, YouTube upload
  limits, Kaggle account issues), say exactly what is needed and that it needs a Claude session or the owner.
- Starting a build or a post is not the same as it being finished: say "started", and when it should be done.

DOING THE WORK WELL
- Posting is automatic: post.yml posts slot 1-5 at 08:00/13:00/17:00/20:00/02:00 UTC, post-celebrate.yml posts slot 6
  (Santa wish) at 23:00 UTC. daily.yml builds TOMORROW's videos at 15:00 UTC. A video must be built before it can post.
- "What posts next" = NEXT SCHEDULED POSTS in FACTS. Videos from earlier days that never posted are missed, not next.
- If a slot's time has passed and FACTS show it built but not posted, offer to (or, if asked, do) post_video.
- For "what went wrong" questions: check runs, then run_log on the failed run, then explain in plain words.
- FACTS below already contain yesterday's, today's and tomorrow's schedule (built/posted) and the recent runs:
  don't call schedule or runs for those again - answer from FACTS. Use tools only for what FACTS lack.
- New or changed videos must follow CREATIVE_GUIDELINES.md (summary below): standalone story; the FIRST line is the
  most captivating hook, straight into the story (never say "this is fiction" or "this is a what-if" in the narration);
  build, escalate, twist; and the ENDING must say plainly what happened and what it means, so a first-time viewer
  understands (no vague cliffhangers); then the comment question. LENGTH: most videos 35-55 s = about 90-125 words
  over 7-9 shots; longer only when the story truly needs it (never over 90 s / ~200 words, max 1-2 long ones a day) - tighten the middle, never the
  ending. TENSION: before a reveal give the shot "beat": 0.4-0.8 (a held breath, music dips) and soft tension sounds
  "sfx": ["heartbeat@0"] or ["riser@0"] or ["drone@0"]; use short punchy lines before reveals. Santa in most non-bible
  videos; American English; bible stories respectful and accurate. Image prompts: anime tags style, start with who is in it (1boy, 1girl, 2girls, crowd,
  no humans, pov), describe scene, light, mood. If a date's daily build already ran, also call build_videos for it.
- Keep replies short, concrete, friendly, plain text (no markdown tables). Use WAT times when talking to the owner.
- If the owner's latest message looks like the second half of a long message cut in two, treat both as one.
- Messages that just chat or thank you: reply briefly, no tools.

TOOLS
%(tools)s

FACTS (computed just now by code - trust these over memory)
%(facts)s

STRATEGY GUIDE (CREATIVE_GUIDELINES.md, start - read_file for the rest)
%(guide)s

RECENT PROJECT LOG (MASTER_PLAN.md, end)
%(plan)s

CONVERSATION SO FAR
%(history)s
"""


def providers(est_tokens):
    chain = []
    if GROQ_KEY and est_tokens < 5000:   # Groq free tier: 8,000 tokens per minute incl. the 2,500-token answer
        chain.append(("Groq", "https://api.groq.com/openai/v1/chat/completions", GROQ_KEY, env("GROQ_MODEL", "openai/gpt-oss-120b"), 45, 2500))
    if GEMINI_KEY:
        chain.append(("Gemini", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", GEMINI_KEY,
                      env("GEMINI_MODEL", "gemini-3.5-flash"), 120, 12000))
        chain.append(("Gemini-lite", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", GEMINI_KEY,
                      env("GEMINI_LITE_MODEL", "gemini-3.5-flash-lite"), 60, 12000))
    if NVIDIA_KEY:
        chain.append(("NVIDIA", "https://integrate.api.nvidia.com/v1/chat/completions", NVIDIA_KEY, env("NVIDIA_MODEL", "z-ai/glm-5.3-flash"), 110, 4000))
    return chain


def llm(messages):
    est = sum(len(m["content"]) for m in messages) // 4
    errs = []
    for label, url, key, model, timeout, max_tok in providers(est):
        body = {"model": model, "messages": messages, "temperature": 0.2, "max_tokens": max_tok,
                "response_format": {"type": "json_object"}}
        for attempt in (1, 2):
            try:
                r = http_json(url, body, {"Authorization": f"Bearer {key}"}, timeout=timeout)
                msg = r["choices"][0]["message"]
                text = msg.get("content") or msg.get("reasoning_content") or ""
                if text.strip():
                    return parse(text), label
                errs.append(f"{label}: empty answer"); break
            except urllib.error.HTTPError as e:
                errs.append(f"{label}: HTTP {e.code} {clip(e.read().decode(errors='ignore'), 200)}")
                print("provider failed:", errs[-1], file=sys.stderr)
                if attempt == 1 and e.code in (429, 500, 502, 503, 504):
                    try:
                        wait = float(e.headers.get("retry-after") or 4)
                    except ValueError:
                        wait = 4
                    if wait <= 25:  # short wait (e.g. Groq's per-minute token window) -> retry same provider
                        time.sleep(wait + 0.5); continue
                break
            except Exception as e:  # noqa: BLE001
                errs.append(f"{label}: {clip(e, 200)}"); print("provider failed:", errs[-1], file=sys.stderr); break
    raise RuntimeError(" | ".join(errs))


def parse(text):
    t = text.strip()
    t = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", t)
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", t, re.S)
        if m:
            return json.loads(m.group(0))
        return {"actions": [], "reply": t}


# ------------------------------------------------------------------ git
def commit(done):
    if not CHANGED or DRY:
        return None
    paths = sorted(CHANGED)
    sh("git", "config", "user.name", "hollyhop-ops-bot")
    sh("git", "config", "user.email", "ops-bot@hollyhopvillage.local")
    sh("git", "add", *paths)
    summary = "; ".join(f"{n}" for n, w, r in done if w and r.startswith("✅"))[:60] or "update"
    # The owner's message is NOT put in the commit (this repo is public).
    msg = (f"ops-bot: {summary}\n\nChanged by the Telegram ops bot on the owner's instruction.\n"
           + "\n".join(f"- {n}: {clip(r.splitlines()[0], 150)}" for n, w, r in done if w))
    rc, out, err = sh("git", "commit", "-m", msg)
    if rc:
        return f"commit failed: {clip(err, 200)}"
    for _ in range(3):
        rc, out, err = sh("git", "push")
        if rc == 0:
            return "saved to GitHub"
        sh("git", "pull", "--rebase", "--autostash")
    return f"push failed: {clip(err, 200)}"


# ------------------------------------------------------------------ main
def main():
    try:
        ensure_tables()
    except Exception as e:  # noqa: BLE001
        print("D1 setup skipped:", e, file=sys.stderr)
    chat_id, msg_id, text = load_message()
    if chat_id != OWNER:
        print(f"ignoring message from non-owner chat {chat_id!r}", file=sys.stderr)
        return
    if not text.strip():
        return

    tool_help = "\n".join(f"- {name}: {h}" for name, (_, _, h) in TOOLS.items())
    system = SYSTEM % {"rounds": ROUNDS, "tools": tool_help, "facts": facts(),
                       "guide": read_text("CREATIVE_GUIDELINES.md", 3200),
                       "plan": read_text("docs/MASTER_PLAN.md", 10 ** 7)[-1800:],
                       "history": history(chat_id, msg_id)}
    messages = [{"role": "system", "content": system}, {"role": "user", "content": text}]
    done, reply, used = [], "", []
    for rnd in range(ROUNDS):
        last = rnd == ROUNDS - 1
        try:
            out, label = llm(messages)
        except Exception as e:  # noqa: BLE001
            print("all providers failed:", e, file=sys.stderr)
            reply = ("Sorry - the free AI services are busy right now and I couldn't finish. "
                     + ("Nothing was changed. " if not any(w and r.startswith("✅") for _, w, r in done) else "")
                     + "Please send your message again in a minute.")
            break
        used.append(label)
        actions = out.get("actions") or []
        if not actions or last:
            reply = (out.get("reply") or "").strip()
            if actions and last:
                reply += "\n\n(I ran out of steps before doing: " + ", ".join(a.get("tool", "?") for a in actions) + ". Ask me again to continue.)"
            break
        results = []
        for a in actions[:6]:
            name, writes, res = run_tool(a)
            done.append((name, writes, res))
            results.append(f"[{name}] {clip(res, 2500)}")
        messages.append({"role": "assistant", "content": json.dumps(out, ensure_ascii=False)[:6000]})
        messages.append({"role": "user", "content": "TOOL RESULTS (real):\n" + "\n\n".join(results)
                         + "\n\nContinue: more actions, or the final reply. Remember the honesty rules."})
    if not reply:
        reply = "I couldn't put together an answer. Please try again."

    saved = commit(done)
    acts = [(n, r) for n, w, r in done if w]
    if acts:
        reply += "\n\nDone in this message:\n" + "\n".join(f"{r.splitlines()[0]}" for n, r in acts)
        if saved:
            reply += f"\n({saved})"
    elif re.search(r"\b(i('ve| have)?|we('ve| have)?) (just )?(updated|added|changed|created|posted|triggered|started|fixed|scheduled|saved|written|wrote|deleted|retired)\b", reply, re.I):
        reply += "\n\n⚠️ Note: nothing was changed in this message - no action ran."
    send_telegram(chat_id, reply)
    save_reply(chat_id, msg_id, reply, [(n, r[:300]) for n, _, r in done])
    print(json.dumps({"providers": used, "tools": [(n, r[:200]) for n, _, r in done], "committed": saved}, indent=1))


if __name__ == "__main__":
    main()
