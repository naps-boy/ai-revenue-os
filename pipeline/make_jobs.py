"""Select videos from the content plans (content/*.json) for a date.

  python make_jobs.py 2026-12-06                 -> JSON list of that day's videos
  python make_jobs.py 2026-12-06 --slot 2 --id-only  -> the id for slot 2
  python make_jobs.py --date-of A-W1-07          -> the date of a video id

Rules: videos marked "retired", or listed in content/bot_retired.txt, are skipped. Each (date, slot)
has one video; the Telegram bot's file content/bot_videos.json wins over the other plans, so the
owner can replace any planned video by chatting with the bot.
"""
import glob, json, os, sys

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


def main(a):
    vids = all_videos()
    if a and a[0] == "--date-of":
        print(next(v["date"] for v in vids if v["id"] == a[1])); return
    date = a[0]
    day = [v for v in vids if v["date"] == date]
    if "--slot" in a:
        s = int(a[a.index("--slot") + 1]); day = [v for v in day if v["slot"] == s]
    if "--id-only" in a:
        print(day[0]["id"] if day else ""); return
    print(json.dumps(day, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
