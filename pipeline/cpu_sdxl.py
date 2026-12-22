"""Story/Santa scene art WITHOUT Kaggle: SDXL (Juggernaut XL v9, 3D look) + LCM-LoRA, 4-6 steps, on the
GitHub runner's CPU. Run by dayart.render in its own venv (torch/diffusers must not touch the main env's numpy).

  python cpu_sdxl.py jobs.json raw/day

Writes <video>_<shot>_<rep>.png (same names as the Kaggle job) for every shot image that is missing.
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import torch  # noqa: E402
from diffusers import StableDiffusionXLPipeline, LCMScheduler  # noqa: E402

import dayart  # noqa: E402  (plan() only: pure python)

STEPS = int(os.environ.get("CPU_SDXL_STEPS", "5"))
W, H = int(os.environ.get("CPU_SDXL_W", "640")), int(os.environ.get("CPU_SDXL_H", "1120"))
try:
    _cpu = open("/proc/cpuinfo").read()
except OSError:
    _cpu = ""
_model = next((l.split(":", 1)[1].strip() for l in _cpu.splitlines() if l.startswith("model name")), "?")
# bf16 is only fast on CPUs that have it in hardware; on others (some runners are AMD EPYC without it) one image
# never finished in 95 min on Dec 21/22. Those get fp32 (about 10 GB RAM, fits the runner's 16 GB).
_auto = "bf16" if ("avx512_bf16" in _cpu or "amx_bf16" in _cpu) else "fp32"
DTYPE_NAME = os.environ.get("CPU_SDXL_DTYPE", _auto)
DTYPE = {"bf16": torch.bfloat16, "fp32": torch.float32}[DTYPE_NAME]
print(f"cpu_sdxl: {_model}, {os.cpu_count()} cores -> {DTYPE_NAME}", flush=True)


def main(jobs, out):
    os.makedirs(out, exist_ok=True)
    vids = [v for v in json.load(open(jobs)) if v.get("shots")]
    todo = [p for p in dayart.plan(vids) if not os.path.exists(os.path.join(out, f"{p[0]}.png"))]
    if not todo:
        print("cpu_sdxl: nothing to draw"); return
    torch.set_num_threads(os.cpu_count() or 4)
    t0 = time.time()
    pipe = StableDiffusionXLPipeline.from_pretrained("RunDiffusion/Juggernaut-XL-v9", torch_dtype=DTYPE, variant="fp16")
    pipe.load_lora_weights("latent-consistency/lcm-lora-sdxl")
    pipe.fuse_lora()
    pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
    pipe.set_progress_bar_config(disable=True)
    print("cpu_sdxl: model ready", round(time.time() - t0), "s;", len(todo), "images", flush=True)
    for name, prompt, seed, vid, si, r, neg in todo:
        img = pipe(prompt, negative_prompt=neg, width=W, height=H, num_inference_steps=STEPS, guidance_scale=1.5,
                   generator=torch.Generator("cpu").manual_seed(seed)).images[0]
        img.save(os.path.join(out, f"{name}.png"))
        print("cpu_sdxl: saved", name, round(time.time() - t0), "s", flush=True)
    print("cpu_sdxl: done", round((time.time() - t0) / 60, 1), "min")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
