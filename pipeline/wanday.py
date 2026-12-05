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

def prepare_gpu(dev, items):
    """Proven benchmark path: load -> T5 in bf16 on GPU -> encode every prompt -> drop T5 -> move the rest to GPU."""
    pipe = WanPipeline.from_pretrained("Wan-AI/Wan2.1-T2V-1.3B-Diffusers", torch_dtype=torch.float16)
    pipe.vae.to(torch.float32)
    pipe.text_encoder.to(dev, torch.bfloat16)  # fp16 T5 overflows -> black frames
    embs = {}
    with torch.no_grad():
        for name, prompt in items:
            pe, ne = pipe.encode_prompt(prompt=f"{prompt}, {STYLE}", negative_prompt=NEG, do_classifier_free_guidance=True, device=dev)[:2]
            embs[name] = (pe.half(), ne.half())
    pipe.text_encoder.to("cpu"); pipe.text_encoder = None; gc.collect(); torch.cuda.empty_cache()
    pipe.to(dev); pipe.vae.enable_tiling()
    return pipe, embs

def worker(dev, pipe, embs, items):
    for name, _ in items:
        if time.time() - T0 > BUDGET_S:
            print("budget reached", dev, flush=True); break
        try:
            pe, ne = embs[name]
            fr = pipe(prompt_embeds=pe, negative_prompt_embeds=ne, height=832, width=480, num_frames=81,
                      num_inference_steps=STEPS, guidance_scale=5.0, generator=torch.Generator(dev).manual_seed(11)).frames[0]
            export_to_video(fr, f"{OUT}/{name}.mp4", fps=16)
            print("animated", name, dev, round((time.time() - T0) / 60, 1), "min", flush=True)
        except Exception:
            traceback.print_exc()
        gc.collect(); torch.cuda.empty_cache()

n = torch.cuda.device_count(); print("GPUs:", n, flush=True)
devs = [f"cuda:{i}" for i in range(max(1, n))]
ready = []
for i, d in enumerate(devs):  # sequential, main thread
    items = CLIPS[i::len(devs)]
    try:
        p, e = prepare_gpu(d, items); ready.append((d, p, e, items))
        print("loaded on", d, round((time.time() - T0) / 60, 1), "min", flush=True)
    except Exception:
        traceback.print_exc()
ths = [threading.Thread(target=worker, args=(d, p, e, it)) for d, p, e, it in ready]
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
