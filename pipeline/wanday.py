"""Real motion for a day's videos with Wan2.1-T2V-1.3B (proven on T4: good anime motion, no melting).

Both T4 GPUs run their own Wan copy in parallel, so N clips take about N/2 x (minutes per clip).
Clips are named like dayart's images (<video>_<shot>_0.mp4) so the renderer plays them in place of stills.

  python wanday.py prepare jobs.json kdir   -> kdir/gen_wan.py + kernel-metadata.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dayart  # noqa: E402

KUSER = os.environ.get("KAGGLE_USERNAME", "mehnapoelionfuh")
MAX = int(os.environ.get("WAN_CLIPS", "12"))
STEPS = int(os.environ.get("WAN_STEPS", "22"))
BUDGET_MIN = int(os.environ.get("WAN_BUDGET_MIN", "200"))

GPU = r'''
import os, sys, time, threading, traceback, gc, subprocess, torch
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate", "ftfy", "imageio", "imageio-ffmpeg"], check=False)
from diffusers import WanPipeline
from diffusers.utils import export_to_video
OUT = "/kaggle/working/day"; os.makedirs(OUT, exist_ok=True)
STYLE = "2D anime animation, cozy christmas storybook, soft painterly shading, warm golden light, gentle natural motion"
NEG = ("blurry, distorted, deformed hands, extra fingers, low quality, text, watermark, logo, scary, horror, static, still image, "
       "worst quality, jpeg artifacts, morphing, flicker")
T0 = time.time()

def load(dev):
    pipe = WanPipeline.from_pretrained("Wan-AI/Wan2.1-T2V-1.3B-Diffusers", torch_dtype=torch.float16, low_cpu_mem_usage=False)
    pipe.vae.to(torch.float32)
    te = pipe.text_encoder.to(dev, torch.bfloat16)  # fp16 T5 overflows -> black frames
    pipe.text_encoder = None
    pipe.to(dev); pipe.vae.enable_tiling()
    return pipe, te

def worker(dev, pipe, te, items):
    for name, prompt in items:
        if time.time() - T0 > BUDGET_S:
            print("budget reached", dev, flush=True); break
        try:
            with torch.no_grad():
                pipe.text_encoder = te
                pe, ne = pipe.encode_prompt(prompt=f"{prompt}, {STYLE}", negative_prompt=NEG, do_classifier_free_guidance=True, device=dev)[:2]
                pipe.text_encoder = None
            fr = pipe(prompt_embeds=pe.half(), negative_prompt_embeds=ne.half(), height=832, width=480, num_frames=81,
                      num_inference_steps=STEPS, guidance_scale=5.0, generator=torch.Generator(dev).manual_seed(11)).frames[0]
            export_to_video(fr, f"{OUT}/{name}.mp4", fps=16)
            print("animated", name, dev, round((time.time() - T0) / 60, 1), "min", flush=True)
        except Exception:
            traceback.print_exc()
        gc.collect(); torch.cuda.empty_cache()

n = torch.cuda.device_count(); print("GPUs:", n, flush=True)
devs = [f"cuda:{i}" for i in range(max(1, n))]
loaded = []
for d in devs:  # load one after the other in the main thread (parallel loading hit 'meta' device errors)
    try:
        loaded.append((d,) + load(d)); print("loaded on", d, round((time.time() - T0) / 60, 1), "min", flush=True)
    except Exception:
        traceback.print_exc()
ths = [threading.Thread(target=worker, args=(d, p, te, CLIPS[i::len(loaded)])) for i, (d, p, te) in enumerate(loaded)]
[t.start() for t in ths]; [t.join() for t in ths]
print("all done", round((time.time() - T0) / 60, 1), "min")
'''


def prepare(jobs, kdir):
    vids = json.load(open(jobs)); os.makedirs(kdir, exist_ok=True)
    pl = dayart.plan(vids)
    old = os.environ.get("MAX_CLIPS"); os.environ["MAX_CLIPS"] = str(MAX)
    dayart.MAX_CLIPS = MAX
    clips = dayart.motion_plan(vids, pl)
    if old is None: os.environ.pop("MAX_CLIPS", None)
    open(os.path.join(kdir, "gen_wan.py"), "w").write(
        "CLIPS = " + json.dumps(clips, ensure_ascii=False) + f"\nSTEPS = {STEPS}\nBUDGET_S = {BUDGET_MIN * 60}\n" + GPU)
    json.dump({"id": f"{KUSER}/hollyhop-wan", "title": "hollyhop-wan", "code_file": "gen_wan.py", "language": "python",
               "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
               "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
              open(os.path.join(kdir, "kernel-metadata.json"), "w"))
    print(len(clips), "clips:", [c[0] for c in clips])


if __name__ == "__main__":
    prepare(sys.argv[2], sys.argv[3])
