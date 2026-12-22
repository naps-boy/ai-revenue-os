"""Phase 3 (v2, Dec 14 evening on): our version of this week's breakout format, "satisfying 3D loops":
a Christmas figure made of 26 glass ornaments shatters to Jingle Bells, one ornament per note, then rebuilds.
No voice, no text on screen. Rendered by pipeline/ornaments (Blender on Kaggle), not by dayart.

  python content/build_phase3.py   -> content/phase3.json
"""
import json, os

EMOJI = {"santa": "🎅", "reindeer": "🦌", "snowman": "☃️", "tree": "🎄", "bell": "🔔", "gingerbread": "🍪",
         "gift": "🎁", "star": "⭐", "penguin": "🐧", "wreath": "🎄"}
NAME = {"santa": "Santa", "reindeer": "Reindeer", "snowman": "Snowman", "tree": "Christmas Tree", "bell": "Christmas Bell",
        "gingerbread": "Gingerbread Man", "gift": "Christmas Present", "star": "Christmas Star", "penguin": "Penguin",
        "wreath": "Christmas Wreath"}
PLAN = [("2026-12-15", 3, "santa"), ("2026-12-15", 5, "reindeer"), ("2026-12-15", 6, "snowman"),
        ("2026-12-16", 3, "tree"), ("2026-12-16", 5, "bell"), ("2026-12-16", 6, "gingerbread"),
        ("2026-12-17", 3, "penguin"), ("2026-12-17", 5, "gift"), ("2026-12-17", 6, "star"),
        ("2026-12-18", 3, "wreath"),
        # bell-ornament versions (owner: "use bell"); slot 5 avoided - its cron fires before 02:00 UTC and posts nothing
        ("2026-12-18", 6, "santa:bell"), ("2026-12-19", 3, "reindeer:bell"), ("2026-12-19", 6, "snowman:bell"),
        ("2026-12-20", 3, "tree:bell"), ("2026-12-20", 6, "gingerbread:bell"), ("2026-12-21", 3, "penguin:bell"),
        ("2026-12-22", 3, "gift:bell"), ("2026-12-22", 4, "tree:wish"),
        # Christmas week: 3 loops a day, songs alternate between Jingle Bells and We Wish You a Merry Christmas
        ("2026-12-23", 3, "star:bell"), ("2026-12-23", 4, "reindeer:wish"),
        ("2026-12-24", 2, "snowman"), ("2026-12-24", 3, "wreath:bell:wish"), ("2026-12-24", 4, "santa:bell"),
        ("2026-12-25", 2, "reindeer:bell:wish"), ("2026-12-25", 3, "bell:bell"), ("2026-12-25", 4, "tree:wish"),
        ("2026-12-26", 2, "gift"), ("2026-12-26", 3, "santa:wish"), ("2026-12-26", 4, "penguin:bell"),
        ("2026-12-27", 2, "snowman:wish"), ("2026-12-27", 3, "tree"), ("2026-12-27", 4, "gingerbread:wish"),
        ("2026-12-28", 2, "wreath"), ("2026-12-28", 3, "snowman:bell:wish"), ("2026-12-28", 4, "star")]
CAPTIONS = ["Wait for the rebuild 👀", "Watch it till the end 👀", "The rebuild is so satisfying 😌",
            "Which one should shatter next? 👇", "Turn the sound on 🔊"]
TAGS = ["#satisfying", "#christmas", "#jinglebells", "#oddlysatisfying", "#asmr", "#3danimation", "#christmasvibes"]


def main():
    out = []
    for i, (d, slot, shape) in enumerate(PLAN):
        shape, *opts = shape.split(":")
        orn = "bell" if "bell" in opts else ""
        song = "wish" if "wish" in opts else "jingle_bells"
        tune = "We Wish You a Merry Christmas" if song == "wish" else "Jingle Bells"
        what = "Glass Bells" if orn == "bell" else "Glass Ornaments"
        out.append({
            "id": f"OR-{d[5:7]}{d[8:10]}-{slot}", "date": d, "slot": slot, "phase": "phase3", "format": "ornament-loop",
            "shape": shape, "orn": orn or "ball", "song": song,
            "title": f"{NAME[shape]} of 26 {what} Shatters to {tune}… Then Rebuilds {EMOJI[shape]}",
            "caption": f"{CAPTIONS[i % len(CAPTIONS)]} {EMOJI[shape]}",
            "hashtags": TAGS if song != "wish" else [t if t != "#jinglebells" else "#wewishyouamerrychristmas" for t in TAGS], "ai_label": True, "made_for_kids": False,
        })
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phase3.json")
    json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "videos ->", p)


if __name__ == "__main__":
    main()
