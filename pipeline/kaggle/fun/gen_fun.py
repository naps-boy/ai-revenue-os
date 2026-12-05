# Controlled test: Wan2.1-Fun-1.3B-InP image-to-video on 2 of OUR pictures, on a Kaggle T4.
# Question it answers: can we animate our own anime art (style stays ours), how long per clip, do faces hold?
# Uses the loading recipe proven on Dec 7 (fp16 transformer, fp32 VAE, bf16 T5 used once then dropped).
import os, subprocess, sys, time, glob, gc, json, traceback
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate", "ftfy",
                "imageio", "imageio-ffmpeg", "sentencepiece"], check=False)
import torch
from PIL import Image
from diffusers import WanImageToVideoPipeline
from diffusers.utils import export_to_video

REPO = "weizhou03/Wan2.1-Fun-1.3B-InP-Diffusers"
OUT = "/kaggle/working/fun"; os.makedirs(OUT, exist_ok=True)
W, H, FRAMES, STEPS, FPS = 480, 832, 49, 25, 16
STYLE = "anime illustration, soft cinematic light, gentle natural motion"
NEG = ("blurry, distorted face, deformed, melting, extra limbs, morphing, flicker, low quality, static, "
       "text, watermark, 3d render")
CLIPS = [
    ("mira_look", "mira_portrait_2.png",
     "the girl slowly looks up with wide worried eyes, her hair moves in the wind, snowflakes fall, lanterns flicker"),
    ("bramble_ears", "bramble_portrait_2.png",
     "the small fox tilts its head curiously and twitches its ears, the little bell swings, snow drifting"),
]
res = {"repo": REPO, "size": [W, H], "frames": FRAMES, "steps": STEPS, "clips": {}}


def fit(img):
    """centre-crop to the target aspect, then resize to 480x832"""
    img = img.convert("RGB"); w, h = img.size; tr = W / H
    if w / h > tr:
        nw = int(h * tr); img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / tr); img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return img.resize((W, H), Image.LANCZOS)


t0 = time.time()
try:
    pipe = WanImageToVideoPipeline.from_pretrained(REPO, torch_dtype=torch.float16)
    pipe.vae.to(torch.float32)
    pipe.text_encoder.to("cuda", torch.bfloat16)
    embs = {}
    with torch.no_grad():
        for name, _, prompt in CLIPS:
            pe, ne = pipe.encode_prompt(prompt=f"{prompt}, {STYLE}", negative_prompt=NEG,
                                        do_classifier_free_guidance=True, device="cuda")
            embs[name] = (pe.half(), ne.half())
    pipe.text_encoder.to("cpu"); pipe.text_encoder = None; gc.collect(); torch.cuda.empty_cache()
    pipe.to("cuda"); pipe.vae.to(torch.float32); pipe.vae.enable_tiling()
    res["load_s"] = round(time.time() - t0)
    print("loaded in", res["load_s"], "s", flush=True)
except Exception:
    res["load_error"] = traceback.format_exc()[-3000:]; print(res["load_error"], flush=True)
    json.dump(res, open(f"{OUT}/results.json", "w"), indent=2); raise SystemExit(0)

for name, img, prompt in CLIPS:
    r = {}
    try:
        src = glob.glob(f"/kaggle/input/**/{img}", recursive=True)[0]
        image = fit(Image.open(src)); image.save(f"{OUT}/{name}_input.png")
        t = time.time()
        pe, ne = embs[name]
        with torch.no_grad():
            frames = pipe(image=image, prompt_embeds=pe, negative_prompt_embeds=ne, height=H, width=W,
                          num_frames=FRAMES, num_inference_steps=STEPS, guidance_scale=5.0,
                          generator=torch.Generator("cuda").manual_seed(11)).frames[0]
        export_to_video(frames, f"{OUT}/{name}.mp4", fps=FPS)
        r["seconds"] = round(time.time() - t); r["ok"] = True
        r["peak_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 1)
    except Exception:
        r["ok"] = False; r["error"] = traceback.format_exc()[-3000:]
    res["clips"][name] = r; print(name, r, flush=True)
    json.dump(res, open(f"{OUT}/results.json", "w"), indent=2)
    gc.collect(); torch.cuda.empty_cache()

res["total_s"] = round(time.time() - t0)
json.dump(res, open(f"{OUT}/results.json", "w"), indent=2)
print(json.dumps(res, indent=2))
