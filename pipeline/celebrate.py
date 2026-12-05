"""6th daily short: a Christmas celebration music video (song supplied by the owner, visuals by Wan).

Separate from the 5 story shorts: own Kaggle job, own releases (celebrate-assets-v1, celebrate-<date>), own posting slot.
Reuses stillshort.render unchanged (no narration -> the song plays at full level).

  python celebrate.py prepare kdir                      -> Kaggle job drawing the celebration scenes with Wan
  python celebrate.py build assets_dir song.mp3 dates dist   -> C-MMDD.mp4 + .json for each date (comma-separated)
"""
import json, os, subprocess, sys, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

KUSER = os.environ.get("KAGGLE_USERNAME", "mehnapoelionfuh")
MIRA = "a 9-year-old girl with a short dark-brown bob, warm brown skin, red knitted scarf, mustard-yellow duffle coat, green mittens"
FOX = "a small orange fox with a blue knitted hat with a white pompom and a little golden bell"
OTTO = "a kind old grandfather with a white beard, round glasses and a brown cardigan"
VILLAGE = "cozy snowy christmas village with warm glowing windows, string lights and lanterns"

# motion clips (5 s each) - the moments that move
CLIPS = [
    ("cel_c01", f"{VILLAGE}, a giant christmas tree in the village square lights up all at once, children cheer and jump"),
    ("cel_c02", f"{MIRA} dancing and spinning happily in falling snow in the village square, string lights glowing"),
    ("cel_c03", f"{FOX} jumping and rolling playfully in fresh snow next to wrapped presents, snowflakes falling"),
    ("cel_c04", f"colorful fireworks bursting over a {VILLAGE} at night, villagers looking up and cheering"),
    ("cel_c05", f"{OTTO} and {MIRA} hanging glowing ornaments on a christmas tree by a crackling fireplace, laughing"),
    ("cel_c06", f"a lantern parade of happy villagers walking through the {VILLAGE} at dusk, snow falling gently"),
    ("cel_c07", f"children ice skating and laughing on a frozen pond surrounded by snowy pine trees with lights"),
    ("cel_c08", f"{FOX} tearing open a christmas present, red ribbon flying, wagging its tail with joy"),
]
# still pictures (Ken Burns zoom/pan), same Wan look as the clips
STILLS = [
    ("cel_s01", f"wide view of a {VILLAGE} at night, big decorated christmas tree, full moon, snow"),
    ("cel_s02", f"close-up of {MIRA} smiling with snowflakes on her eyelashes, warm christmas lights bokeh"),
    ("cel_s03", f"{FOX} sitting proudly under a decorated christmas tree, presents all around, warm light"),
    ("cel_s04", f"{OTTO} holding a tray of gingerbread cookies, smiling, cozy bakery with christmas decorations"),
    ("cel_s05", "a festive village bakery window full of gingerbread houses and candy canes, snow outside"),
    ("cel_s06", f"villagers singing christmas carols together in the snowy square, holding candles, joyful faces"),
    ("cel_s07", f"{MIRA} and {FOX} building a snowman with a red scarf, laughing, village lights behind"),
    ("cel_s08", "a wooden sleigh full of wrapped presents in the snow, glowing lanterns, magical sparkles"),
    ("cel_s09", "a cozy living room with a fireplace, stockings hanging, christmas tree, warm golden light"),
    ("cel_s10", f"{MIRA} holding a sparkler, golden sparks, night sky with stars, festive and magical"),
    ("cel_s11", "a table with a christmas feast, roast, pies, candles and ribbons, warm family celebration"),
    ("cel_s12", f"{FOX} with its head peeking out of a christmas stocking, cute, cozy"),
    ("cel_s13", f"the village clock tower decorated with wreaths and lights, snow falling, night"),
    ("cel_s14", f"children having a snowball fight in the {VILLAGE}, laughing, snow flying"),
    ("cel_s15", f"{OTTO} reading a christmas story to children by the fireplace, everyone smiling"),
    ("cel_s16", "a glowing star on top of a giant christmas tree against a starry night sky"),
    ("cel_s17", f"{MIRA} hugging {FOX} in the snow, both happy, christmas lights in the background"),
    ("cel_s18", "a horse-drawn sleigh with bells riding through a snowy forest with lanterns at dusk"),
    ("cel_s19", "hot cocoa mugs with marshmallows on a windowsill, snowy village outside, cozy"),
    ("cel_s20", f"the whole village gathered around the giant tree, arms raised, celebrating, confetti and snow"),
    ("cel_s21", "a gingerbread house covered in icing and candies on a wooden table, christmas lights bokeh"),
    ("cel_s22", f"{FOX} wearing a tiny red santa hat, sitting in the snow, looking happy"),
    ("cel_s23", f"a frosted window with a candle, view of the {VILLAGE} under falling snow"),
    ("cel_s24", f"fireworks reflected on a frozen lake beside the {VILLAGE}, magical night"),
]

ZOOMS = [(1.0, 1.15), (1.15, 1.0), (1.04, 1.2), (1.18, 1.03)]
PATTERN = "CSSCSCSSCS"  # 10 shots x 5 s = 50 s, then the end card


def prepare(kdir):
    """Kaggle job: reuse the proven Wan kernel code from wanday (clips + 1-frame stills), own kernel id."""
    import wanday
    os.makedirs(kdir, exist_ok=True)
    open(os.path.join(kdir, "gen_wan.py"), "w").write(
        "CLIPS = " + json.dumps([list(c) for c in CLIPS]) + "\nSTILLS = " + json.dumps([list(s) for s in STILLS])
        + f"\nSTEPS = {wanday.STEPS}\nBUDGET_S = {int(os.environ.get('CEL_BUDGET_MIN', '230')) * 60}\n" + wanday.GPU)
    json.dump({"id": f"{KUSER}/hollyhop-celebrate", "title": "hollyhop-celebrate", "code_file": "gen_wan.py",
               "language": "python", "kernel_type": "script", "is_private": True, "enable_gpu": True,
               "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [],
               "competition_sources": [], "kernel_sources": []}, open(os.path.join(kdir, "kernel-metadata.json"), "w"))
    print(len(CLIPS), "clips,", len(STILLS), "stills")


def first_frame(clip, png):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-frames:v", "1", "-vf", "scale=768:1344", png], check=True)


def build(adir, song, dates, dist, title="Jingle Bells"):
    import stillshort, dayart
    os.makedirs(dist, exist_ok=True)
    clips = [c for c, _ in CLIPS if os.path.exists(os.path.join(adir, c + ".mp4"))]
    stills = [s for s, _ in STILLS if os.path.exists(os.path.join(adir, s + ".png"))]
    for c in clips:  # every shot needs a picture too (fallback + end card)
        if not os.path.exists(os.path.join(adir, c + ".png")):
            first_frame(os.path.join(adir, c + ".mp4"), os.path.join(adir, c + ".png"))
    if len(stills) + len(clips) < 6:
        raise SystemExit(f"not enough scenes yet ({len(clips)} clips, {len(stills)} stills)")
    for i, d in enumerate(dates):
        shots, ci, si = [], i * 4, i * 6
        for k, kind in enumerate(PATTERN):
            if kind == "C" and clips:
                name = clips[ci % len(clips)]; ci += 1
                sh = {"img": name + ".png", "clip": name + ".mp4", "zoom": [1.0, 1.06], "pan": [0, 0]}
            else:
                name = (stills or clips)[si % len(stills or clips)]; si += 1
                sh = {"img": name + ".png", "zoom": list(ZOOMS[k % 4]), "pan": [0, 30 if k % 2 else -30]}
            sh.update({"box": [384, 672, 768], "dur": 5.0, "sfx": []})
            if k == 0:
                sh["flash"] = 1
            shots.append(sh)
        card = [["Merry Christmas", 72, [255, 214, 64]], ["from Hollyhop Village", 52, [255, 255, 255]]] + dayart.END["free"]
        shots.append({"img": shots[-1]["img"], "box": [384, 672, 768], "zoom": [1.2, 1.25], "light": 0.55, "dur": 3.0,
                      "card": card, "sfx": []})
        spec = {"art_dir": adir, "voice": "bf_emma", "hook": f"{title} - sing along!", "hook_secs": 2.6, "hl": [],
                "shots": shots, "music_file": song, "music_start": 0}
        vid = "C-" + d[5:7] + d[8:10]
        out = os.path.join(dist, vid + ".mp4")
        stillshort.render(spec, out)
        meta = {"id": vid, "title": f"{title} 🎄 Hollyhop Village Christmas", "date": d, "slot": 6, "time": "12:00 AM",
                "caption": f"{title} in Hollyhop Village 🎄✨ Sing along and tag someone who loves Christmas!\n\n"
                           "Free Christmas activity pack for your family — link in bio.",
                "hashtags": ["#christmas", "#christmassongs", "#christmasmusic", "#jinglebells", "#cozychristmas",
                             "#christmasvibes", "#hollyhopvillage"],
                "file": f"dist/{vid}.mp4"}
        json.dump(meta, open(os.path.join(dist, vid + ".json"), "w"), ensure_ascii=False, indent=1)
        print("built", vid)


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare(sys.argv[2])
    elif sys.argv[1] == "build":
        build(sys.argv[2], sys.argv[3], sys.argv[4].split(","), sys.argv[5],
              os.environ.get("SONG_TITLE", "Jingle Bells"))
