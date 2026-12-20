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
QUAL = "masterpiece, high score, great score, absurdres"
vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
if JOBS:  # a 3D-only build (Santa wish) skips the anime model
    pipe = StableDiffusionXLPipeline.from_pretrained("cagliostrolab/animagine-xl-4.0", vae=vae, torch_dtype=torch.float16).to("cuda:0")
    pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
t0 = time.time()
for name, prompt, seed, neg in JOBS:
    g = torch.Generator("cuda").manual_seed(seed)
    img = pipe(f"{prompt}, {QUAL}", negative_prompt=neg, width=768, height=1344,
               num_inference_steps=26, guidance_scale=5.0, generator=g).images[0]
    img.save(f"{OUT}/{name}.png"); print("saved", name, round(time.time() - t0), "s", flush=True)
print("art done", round((time.time() - t0) / 60, 1), "min", flush=True)

# ---------- flipbook: chain small img2img changes from each keyframe so the shot looks like it moves ----------
try:
    from PIL import Image
    from diffusers import StableDiffusionXLImg2ImgPipeline
    i2i = StableDiffusionXLImg2ImgPipeline(**pipe.components) if FLIP else None
    for name, prompt, seed, neg, moves in FLIP:
        if time.time() - t0 > FLIP_BUDGET_S:
            print("flipbook time budget reached; remaining shots keep one frame", flush=True); break
        base = Image.open(f"{OUT}/{name}.png").convert("RGB")
        for k, mv in enumerate(moves, 1):
            g = torch.Generator("cuda").manual_seed(seed + 100 * k)
            p = f"{prompt}, {mv}, {QUAL}" if mv else f"{prompt}, {QUAL}"
            base = i2i(p, image=base, strength=0.42, negative_prompt=neg, num_inference_steps=26,
                       guidance_scale=5.0, generator=g).images[0]
            base.save(f"{OUT}/{name}_f{k}.png")
        print("flipbook", name, len(moves), "frames", round(time.time() - t0), "s", flush=True)
    del i2i
except Exception as e:
    print("FLIPBOOK FAILED", repr(e)[:300], flush=True)

# ---------- 3D stage (Santa midnight wishes): a 3D-capable SDXL model, more steps, more motion frames ----------
import gc
if JOBS3D:
    try:
        del pipe, i2i
    except NameError:
        pass
    gc.collect(); torch.cuda.empty_cache()
    try:
        from PIL import Image
        from diffusers import StableDiffusionXLImg2ImgPipeline, DPMSolverMultistepScheduler
        p3 = None
        for repo in ("RunDiffusion/Juggernaut-XL-v9", "stabilityai/stable-diffusion-xl-base-1.0"):
            try:
                p3 = StableDiffusionXLPipeline.from_pretrained(repo, vae=vae, torch_dtype=torch.float16).to("cuda:0")
                print("3D model:", repo, flush=True); break
            except Exception as e:
                print("3D model failed", repo, repr(e)[:200], flush=True)
        p3.scheduler = DPMSolverMultistepScheduler.from_config(p3.scheduler.config, use_karras_sigmas=True)
        for name, prompt, seed, neg in JOBS3D:
            g = torch.Generator("cuda").manual_seed(seed)
            img = p3(prompt, negative_prompt=neg, width=768, height=1344, num_inference_steps=40,
                     guidance_scale=5.5, generator=g).images[0]
            img.save(f"{OUT}/{name}.png"); print("saved 3D", name, round(time.time() - t0), "s", flush=True)
        i3 = StableDiffusionXLImg2ImgPipeline(**p3.components)
        for name, prompt, seed, neg, moves in FLIP3D:
            base = Image.open(f"{OUT}/{name}.png").convert("RGB")
            for k, mv in enumerate(moves, 1):  # small steps from the keyframe = smooth, believable motion
                g = torch.Generator("cuda").manual_seed(seed + 100 * k)
                fr = i3(f"{prompt}, {mv}" if mv else prompt, image=base, strength=0.3, negative_prompt=neg,
                        num_inference_steps=40, guidance_scale=5.5, generator=g).images[0]
                fr.save(f"{OUT}/{name}_f{k}.png")
            print("3D flipbook", name, len(moves), "frames", round(time.time() - t0), "s", flush=True)
        del p3, i3
    except Exception as e:
        print("3D STAGE FAILED", repr(e)[:300], flush=True)

# ---------- motion: animate the key shots with LTX-Video image-to-video ----------
for _n in ("pipe", "vae", "i2i"):
    globals().pop(_n, None)
gc.collect(); torch.cuda.empty_cache()
try:
    if not MOTION:
        raise RuntimeError("motion stage off")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "imageio", "imageio-ffmpeg", "sentencepiece"], check=False)
    from PIL import Image
    from diffusers import LTXImageToVideoPipeline
    from diffusers.utils import export_to_video
    W, H, N = 512, 896, 97
    STYLE = "2D anime illustration, cozy christmas storybook, smooth natural motion, gentle camera movement"
    MNEG = "worst quality, inconsistent motion, blurry, jittery, distorted, deformed face, morphing, text, watermark"
    lp = LTXImageToVideoPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=torch.float16)
    lp.text_encoder.to("cpu", torch.float32)   # T5 overflows in fp16: encode on CPU in fp32
    embs = {}
    with torch.no_grad():
        for name, prompt in MOTION:
            pe, pm, ne, nm = lp.encode_prompt(prompt=f"{prompt}, {STYLE}", negative_prompt=MNEG, do_classifier_free_guidance=True,
                                              device="cpu", dtype=torch.float32, max_sequence_length=128)
            embs[name] = [t.to("cuda", torch.float16) if t.is_floating_point() else t.to("cuda") for t in (pe, pm, ne, nm)]
    lp.text_encoder = None; gc.collect()
    lp.transformer.to("cuda"); lp.vae.to("cuda", torch.float16); lp.vae.enable_tiling()
    for name, _ in MOTION:
        if time.time() - t0 > BUDGET_S:
            print("time budget reached; remaining shots stay still", flush=True); break
        try:
            img = Image.open(f"{OUT}/{name}.png").convert("RGB").resize((W, H), Image.LANCZOS)
            pe, pm, ne, nm = embs[name]
            fr = lp(image=img, prompt_embeds=pe, prompt_attention_mask=pm, negative_prompt_embeds=ne, negative_prompt_attention_mask=nm,
                    width=W, height=H, num_frames=N, num_inference_steps=40, guidance_scale=3.0,
                    generator=torch.Generator("cuda").manual_seed(7)).frames[0]
            export_to_video(fr, f"{OUT}/{name}.mp4", fps=24)
            print("animated", name, round(time.time() - t0), "s", flush=True)
        except Exception as e:
            print("MOTION FAILED", name, repr(e)[:200], flush=True)
except Exception as e:
    print("MOTION STAGE FAILED", repr(e)[:300], flush=True)
print("all done", round((time.time() - t0) / 60, 1), "min")
'''


COZY_LOOK = "cozy storybook anime illustration, soft painterly shading"
COZY_NEG = ("lowres, bad anatomy, bad hands, extra fingers, missing fingers, text, watermark, logo, signature, "
            "blurry, jpeg artifacts, worst quality, low quality, nsfw, scary, horror, gore")
BASE_NEG = ("lowres, bad anatomy, bad hands, extra fingers, missing fingers, text, watermark, logo, signature, "
            "blurry, jpeg artifacts, worst quality, low quality, nsfw, gore, blood, nude")
WHO = re.compile(r"\b(1girl|1boy|2girls|2boys|3boys|1other|multiple (girls|boys|others)|no humans|solo|crowd|pov|6\+boys)\b")


def clean(p):
    p = p.replace(", vertical 9:16", "").replace("vertical 9:16", "")
    if WHO.search(p):  # new-style prompts name their subjects themselves
        return re.sub(r"\s+", " ", p).strip(" ,")
    tags = []
    if "9-year-old girl" in p: tags.append("1girl, child")
    if "fox" in p: tags.append("fox")
    if "grandfather" in p: tags.append("old man")
    if not tags and not any(w in p for w in ("crowd", "villagers", "woman", "baker")): tags.append("no humans, scenery")
    return re.sub(r"\s+", " ", ", ".join(tags) + ", " + p).strip(" ,")


def plan(videos):
    """Return [(image_name, prompt, seed, video_id, shot_index, part, negative)]"""
    out = []
    for v in videos:
        n = len(v["shots"]); reps = 3 if n < 3 else 1
        for si, s in enumerate(v["shots"]):
            for r in range(reps):
                look = v.get("look", COZY_LOOK)
                neg = s.get("neg") or v.get("neg") or (COZY_NEG if "look" not in v else BASE_NEG)
                pr = clean(s["prompt"])
                if v.get("model") == "3d":  # anime booru tags confuse the 3D model
                    pr = re.sub(r"\b(1girl|1boy|2girls|2boys|1other|solo|no humans|looking at viewer)\b,?\s*", "", pr)
                    pr = re.sub(r"^\s*((scenery|child|old man|fox)\s*,\s*)+", "", pr)  # auto-added booru tags mislead the 3D model
                out.append((f"{v['id']}_{si}_{r}", pr + ", " + look, 2000 + si * 10 + r, v["id"], si, r, neg))
    return out


MAX_CLIPS = int(os.environ.get("MAX_CLIPS", "0"))  # 0 = no motion stage (LTX on T4 produced mush; under test)
MOTION_BUDGET_MIN = int(os.environ.get("MOTION_BUDGET_MIN", "150"))


def motion_plan(vids, pl):
    """Pick which shots move: every video's opening shot first (the hook), then the other 'V' shots, round-robin."""
    by_vid = {}
    for n, p, sd, vid, si, r, _neg in pl:
        v = next(x for x in vids if x["id"] == vid)
        if r == 0 and v["shots"][si]["type"] == "V":
            by_vid.setdefault(vid, []).append((n, p))
    order, k = [], 0
    while len(order) < MAX_CLIPS and any(len(l) > k for l in by_vid.values()):
        for l in by_vid.values():
            if len(l) > k and len(order) < MAX_CLIPS:
                order.append(l[k])
        k += 1
    return order


FLIP_BUDGET_MIN = int(os.environ.get("FLIP_BUDGET_MIN", "150"))


def flip_plan(vids, pl):
    """New-style videos: every shot gets follow-up frames (shot "moves", default 2 subtle ones)."""
    out = []
    for n, p, sd, vid, si, r, neg in pl:
        v = next(x for x in vids if x["id"] == vid)
        if "look" in v and r == 0:
            out.append((n, p, sd, neg, v["shots"][si].get("moves", v.get("moves", ["", ""]))))
    return out


def prepare(jobs, kdir):
    vids = json.load(open(jobs)); os.makedirs(kdir, exist_ok=True)
    pl = plan(vids)
    is3d = {v["id"] for v in vids if v.get("model") == "3d"}
    jl = [(n, p, sd, neg) for n, p, sd, v, _s, _r, neg in pl if v not in is3d]
    j3 = [(n, p, sd, neg) for n, p, sd, v, _s, _r, neg in pl if v in is3d]
    mo = [(n, p) for n, p in motion_plan(vids, pl)]
    fl_all = flip_plan(vids, pl)
    fl = [f for f in fl_all if f[0].rsplit("_", 2)[0] not in is3d]
    f3 = [f for f in fl_all if f[0].rsplit("_", 2)[0] in is3d]
    open(os.path.join(kdir, "gen_day.py"), "w").write("JOBS = " + json.dumps(jl, ensure_ascii=False) + "\nMOTION = " +
        json.dumps(mo, ensure_ascii=False) + "\nFLIP = " + json.dumps(fl, ensure_ascii=False) +
        "\nJOBS3D = " + json.dumps(j3, ensure_ascii=False) + "\nFLIP3D = " + json.dumps(f3, ensure_ascii=False) +
        f"\nBUDGET_S = {MOTION_BUDGET_MIN * 60}\nFLIP_BUDGET_S = {FLIP_BUDGET_MIN * 60}\n" + GPU_TEMPLATE)
    print(sum(len(f[4]) for f in fl), "flipbook frames")
    print(len(mo), "shots to animate")
    json.dump({"id": f"{KUSER}/hollyhop-day", "title": "hollyhop-day", "code_file": "gen_day.py", "language": "python",
               "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
               "machine_shape": os.environ.get("KAGGLE_MACHINE", "NvidiaTeslaT4"), "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
              open(os.path.join(kdir, "kernel-metadata.json"), "w"))
    print(len(jl), "anime +", len(j3), "3D images for", len(vids), "videos")


HL = {"key", "keys", "brass", "gone", "thief", "stole", "ruined", "danger", "stopped", "watching", "who", "secret",
      "last", "finale", "glowed", "nobody", "two", "three", "dark", "snowman", "door", "free", "days", "please"}
ZOOMS = [(1.0, 1.18), (1.18, 1.0), (1.05, 1.22), (1.2, 1.04)]
END = {"free": [["FREE Christmas pack", 70, [255, 214, 64]], ["link in bio", 62, [255, 255, 255]]],
       "shop": [["The full Christmas pack", 66, [255, 214, 64]], ["link in bio", 62, [255, 255, 255]]]}


def wrap(t, n):
    lines, cur = [], ""
    for w in t.split():
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur] if cur else lines


def split_sentences(t, k):
    parts = [x.strip() for x in re.split(r"(?<=[.!?…])\s+", t) if x.strip()]
    if len(parts) < k:
        return parts + [""] * (k - len(parts))
    per = len(parts) / k
    return [" ".join(parts[int(i * per):int((i + 1) * per)]) for i in range(k)]


def _sharp(path, t):
    import subprocess, numpy as np
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-vf", "scale=256:448,format=gray",
                                   "-f", "rawvideo", "-"])
    a = np.frombuffer(raw, np.uint8).reshape(448, 256).astype(np.float32)
    return float(np.abs(np.diff(a, axis=0)).mean() + np.abs(np.diff(a, axis=1)).mean())


def clip_ok(path):
    """Reject clips that dissolve into noise/blur: detail at the end must stay close to the start."""
    if os.environ.get("USE_CLIPS") != "1":  # motion stays off until a clip set passes review
        return False
    try:
        first, mid, last = _sharp(path, 0.1), _sharp(path, 2.0), _sharp(path, 3.8)
        ok = min(mid, last) > 0.45 * first and max(mid, last) < 2.2 * first
        print("clip", os.path.basename(path), round(first, 1), round(mid, 1), round(last, 1), "OK" if ok else "REJECTED")
        return ok
    except Exception as e:
        print("clip check failed", path, e); return False


def spec_for(v, imgdir):
    shots, items = [], [x for x in plan([v])]
    reps = 3 if len(v["shots"]) < 3 else 1
    for idx, (name, prompt, _, _, si, r, _neg) in enumerate(items):
        nar = v["shots"][si]["narration"] or ""
        say = split_sentences(nar, reps)[r] if reps > 1 else nar
        low = prompt.lower() + " " + say.lower()
        sfx = ["whoosh@0"] if idx else []
        if "key" in low: sfx.append("sparkle@0.8")
        if "fox" in low and r == 0: sfx.append("bell@0.3")
        if any(w in low for w in ("glow", "light", "cheer", "burst")): sfx.append("glow@0.2")
        sh = {"img": f"{name}.png", "box": [384, 672, 768], "zoom": list(ZOOMS[idx % 4]), "pan": [0, 30 if idx % 2 else -30], "sfx": sfx}
        if os.path.exists(os.path.join(imgdir, f"{name}.mp4")) and clip_ok(os.path.join(imgdir, f"{name}.mp4")):
            sh["clip"] = f"{name}.mp4"; sh["zoom"] = [1.0, 1.06]; sh["pan"] = [0, 0]
        seq = [f"{name}.png"] + [f"{name}_f{k}.png" for k in range(1, 9) if os.path.exists(os.path.join(imgdir, f"{name}_f{k}.png"))]
        if len(seq) > 1 and "clip" not in sh:
            sh["seq"] = seq
        if say:
            sh["say"] = say
        else:
            sh["dur"] = 2.6
        if any(w in low for w in ("night", "dark", "silhouette", "watching")): sh["light"] = 0.8
        src = v["shots"][si]
        if "sfx" in src and r == 0: sh["sfx"] = sh.get("sfx", []) + list(src["sfx"])
        for k in ("light", "tint", "flash", "shake", "warm", "beat", "zoom"):
            if k in src: sh[k] = src[k]
        shots.append(sh)
    if v["title"].lower().startswith(("ep ", "ep")) and "finale" not in v["title"].lower():
        shots[-1].setdefault("sfx", []).append("sting@1.0")
    shots[-1].setdefault("sfx", [])
    m = re.match(r"Ep (\d+)", v["title"])
    if v.get("question"):
        card = [[ln, 70, [255, 255, 255]] for ln in wrap(v["question"], 24)] + [[v.get("card_sub", "Comment below"), 54, [255, 255, 255]]]
    else:
        card = ([[f"Episode {int(m.group(1)) + 1}", 96, [255, 214, 64]], ["tomorrow", 80, [255, 255, 255]]] if m and "FINALE" not in v["title"] else []) \
            + END.get(v.get("cta"), END["free"])
    last = shots[-1]
    shots.append({"img": last["img"], "box": [384, 672, 768], "zoom": [1.2, 1.25], "light": 0.55, "dur": 3.6 if v.get("question") else 3.0, "card": card})
    for s in shots:
        s["sfx"] = s.get("sfx", [])
    spec = {"art_dir": imgdir, "voice": v.get("voice", "bf_emma"), "hook": v["hook"], "hook_secs": 2.6,
            "hl": [] if "look" in v else sorted(HL), "shots": shots}
    mdir = os.environ.get("MUSIC_DIR", os.path.join(os.path.dirname(HERE), "assets", "music"))
    t, f = v["title"].lower(), v.get("format", "").lower()
    pick = v.get("music") or ("joyful_payoff" if "finale" in t else "tension_build" if t.startswith("ep") and int(re.sub(r"\D", "", t[:5]) or 0) % 2 else
            "mystery_musicbox" if t.startswith("ep") else "countdown_pop" if "countdown" in f or "days" in t else
            "funny_bramble" if "bramble" in t else "craft_time" if "otto" in f or "craft" in f or "fold" in t else "cozy_village")
    for ext in (".mp3", ".ogg", ".wav"):
        if os.path.exists(os.path.join(mdir, pick + ext)):
            spec["music_file"] = os.path.join(mdir, pick + ext); spec["music_start"] = 2; break
    return spec


def resound(jobs, video_dir, dist):
    """Rebuild only the sound of already-rendered videos (pictures untouched), e.g. after a mix change."""
    sys.path.insert(0, HERE)
    import stillshort
    os.makedirs(dist, exist_ok=True)
    for v in json.load(open(jobs)):
        src = os.path.join(video_dir, f"{v['id']}.mp4")
        if not os.path.exists(src):
            print("missing", src); continue
        try:
            stillshort.render(spec_for(v, video_dir), os.path.join(dist, f"{v['id']}.mp4"), video_in=src)
        except Exception as e:
            print("FAILED", v["id"], repr(e))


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
    if len(sys.argv) > 2 and sys.argv[2].endswith(".json") and os.path.exists(sys.argv[2]):
        _all = json.load(open(sys.argv[2]))
        _drawn = [v for v in _all if v.get("shots")]  # ornament loops / picture posts are made elsewhere
        if len(_drawn) != len(_all):
            print("dayart: skipping", [v["id"] for v in _all if not v.get("shots")])
            json.dump(_drawn, open(sys.argv[2], "w"), ensure_ascii=False)
    if cmd == "prepare":
        prepare(sys.argv[2], sys.argv[3])
    elif cmd == "render":
        render(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "resound":
        resound(sys.argv[2], sys.argv[3], sys.argv[4])
