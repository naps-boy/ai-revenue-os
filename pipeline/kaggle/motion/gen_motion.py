"""Kaggle GPU: bring our still art to life with LTX-Video image-to-video (real motion test)."""
import os, subprocess, sys, time, glob, torch
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate", "imageio", "imageio-ffmpeg", "sentencepiece"], check=False)
from PIL import Image
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video
IN = None; OUT = "/kaggle/working/motion"; os.makedirs(OUT, exist_ok=True)
W, H, N = 512, 896, 97
STYLE = "2D anime illustration, cozy christmas storybook, soft painterly, smooth natural motion"
NEG = "worst quality, inconsistent motion, blurry, jittery, distorted, deformed face, morphing, text, watermark"
CLIPS = [  # name, image, crop box (cx, cy, width in source px), motion prompt
 ("mira_look", "mira_portrait_2.png", (512, 430, 600), "the girl slowly looks up with wide worried eyes, her short hair moves in the wind, snowflakes fall, lanterns flicker, slow camera push in"),
 ("mira_smile", "mira_portrait_3.png", (597, 440, 600), "the girl turns her head toward the camera and smiles, red scarf blowing gently, snow falling"),
 ("bramble_ears", "bramble_portrait_2.png", (536, 470, 600), "the small fox tilts its head curiously and twitches its ears, the little bell on its ribbon swings, snow drifting"),
 ("otto_key", "otto_portrait_3.png", (265, 600, 330), "an old hand slowly raises a brass key into the sunlight, golden dust particles float in the air, slow push in"),
 ("village_tree", "cover_village_1.png", (509, 560, 700), "snow falls gently over the village, christmas tree lights twinkle and sparkle, the girl walks slowly, slow camera tilt up"),
 ("clock_tower", "cover_village_2.png", (400, 480, 420), "snow falls, warm window lights flicker, slow camera push toward the clock tower at dusk"),
]
def crop(path, box):
    im = Image.open(path).convert("RGB"); cx, cy, w = box; h = w * H / W
    x0 = max(0, min(cx - w / 2, im.width - w)); y0 = max(0, min(cy - h / 2, im.height - h))
    if h > im.height: h = im.height; w = h * W / H; x0 = max(0, min(cx - w / 2, im.width - w)); y0 = 0
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS)
pipe = LTXImageToVideoPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=torch.float16)
# encode prompts on CPU in fp32 (T5 overflows in fp16), then free the text encoder
pipe.text_encoder.to("cpu", torch.float32)
embs = {}
with torch.no_grad():
    for name, _, _, prompt in CLIPS:
        pe, pm, ne, nm = pipe.encode_prompt(prompt=f"{prompt}, {STYLE}", negative_prompt=NEG, do_classifier_free_guidance=True,
                                            device="cpu", dtype=torch.float32, max_sequence_length=128)
        embs[name] = [t.to("cuda", torch.float16) if t.is_floating_point() else t.to("cuda") for t in (pe, pm, ne, nm)]
pipe.text_encoder = None; import gc; gc.collect()
pipe.transformer.to("cuda"); pipe.vae.to("cuda", torch.float16); pipe.vae.enable_tiling()
t0 = time.time()
for name, img, box, _ in CLIPS:
    pe, pm, ne, nm = embs[name]
    try:
        src = (glob.glob(f"/kaggle/input/**/{img}", recursive=True) or [None])[0]; print("input", src, flush=True)
        frames = pipe(image=crop(src, box), prompt_embeds=pe, prompt_attention_mask=pm,
                      negative_prompt_embeds=ne, negative_prompt_attention_mask=nm, width=W, height=H, num_frames=N,
                      num_inference_steps=40, guidance_scale=3.0, generator=torch.Generator("cuda").manual_seed(7)).frames[0]
        export_to_video(frames, f"{OUT}/{name}.mp4", fps=24)
        print("saved", name, round(time.time() - t0), "s", flush=True)
    except Exception as e:
        print("FAILED", name, repr(e)[:300], flush=True)
print("done", round((time.time() - t0) / 60, 1), "min")
