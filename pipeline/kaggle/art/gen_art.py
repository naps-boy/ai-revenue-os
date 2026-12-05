"""Kaggle GPU job: brand art for Hollyhop Village (Animagine XL 4.0, SDXL, fits a T4 in fp16).
Makes several candidates per asset so the owner can pick the best.
Output: /kaggle/working/art/<asset>_<n>.png
"""
import os, subprocess, sys, time, torch
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate"], check=False)
from diffusers import StableDiffusionXLPipeline, AutoencoderKL, EulerAncestralDiscreteScheduler

OUT = "/kaggle/working/art"; os.makedirs(OUT, exist_ok=True)
QUAL = "masterpiece, high score, great score, absurdres"
STYLE = "cozy storybook anime illustration, soft painterly shading, warm golden light, blue evening snow, wholesome"
NEG = ("lowres, bad anatomy, bad hands, extra fingers, missing fingers, text, watermark, logo, signature, "
       "blurry, jpeg artifacts, worst quality, low quality, nsfw, scary, horror")
MIRA = "1girl, solo, 9 years old child, short dark brown bob hair, brown skin, amber eyes, red knitted scarf with white stripe, mustard yellow duffle coat, green mittens"
BRAMBLE = "small fluffy orange and cream fox, one floppy ear, tiny blue knitted pom-pom hat, small bell on red ribbon, no humans"
OTTO = "1boy, old man, tall thin grandfather, white curly beard, round brass glasses, brown wool waistcoat, rolled sleeves, pencil behind ear"

ASSETS = [  # name, prompt, (w, h), count
    ("mira_portrait", f"{MIRA}, smiling, looking at viewer, upper body, snowy village street background, lanterns, {STYLE}", (1024, 1024), 4),
    ("bramble_portrait", f"{BRAMBLE}, sitting in snow, curious face, looking at viewer, {STYLE}", (1024, 1024), 4),
    ("otto_portrait", f"{OTTO}, kind smile, holding a tiny brass key, cozy clock workshop background, {STYLE}", (1024, 1024), 4),
    ("avatar_trio", f"1girl and a small fox and an old man, {MIRA}, small orange fox with blue pom-pom hat beside her, white-bearded grandfather with brass glasses behind, all smiling, close together, simple warm background, {STYLE}", (1024, 1024), 4),
    ("cover_village", f"snowy fairytale village street at blue hour, clock tower, giant christmas tree with glowing star in the square, bakery with striped awning, round green door, warm windows, lanterns on strings, a girl in red scarf and a small fox walking, scenery, {STYLE}", (832, 1216), 4),
    ("banner_village", f"wide panorama of a tiny snowy village at night, clock tower, christmas tree with golden star, warm windows, falling snow, scenery, no humans, {STYLE}", (1536, 640), 3),
    ("coloring_mira", f"{MIRA}, hanging a star on a christmas tree, full body, monochrome, lineart, black and white, clean thick outlines, coloring book page, white background, no shading", (832, 1216), 3),
    ("coloring_bramble", f"{BRAMBLE}, stuck in a cookie jar, funny, full body, monochrome, lineart, black and white, clean thick outlines, coloring book page, white background, no shading", (832, 1216), 3),
]

vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
pipe = StableDiffusionXLPipeline.from_pretrained("cagliostrolab/animagine-xl-4.0", vae=vae, torch_dtype=torch.float16).to("cuda:0")
pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
t0 = time.time()
for name, prompt, (w, h), n in ASSETS:
    for i in range(n):
        g = torch.Generator("cuda").manual_seed(1000 + i)
        img = pipe(f"{prompt}, {QUAL}", negative_prompt=NEG, width=w, height=h,
                   num_inference_steps=28, guidance_scale=5.0, generator=g).images[0]
        img.save(f"{OUT}/{name}_{i+1}.png")
        print("saved", name, i + 1, round(time.time() - t0), "s", flush=True)
print("done in", round((time.time() - t0) / 60, 1), "min")
