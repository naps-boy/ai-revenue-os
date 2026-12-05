"""Kaggle GPU job: turn today's shot list into raw clips and stills.

Runs inside a Kaggle notebook (GPU T4 x2, Internet ON). It is pushed and started
automatically by .github/workflows/daily.yml through the Kaggle API.

Input : /kaggle/input/hollyhop-jobs/jobs.json  (a Kaggle dataset the workflow updates)
        or JOBS_URL env (raw JSON URL) as a fallback.
Output: /kaggle/working/out/<video_id>/shot_<n>.mp4 | .png  and manifest.json

Both GPUs are used in parallel: GPU0 makes video clips, GPU1 makes still images.
The video model is chosen by VIDEO_MODEL below after the benchmark.
"""
import json, os, sys, time, gc, threading, traceback
import torch

# Benchmark (T4, 2026-12-05): Wan2.1-1.3B fp16 = 37.9 min per 5 s clip, good anime quality;
# LTX-Video fp16 = 1.9 min per 4 s clip, weaker quality. Next: test a Wan step-distill LoRA (4-8 steps).
VIDEO_MODEL = os.environ.get("VIDEO_MODEL", "Wan-AI/Wan2.1-T2V-1.3B-Diffusers")
IMAGE_MODEL = os.environ.get("IMAGE_MODEL", "cagliostrolab/animagine-xl-4.0")  # SDXL, fits a T4 in fp16
W, H = 480, 832            # generated size; assembly upscales to 1080x1920
FRAMES, FPS, STEPS, GS = 81, 16, 30, 5.0
OUT = "/kaggle/working/out"
TIME_BUDGET_S = float(os.environ.get("TIME_BUDGET_S", 4.5 * 3600))  # stop before quota waste
T0 = time.time()


def load_jobs():
    p = "/kaggle/input/hollyhop-jobs/jobs.json"
    if os.path.exists(p):
        return json.load(open(p))
    import urllib.request
    return json.load(urllib.request.urlopen(os.environ["JOBS_URL"]))


def out_path(vid, n, ext):
    d = os.path.join(OUT, vid); os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"shot_{n:02d}.{ext}")


def video_worker(shots, manifest):
    from diffusers import WanPipeline
    from diffusers.utils import export_to_video
    dev = "cuda:0"
    pipe = WanPipeline.from_pretrained(VIDEO_MODEL, torch_dtype=torch.float16)
    pipe.vae.to(torch.float32)
    te = pipe.text_encoder.to(dev, torch.bfloat16)  # fp16 T5 overflows -> black frames
    pipe.text_encoder = None
    pipe.to(dev); pipe.vae.enable_tiling()
    for vid, n, s in shots:
        if time.time() - T0 > TIME_BUDGET_S:
            print("time budget reached; stopping video"); break
        try:
            with torch.no_grad():
                pipe.text_encoder = te
                pe, ne = pipe.encode_prompt(prompt=s["prompt"], negative_prompt=s["negative"],
                                            do_classifier_free_guidance=True, device=dev)[:2]
                pipe.text_encoder = None
            frames = pipe(prompt_embeds=pe.half(), negative_prompt_embeds=ne.half(), height=H, width=W,
                          num_frames=FRAMES, num_inference_steps=STEPS, guidance_scale=GS).frames[0]
            path = out_path(vid, n, "mp4"); export_to_video(frames, path, fps=FPS)
            manifest.append({"video_id": vid, "shot": n, "type": "V", "file": path})
            print("ok", vid, n, round((time.time() - T0) / 60, 1), "min", flush=True)
        except Exception:
            traceback.print_exc()


def image_worker(shots, manifest):
    from diffusers import StableDiffusionXLPipeline, AutoencoderKL
    dev = "cuda:1" if torch.cuda.device_count() > 1 else "cuda:0"
    vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
    pipe = StableDiffusionXLPipeline.from_pretrained(IMAGE_MODEL, vae=vae, torch_dtype=torch.float16).to(dev)
    for vid, n, s in shots:
        if time.time() - T0 > TIME_BUDGET_S:
            break
        try:
            img = pipe(s["prompt"], negative_prompt=s["negative"], height=1344, width=768, num_inference_steps=28, guidance_scale=5.0).images[0]
            path = out_path(vid, n, "png"); img.save(path)
            manifest.append({"video_id": vid, "shot": n, "type": "I", "file": path})
            print("ok img", vid, n, flush=True)
        except Exception:
            traceback.print_exc()


def main():
    jobs = load_jobs()
    vshots = [(v["id"], i, s) for v in jobs for i, s in enumerate(v["shots"], 1) if s["type"] == "V"]
    ishots = [(v["id"], i, s) for v in jobs for i, s in enumerate(v["shots"], 1) if s["type"] == "I"]
    manifest = []
    tv = threading.Thread(target=video_worker, args=(vshots, manifest))
    ti = threading.Thread(target=image_worker, args=(ishots, manifest))
    tv.start(); ti.start(); tv.join(); ti.join()
    json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w"), indent=2)
    print(f"done: {len(manifest)} files in {round((time.time()-T0)/60,1)} min")


if __name__ == "__main__" or "get_ipython" in globals():
    os.makedirs(OUT, exist_ok=True)
    main()
