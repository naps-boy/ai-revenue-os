"""Backup art maker for days when the Kaggle GPU queue is stuck: draws every shot of jobs.json on the
GitHub runner's CPU with a fast LCM model (SimianLuo/LCM_Dreamshaper_v7, openrail licence).
Lower detail than the Kaggle SDXL run and no flipbook frames (the renderer then uses camera moves).

  python pipeline/cpu_art.py jobs.json raw/day
"""
import json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dayart  # noqa: E402
import torch  # noqa: E402
from diffusers import DiffusionPipeline  # noqa: E402
from PIL import Image  # noqa: E402

STYLE_3D = "pixar 3d animation still, disney pixar movie character, 3d cartoon render, blender, octane render, stylized cute proportions, smooth shading"
STYLE_2D = "storybook anime illustration, soft painterly lighting"


def main(jobs, out):
    os.makedirs(out, exist_ok=True)
    vids = json.load(open(jobs))
    torch.set_num_threads(os.cpu_count() or 4)
    pipe = DiffusionPipeline.from_pretrained(os.environ.get("LCM_PATH", "SimianLuo/LCM_Dreamshaper_v7"), torch_dtype=torch.float32, safety_checker=None, requires_safety_checker=False)
    pipe.to("cpu"); pipe.set_progress_bar_config(disable=True)
    t0 = time.time()
    for name, prompt, seed, vid, _si, _r, _neg in dayart.plan(vids):
        v = next(x for x in vids if x["id"] == vid)
        style = STYLE_3D if v.get("model") == "3d" else STYLE_2D
        p = f"{style}, {prompt}"  # style first: SD1.5 only reads the first 77 tokens
        img = pipe(p, num_inference_steps=6, guidance_scale=8.0, width=512, height=896,
                   generator=torch.Generator("cpu").manual_seed(seed)).images[0]
        img.resize((768, 1344), Image.LANCZOS).save(os.path.join(out, f"{name}.png"))
        print("saved", name, round(time.time() - t0), "s", flush=True)
    print("cpu art done", round((time.time() - t0) / 60, 1), "min")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
