"""Phase 3 (v2, Dec 14 evening on): our version of this week's breakout format, "satisfying 3D loops":
a Christmas figure made of 26 glass ornaments shatters to Jingle Bells, one ornament per note, then rebuilds.
No voice, no text on screen. Rendered by pipeline/ornaments (Blender on Kaggle), not by dayart.

  python content/build_phase3.py   -> content/phase3.json
"""
import json, os

EMOJI = {"santa": "🎅", "reindeer": "🦌", "snowman": "☃️", "tree": "🎄", "bell": "🔔", "gingerbread": "🍪",
         "gift": "🎁", "star": "⭐", "penguin": "🐧", "wreath": "🎄", "clock": "🕛", "bottle": "🍾", "firework": "🎆"}
NAME = {"santa": "Santa", "reindeer": "Reindeer", "snowman": "Snowman", "tree": "Christmas Tree", "bell": "Christmas Bell",
        "gingerbread": "Gingerbread Man", "gift": "Christmas Present", "star": "Christmas Star", "penguin": "Penguin",
        "wreath": "Christmas Wreath", "clock": "Midnight Clock", "bottle": "New Year Bottle", "firework": "New Year Firework"}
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
        ("2026-12-24", 3, "wreath:bell:wish"),
        # Dec 24 owner: only the loops, more creative. "up" = bursts at once, then builds up note by note (new night look).
        # Santa is the top figure (12k views); weak shapes (star, gift, bell, wreath) dropped.
        ("2026-12-24", 2, "santa:up"), ("2026-12-24", 4, "tree:wish:up"),
        ("2026-12-25", 1, "snowman:bell:up"), ("2026-12-25", 2, "santa:bell:wish:up"), ("2026-12-25", 3, "reindeer:up"), ("2026-12-25", 4, "santa:wish"),
        ("2026-12-26", 1, "tree:bell:up"), ("2026-12-26", 2, "gingerbread:up"), ("2026-12-26", 3, "santa:wish:up"), ("2026-12-26", 4, "penguin:bell:up"),
        ("2026-12-27", 1, "snowman:wish:up"), ("2026-12-27", 2, "santa"), ("2026-12-27", 3, "tree:bell:wish"), ("2026-12-27", 4, "penguin:up"),
        ("2026-12-28", 1, "gingerbread:bell:up"), ("2026-12-28", 2, "reindeer:bell"), ("2026-12-28", 3, "santa:bell:up"), ("2026-12-28", 4, "tree:up"),
        # New Year: 28-ornament figures to Auld Lang Syne, mixed with characters
        ("2026-12-29", 1, "clock:auld:up"), ("2026-12-29", 2, "snowman:bell:wish:up"), ("2026-12-29", 3, "bottle:auld:up"), ("2026-12-29", 4, "penguin:wish:up"),
        ("2026-12-30", 1, "firework:auld:up"), ("2026-12-30", 2, "clock:bell:auld:up"), ("2026-12-30", 3, "penguin:bell:up"), ("2026-12-30", 4, "bottle:auld"),
        ("2026-12-31", 1, "bottle:bell:auld:up"), ("2026-12-31", 2, "firework:bell:auld:up"), ("2026-12-31", 3, "clock:auld"), ("2026-12-31", 4, "firework:auld")]
CAPTIONS = ["Wait for the rebuild 👀", "Watch it till the end 👀", "The rebuild is so satisfying 😌",
            "Which one should shatter next? 👇", "Turn the sound on 🔊"]
CAPTIONS_UP = ["Wait for the last note 👀", "He watches every piece come back 👀", "Turn the sound on 🔊", "So satisfying 😌"]
THINGS = {"tree", "clock", "bottle", "firework"}  # "it", not "he"
TAGS_NY = ["#satisfying", "#newyear", "#happynewyear2027", "#auldlangsyne", "#oddlysatisfying", "#asmr", "#3danimation"]
TAGS = ["#satisfying", "#christmas", "#jinglebells", "#oddlysatisfying", "#asmr", "#3danimation", "#christmasvibes"]


def main():
    out = []
    for i, (d, slot, shape) in enumerate(PLAN):
        shape, *opts = shape.split(":")
        orn = "bell" if "bell" in opts else ""
        song = "auld" if "auld" in opts else "wish" if "wish" in opts else "jingle_bells"
        tune = "Auld Lang Syne" if song == "auld" else "We Wish You a Merry Christmas" if song == "wish" else "Jingle Bells"
        what = "Glass Bells" if orn == "bell" else "Glass Ornaments"
        up = "up" in opts
        out.append({
            "mode": "build" if up else "shatter",
            "id": f"{'UP' if up else 'OR'}-{d[5:7]}{d[8:10]}-{slot}", "date": d, "slot": slot, "phase": "phase3", "format": "ornament-loop",
            "shape": shape, "orn": orn or "ball", "song": song,
            "title": f"{NAME[shape]} Builds Himself Note by Note to {tune} {EMOJI[shape]}".replace("Himself", "Itself" if shape in THINGS else "Himself") if up else f"{NAME[shape]} of {28 if song == "auld" else 26} {what} Shatters to {tune}… Then Rebuilds {EMOJI[shape]}",
            "caption": f"{(CAPTIONS_UP if up and shape not in THINGS else CAPTIONS_UP[2:] if up else CAPTIONS)[i % (4 if up and shape not in THINGS else 2 if up else 5)]} {EMOJI[shape]}",
            "hashtags": TAGS_NY if song == "auld" else TAGS if song != "wish" else [t if t != "#jinglebells" else "#wewishyouamerrychristmas" for t in TAGS], "ai_label": True, "made_for_kids": False,
        })
    # Specials: slot 0 = never posted by the timers, only by hand. Owner Dec 24: Merry Christmas special at 00:10 Cameroon time.
    out.append({"mode": "build", "id": "SP-1225-0", "date": "2026-12-25", "slot": 0, "phase": "phase3", "format": "ornament-loop",
                "shape": "santa3d", "orn": "ball", "song": "wish", "scale": 0.6, "title": "We Wish You a Merry Christmas 🎅🎆 Santa Builds Himself Note by Note",
                "caption": "Merry Christmas! 🎅🎄 Send this to someone you love ❤️",
                "hashtags": ["#merrychristmas", "#wewishyouamerrychristmas", "#santa", "#satisfying", "#christmas2026", "#3danimation"],
                "ai_label": True, "made_for_kids": False})
    # Owner Dec 25: 3 girls + 2 boys singing and dancing (traditional song, synthetic voices, our own characters)
    out.append({"mode": "build", "id": "CR-1225-7", "date": "2026-12-25", "slot": 7, "phase": "phase3", "format": "ornament-loop",
                "shape": "carolers", "orn": "ball", "song": "wish", "scale": 0.55, "title": "We Wish You a Merry Christmas and a Happy New Year 🎄 Little Carolers Dance",
                "caption": "We wish you a Merry Christmas and a Happy New Year 🎄 Which one are you? 1, 2, 3, 4 or 5 👇",
                "hashtags": ["#merrychristmas", "#wewishyouamerrychristmas", "#happynewyear", "#christmasdance", "#christmas2026", "#3danimation"],
                "ai_label": True, "made_for_kids": False})
    # DRAFT for the owner's approval - slot 8 is never posted by the timers
    out.append({"mode": "build", "id": "NY-1226-8", "date": "2026-12-26", "slot": 8, "phase": "phase3", "format": "ornament-loop",
                "shape": "promise", "orn": "ball", "song": "wish", "scale": 0.45, "title": "Santa's New Year Wish: 1 Toy for Every 100 New Followers 🧸",
                "caption": "Every 100 new followers = 1 child gets a New Year toy 🧸 Up to 100 toys. Help us fill the sack ❤️",
                "hashtags": ["#newyear", "#giveback", "#santa", "#toys", "#happynewyear2027", "#3danimation"],
                "ai_label": True, "made_for_kids": False})
    # Owner Dec 27: videos looked the same every day -> new formats, max one ornament rebuild a day
    out = [v for v in out if v["id"] not in ("OR-1227-2",)]
    out.append({"mode": "build", "id": "BB-1227-2", "date": "2026-12-27", "slot": 2, "phase": "phase3", "format": "ornament-loop",
                "shape": "bounce", "orn": "ball", "song": "auld", "scale": 0.55, "title": "This Little Ball Plays Auld Lang Syne 🎉🎶",
                "caption": "He only wants to play one song before New Year 🎉 Did you guess it? 👇",
                "hashtags": ["#satisfying", "#newyear", "#auldlangsyne", "#marblemusic", "#oddlysatisfying", "#3danimation"],
                "ai_label": True, "made_for_kids": False})
    out = [v for v in out if v["id"] != "UP-1227-4"]
    out.append({"mode": "build", "id": "CB-1227-4", "date": "2026-12-27", "slot": 4, "phase": "phase3", "format": "ornament-loop",
                "shape": "clockboom", "orn": "ball", "song": "auld", "title": "1 Ball Becomes 2,027 Before Midnight 🕛💥",
                "caption": "Every time the clock hits a ball, there's one more. 1 becomes 2,027… then midnight 💥 What should we fill next? 👇",
                "hashtags": ["#satisfying", "#newyear2027", "#countdown", "#simulation", "#oddlysatisfying", "#bouncingball"],
                "ai_label": True, "made_for_kids": False})
    # slot 8 = posted by hand / by the scheduled task, never by the timers
    out.append({"mode": "build", "id": "RB-1228-8", "date": "2026-12-28", "slot": 8, "phase": "phase3", "format": "ornament-loop",
                "shape": "redblue", "orn": "ball", "song": "auld", "title": "Red or Blue? First to Fill the Glass Wins 🔴🔵",
                "caption": "🔴 RED or 🔵 BLUE? Comment your team before the end 👇 Send this to a friend and make them pick the other side 😂 Follow for the rematch tomorrow!",
                "hashtags": ["#redvsblue", "#satisfying", "#simulation", "#oddlysatisfying", "#whowillwin"],
                "ai_label": True, "made_for_kids": False})
    out.append({"mode": "build", "id": "MB-1228-7", "date": "2026-12-28", "slot": 7, "phase": "phase3", "format": "ornament-loop",
                "shape": "smash2027", "orn": "ball", "song": "auld", "title": "Can One Little Ball Smash All 2,027? 🎵",
                "caption": "Can one little ball smash through ALL of 2027? 💥 Every hit plays the next note. Name the song 👇 No cheating 😄\n\nGiant shape #1. What should he smash next? Follow to see if we pick yours.",
                "hashtags": ["#guessthesong", "#satisfying", "#oddlysatisfying", "#newyear2027", "#musicalball"],
                "ai_label": True, "made_for_kids": False})
    out.append({"mode": "build", "id": "CS-1228-0", "date": "2026-12-28", "slot": 0, "phase": "phase3", "format": "ornament-loop",
                "shape": "strings", "orn": "ball", "song": "auld", "title": "6 Countries, 1 Winner: Don't Lose Your Last String!",
                "caption": "Which country are you cheering for? 👇 🇧🇷🇮🇳🇳🇬🇺🇸🇲🇦🇮🇩\n\nEvery bounce adds a string. Lose your last one and you're out 💥 Send this to someone from another country 😄\n\nYour country isn't here? Comment it and follow. The most requested ones play next!",
                "hashtags": ["#countries", "#simulation", "#satisfying", "#battle", "#whowillwin"],
                "ai_label": True, "made_for_kids": False})
    out.append({"mode": "build", "id": "MB-1229-7", "date": "2026-12-29", "slot": 7, "phase": "phase3", "format": "ornament-loop",
                "shape": "smashstar", "orn": "ball", "song": "auld", "title": "Can He Smash All 1,000? Name the Song 🎵",
                "caption": "2027 was easy. Can he smash a giant STAR? ⭐💥 You know this song... what is it called? 👇\n\nGiant shape #2. Comment the next shape and follow to see if he smashes yours!",
                "hashtags": ["#guessthesong", "#satisfying", "#oddlysatisfying", "#musicalball", "#simulation"],
                "ai_label": True, "made_for_kids": False})
    out.append({"mode": "build", "id": "SB-1229-8", "date": "2026-12-29", "slot": 8, "phase": "phase3", "format": "ornament-loop",
                "shape": "steps", "orn": "ball", "song": "auld", "title": "Every Step Plays a Note 🎹 Name It!",
                "caption": "Every step plays a note 🎹 How many did you need before you knew the song? 👇\n\nFollow and tell us which song he should play next 🎵",
                "hashtags": ["#guessthesong", "#satisfying", "#oddlysatisfying", "#piano", "#musicalball"],
                "ai_label": True, "made_for_kids": False})
    out.append({"mode": "build", "id": "HB-1229-0", "date": "2026-12-29", "slot": 0, "phase": "phase3", "format": "ornament-loop",
                "shape": "beat", "orn": "ball", "song": "auld", "title": "Every Heartbeat Makes More 🖤 How Many Can It Hold?",
                "caption": "One ball. One heartbeat at a time 🖤 How many can it hold before it breaks? Guess before you watch 👇\n\nSend this to someone who makes your heart do this 😄 Follow for the next machine.",
                "hashtags": ["#satisfying", "#simulation", "#oddlysatisfying", "#heartbeat", "#asmr"],
                "ai_label": True, "made_for_kids": False})
    out.append({"mode": "build", "id": "MB-1229-6", "date": "2026-12-29", "slot": 6, "phase": "phase3", "format": "ornament-loop",
                "shape": "smashmoon", "orn": "ball", "song": "auld", "title": "Can He Smash the Whole Moon? Name the Song 🎵",
                "caption": "First 2027, then a star... now the MOON 🌙💥 Your grandparents know this song. Do you? 👇\n\nGiant shape #3. Comment the next shape and follow to see if he smashes yours!",
                "hashtags": ["#guessthesong", "#satisfying", "#oddlysatisfying", "#musicalball", "#simulation"],
                "ai_label": True, "made_for_kids": False})
    out.append({"mode": "build", "id": "CD-1231-8", "date": "2026-12-31", "slot": 8, "phase": "phase3", "format": "ornament-loop",
                "shape": "countdown", "orn": "ball", "song": "auld", "title": "The Last 10 Seconds of 2026 🕛💥",
                "caption": "The last 10 seconds of 2026 🕛 1 ball becomes 1,024... wait for midnight 💥\n\nWhat's your one wish for 2027? 👇 Send this to the person you want next to you at midnight ✨\n\nFollow for more in 2027!",
                "hashtags": ["#newyear2027", "#happynewyear", "#countdown", "#satisfying", "#newyearseve"],
                "ai_label": True, "made_for_kids": False})
    out.append({"mode": "build", "id": "BP-1231-7", "date": "2026-12-31", "slot": 7, "phase": "phase3", "format": "ornament-loop",
                "shape": "bottle", "orn": "ball", "song": "auld", "title": "Happy New Year 2027! Wait for the POP 🍾",
                "caption": "HAPPY NEW YEAR 2027! 🎉 Wait for the pop 🍾💥\n\nWhich country are you celebrating from? 👇 Send this to someone you want to start 2027 with ✨\n\nFollow, we're only getting started!",
                "hashtags": ["#happynewyear", "#newyear2027", "#hello2027", "#satisfying", "#countdown"],
                "ai_label": True, "made_for_kids": False})
    out.append({"mode": "build", "id": "MB-0101-7", "date": "2027-01-01", "slot": 7, "phase": "phase3", "format": "ornament-loop",
                "shape": "smashcat", "orn": "ball", "song": "auld", "title": "Don't Wake the Giant Cat 😹",
                "caption": "Shhh... don't wake the giant cat 😴🐱 Wait for the last one 😹\n\nTag the friend who would definitely wake her up 👇\n\nWho should he wake up next? Follow, we make the best ones!",
                "hashtags": ["#cat", "#catlover", "#satisfying", "#oddlysatisfying", "#guessthesong"],
                "ai_label": True, "made_for_kids": False})
    out.append({"mode": "build", "id": "PL-0102-7", "date": "2027-01-02", "slot": 7, "phase": "phase3", "format": "ornament-loop",
                "shape": "planner", "orn": "ball", "song": "auld", "title": "From Chaos to Calm: Our 2027 Family Planner",
                "caption": "POV: your family finally has a plan for 2027 😌📒\n\nComment PLAN and we'll send you the link 👇 (it's in our bio too)\n\n39 pages to print at home or use on your iPad: calendar, chores, meals, savings and goals.\n\nTag the one who forgets everything 😂",
                "hashtags": ["#familyplanner", "#2027planner", "#momlife", "#getorganized", "#printableplanner"],
                "ai_label": True, "made_for_kids": False})
    for v in out:  # Dec 25 evening: the carolers take the slot; this Santa is posted by hand later the same night
        if v["id"] == "OR-1225-4":
            v["slot"] = 0
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phase3.json")
    json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "videos ->", p)


if __name__ == "__main__":
    main()
