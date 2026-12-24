"""Select videos from the content plans (content/*.json) for a date.

  python make_jobs.py 2026-12-06                 -> JSON list of that day's videos
  python make_jobs.py 2026-12-06 --slot 2 --id-only  -> the id for slot 2
  python make_jobs.py --date-of A-W1-07          -> the date of a video id

Rules: videos marked "retired", or listed in content/bot_retired.txt, are skipped. Each (date, slot)
has one video; the Telegram bot's file content/bot_videos.json wins over the other plans, so the
owner can replace any planned video by chatting with the bot.
"""
import datetime as dt, glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def all_videos():
    rp = os.path.join(ROOT, "content", "bot_retired.txt")
    retired = set(open(rp).read().split()) if os.path.exists(rp) else set()
    files = sorted(glob.glob(os.path.join(ROOT, "content", "*.json")),
                   key=lambda f: (not os.path.basename(f).startswith("bot_"), f))
    vids, taken = [], set()
    for f in files:
        for v in json.load(open(f, encoding="utf-8")):
            if not isinstance(v, dict) or v.get("retired") or v.get("id") in retired:
                continue
            key = (v["date"], v["slot"])
            if key in taken:
                continue
            taken.add(key); vids.append(v)
    return vids


SLOT_HOUR = {1: 8, 2: 13, 3: 17, 4: 20}  # UTC start of each post.yml slot (slot 5 unused, slot 6 = post-celebrate)


def posted_ids(date):
    """ids in release videos-<date> that already have a .posted record (None if the release can't be read)."""
    try:
        out = subprocess.run(["gh", "release", "view", f"videos-{date}", "--json", "assets", "--jq", ".assets[].name"],
                             capture_output=True, text=True, timeout=60)
    except Exception:  # noqa: BLE001
        return None
    if out.returncode:
        return None if "not found" not in (out.stderr or "").lower() else set()
    return {n[:-7] for n in out.stdout.split() if n.endswith(".posted")}


def catch_up(vids, now=None, posted=posted_ids):
    """GitHub starts scheduled runs hours late or not at all (Dec 22-23: 13:11 slot never ran, others 1-4 h late),
    so a run no longer trusts its clock hour: it posts the OLDEST video that is due (slot time passed, within the
    last 30 h) and not yet posted. Returns an id, "" if nothing is due, or None if releases can't be read."""
    now = now or dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    due = []
    for v in vids:
        h = SLOT_HOUR.get(v.get("slot"))
        if h is None:
            continue
        t = dt.datetime.fromisoformat(v["date"]) + dt.timedelta(hours=h)
        if t <= now and now - t <= dt.timedelta(hours=30):
            due.append((t, v["id"], v["date"]))
    cache = {}
    for t, vid, d in sorted(due):
        if d not in cache:
            cache[d] = posted(d)
        if cache[d] is None:
            return None
        if vid not in cache[d]:
            return vid
    return ""


def main(a):
    vids = all_videos()
    if a and a[0] == "--date-of":
        print(next(v["date"] for v in vids if v["id"] == a[1])); return
    date = a[0]
    if "--id-only" in a and "--slot" in a and a[a.index("--slot") + 1] != "6" and os.environ.get("GH_TOKEN"):
        vid = catch_up(vids)
        if vid is not None:
            print(vid); return
    day = [v for v in vids if v["date"] == date]
    if "--slot" in a:
        s = int(a[a.index("--slot") + 1]); day = [v for v in day if v["slot"] == s]
    if "--id-only" in a:
        print(day[0]["id"] if day else ""); return
    print(json.dumps(day, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
