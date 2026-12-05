"""Daily art: turn a day's jobs.json into a Kaggle GPU script that draws one vertical image per
shot (three variations for videos with fewer than 3 shots), then (after Kaggle) into videos.

  python dayart.py prepare jobs.json kdir      -> kdir/gen_day.py + kernel-metadata.json
  python dayart.py render jobs.json imgdir dist -> dist/<id>.mp4 + dist/<id>.json (for post.py)
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KUSER = os.environ.get("KAGGLE_USERNAME", "mehnapoelionfuh")

GPU_TEMPLATE = r'''
import os, subprocess, sys, time, torch
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate"], check=False)
from diffusers import StableDiffusionXLPipeline, AutoencoderKL, EulerAncestralDiscreteScheduler
OUT = "/kaggle/working/day"; os.makedirs(OUT, exist_ok=True)
QUAL = "masterpiece, high score, great score, absurdres, cozy storybook anime illustration, soft painterly shading"
NEG = ("lowres, bad anatomy, bad hands, extra fingers, missing fingers, text, watermark, logo, signature, "
       "blurry, jpeg artifacts, worst quality, low quality, nsfw, scary, horror, gore")
vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
pipe = StableDiffusionXLPipeline.from_pretrained("cagliostrolab/animagine-xl-4.0", vae=vae, torch_dtype=torch.float16).to("cuda:0")
pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
t0 = time.time()
for name, prompt, seed in JOBS:
    g = torch.Generator("cuda").manual_seed(seed)
    img = pipe(f"{prompt}, {QUAL}", negative_prompt=NEG, width=768, height=1344,
               num_inference_steps=26, guidance_scale=5.0, generator=g).images[0]
    img.save(f"{OUT}/{name}.png"); print("saved", name, round(time.time() - t0), "s", flush=True)
print("done", round((time.time() - t0) / 60, 1), "min")
'''


def clean(p):
    p = p.replace(", vertical 9:16", "").replace("vertical 9:16", "")
    tags = []
    if "9-year-old girl" in p: tags.append("1girl, child")
    if "fox" in p: tags.append("fox")
    if "grandfather" in p: tags.append("old man")
    if not tags and not any(w in p for w in ("crowd", "villagers", "woman", "baker")): tags.append("no humans, scenery")
    return re.sub(r"\s+", " ", ", ".join(tags) + ", " + p).strip(" ,")


def plan(videos):
    """Return [(image_name, prompt, seed, video_id, shot_index, part)]"""
    out = []
    for v in videos:
        n = len(v["shots"]); reps = 3 if n < 3 else 1
        for si, s in enumerate(v["shots"]):
            for r in range(reps):
                out.append((f"{v['id']}_{si}_{r}", clean(s["prompt"]), 2000 + si * 10 + r, v["id"], si, r))
    return out


def prepare(jobs, kdir):
    vids = json.load(open(jobs)); os.makedirs(kdir, exist_ok=True)
    jl = [(n, p, sd) for n, p, sd, *_ in plan(vids)]
    open(os.path.join(kdir, "gen_day.py"), "w").write("JOBS = " + json.dumps(jl, ensure_ascii=False) + "\n" + GPU_TEMPLATE)
    json.dump({"id": f"{KUSER}/hollyhop-day", "title": "hollyhop-day", "code_file": "gen_day.py", "language": "python",
               "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
               "machine_shape": "NvidiaTeslaP100", "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
              open(os.path.join(kdir, "kernel-metadata.json"), "w"))
    print(len(jl), "images for", len(vids), "videos")


HL = {"key", "keys", "brass", "gone", "thief", "stole", "ruined", "danger", "stopped", "watching", "who", "secret",
      "last", "finale", "glowed", "nobody", "two", "three", "dark", "snowman", "door", "free", "days", "please"}
ZOOMS = [(1.0, 1.18), (1.18, 1.0), (1.05, 1.22), (1.2, 1.04)]
END = {"free": [["FREE Christmas pack", 70, [255, 214, 64]], ["link in bio", 62, [255, 255, 255]]],
       "shop": [["The full Christmas pack", 66, [255, 214, 64]], ["link in bio", 62, [255, 255, 255]]]}


def split_sentences(t, k):
    parts = [x.strip() for x in re.split(r"(?<=[.!?…])\s+", t) if x.strip()]
    if len(parts) < k:
        return parts + [""] * (k - len(parts))
    per = len(parts) / k
    return [" ".join(parts[int(i * per):int((i + 1) * per)]) for i in range(k)]


def spec_for(v, imgdir):
    shots, items = [], [x for x in plan([v])]
    reps = 3 if len(v["shots"]) < 3 else 1
    for idx, (name, prompt, _, _, si, r) in enumerate(items):
        nar = v["shots"][si]["narration"] or ""
        say = split_sentences(nar, reps)[r] if reps > 1 else nar
        low = prompt.lower() + " " + say.lower()
        sfx = ["whoosh@0"] if idx else []
        if "key" in low: sfx.append("sparkle@0.8")
        if "fox" in low and r == 0: sfx.append("bell@0.3")
        if any(w in low for w in ("glow", "light", "cheer", "burst")): sfx.append("glow@0.2")
        sh = {"img": f"{name}.png", "box": [384, 672, 768], "zoom": list(ZOOMS[idx % 4]), "pan": [0, 30 if idx % 2 else -30]}
        if say:
            sh["say"] = say
        else:
            sh["dur"] = 2.6
        if any(w in low for w in ("night", "dark", "silhouette", "watching")): sh["light"] = 0.8
        shots.append(sh)
    if v["title"].lower().startswith(("ep ", "ep")) and "finale" not in v["title"].lower():
        shots[-1].setdefault("sfx", []).append("sting@1.0")
    shots[-1].setdefault("sfx", [])
    m = re.match(r"Ep (\d+)", v["title"])
    card = ([[f"Episode {int(m.group(1)) + 1}", 96, [255, 214, 64]], ["tomorrow", 80, [255, 255, 255]]] if m and "FINALE" not in v["title"] else []) \
        + END.get(v.get("cta"), END["free"])
    last = shots[-1]
    shots.append({"img": last["img"], "box": [384, 672, 768], "zoom": [1.2, 1.25], "light": 0.55, "dur": 3.0, "card": card})
    for s in shots:
        s["sfx"] = s.get("sfx", [])
    return {"art_dir": imgdir, "voice": "bf_emma", "hook": v["hook"], "hook_secs": 2.6, "hl": sorted(HL), "shots": shots}


def render(jobs, imgdir, dist):
    sys.path.insert(0, HERE)
    import stillshort
    os.makedirs(dist, exist_ok=True)
    for v in json.load(open(jobs)):
        out = os.path.join(dist, f"{v['id']}.mp4")
        try:
            stillshort.render(spec_for(v, imgdir), out)
        except Exception as e:  # one broken video must not stop the day
            print("FAILED", v["id"], repr(e)); continue
        meta = {k: v[k] for k in ("id", "title", "caption", "hashtags", "date", "slot")}
        meta["file"] = f"dist/{v['id']}.mp4"
        json.dump(meta, open(os.path.join(dist, f"{v['id']}.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prepare":
        prepare(sys.argv[2], sys.argv[3])
    elif cmd == "render":
        render(sys.argv[2], sys.argv[3], sys.argv[4])
