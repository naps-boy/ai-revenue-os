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

LINEART = "full body, monochrome, lineart, black and white, clean thick outlines, coloring book page, white background, no shading"

# v2: Family Activity Pack fast-follow — the 10 remaining character colouring pages
# + 6 wall-art prints flagged in build_family_pack.py's v1 scope note. Only the
# still-missing assets are listed here (the 8 from v1 already exist in the
# art-v1 release), so this job doesn't re-spend GPU time on those.
ASSETS = [  # name, prompt, (w, h), count
    # -- colouring pages (10) --
    ("coloring_mira_snowman", f"{MIRA}, building a snowman, patting snow into place, laughing, {LINEART}", (832, 1216), 2),
    ("coloring_mira_sled", f"{MIRA}, sledding down a snowy hill, arms up, laughing, {LINEART}", (832, 1216), 2),
    ("coloring_bramble_nap", f"{BRAMBLE}, curled up asleep in front of a fireplace, cozy, {LINEART}", (832, 1216), 2),
    ("coloring_bramble_chase", f"{BRAMBLE}, mid-leap chasing a single snowflake, playful, {LINEART}", (832, 1216), 2),
    ("coloring_otto_workshop", f"{OTTO}, fixing a large cuckoo clock with a tiny screwdriver, workshop full of gears, {LINEART}", (832, 1216), 2),
    ("coloring_otto_baking", f"{OTTO}, pulling a tray of gingerbread men out of an oven with mitts, {LINEART}", (832, 1216), 2),
    ("coloring_trio_carol", f"1girl and a small fox and an old man, {MIRA}, small fox with pom-pom hat beside her, white-bearded grandfather behind, all singing carols outside a door holding a lantern, {LINEART}", (832, 1216), 2),
    ("coloring_village_square", "snowy village square, giant christmas tree with a star on top, clock tower, no humans, scenery, " + LINEART, (832, 1216), 2),
    ("coloring_market", "a snowy christmas market stall with hanging ornaments and a striped awning, no humans, scenery, " + LINEART, (832, 1216), 2),
    ("coloring_sleigh", "santa's sleigh and reindeer flying over snowy village rooftops under a full moon, no humans, scenery, " + LINEART, (832, 1216), 2),
    # -- bonus wall-art prints (6), full colour, frameable --
    ("wallart_village_night", f"snowy village street at night from a different angle, warm shopfront windows, string lights, falling snow, scenery, no humans, {STYLE}", (832, 1216), 2),
    ("wallart_workshop", f"{OTTO}, cozy cluttered clock workshop interior, warm lamp light, shelves of gears and tiny clocks, {STYLE}", (832, 1216), 2),
    ("wallart_treelighting", f"1girl and a small fox, {MIRA}, small orange fox with blue pom-pom hat beside her, looking up in wonder as the giant village christmas tree lights up, {STYLE}", (832, 1216), 2),
    ("wallart_sleigh_flight", f"santa's sleigh and reindeer silhouetted flying over snowy rooftops under a full moon, scenery, no humans, {STYLE}", (832, 1216), 2),
    ("wallart_window", "a snow-dusted cottage window seen from outside at night, a single candle glowing on the sill, snow falling, scenery, no humans, " + STYLE, (832, 1216), 2),
    ("wallart_breakfast", "a cozy christmas-morning breakfast table by a frosted window, warm light, mugs of cocoa, scenery, no humans, " + STYLE, (832, 1216), 2),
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
