"""Kaggle GPU: find LTX-Video image-to-video settings that don't dissolve into noise on a T4.
Variants: A = 0.9.0 fp16 short (49 frames), B = 0.9.0 bf16, C = 0.9.1 bf16 + decode_timestep/noise."""
import os, subprocess, sys, time, glob, gc, torch
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate", "imageio", "imageio-ffmpeg", "sentencepiece"], check=False)
from PIL import Image
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video
OUT = "/kaggle/working/motion"; os.makedirs(OUT, exist_ok=True)
W, H = 512, 768
STYLE = "2D anime illustration, cozy christmas storybook, smooth natural motion"
NEG = "worst quality, inconsistent motion, blurry, jittery, distorted, deformed face, morphing, text, watermark"
CLIPS = [("mira_look", "mira_portrait_2.png", (512, 430, 640), "the girl slowly looks up with wide worried eyes, her short hair moves in the wind, snowflakes fall, lanterns flicker"),
         ("bramble_ears", "bramble_portrait_2.png", (536, 470, 640), "the small fox tilts its head curiously and twitches its ears, the little bell swings, snow drifting")]
def crop(path, box):
    im = Image.open(path).convert("RGB"); cx, cy, w = box; h = w * H / W
    x0 = max(0, min(cx - w / 2, im.width - w)); y0 = max(0, min(cy - h / 2, im.height - h))
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS)
VARIANTS = [("A_fp16_short", "Lightricks/LTX-Video", torch.float16, 49, {}),
            ("B_bf16", "Lightricks/LTX-Video", torch.bfloat16, 97, {}),
            ("C_091_bf16", "a-r-r-o-w/LTX-Video-0.9.1-diffusers", torch.bfloat16, 97, {"decode_timestep": 0.03, "decode_noise_scale": 0.025})]
t0 = time.time()
for vname, repo, dt, nf, extra in VARIANTS:
    try:
        pipe = LTXImageToVideoPipeline.from_pretrained(repo, torch_dtype=dt)
        pipe.text_encoder.to("cpu", torch.float32)
        embs = {}
        with torch.no_grad():
            for name, _, _, prompt in CLIPS:
                pe, pm, ne, nm = pipe.encode_prompt(prompt=f"{prompt}, {STYLE}", negative_prompt=NEG, do_classifier_free_guidance=True,
                                                    device="cpu", dtype=torch.float32, max_sequence_length=128)
                embs[name] = [t.to("cuda", dt) if t.is_floating_point() else t.to("cuda") for t in (pe, pm, ne, nm)]
        pipe.text_encoder = None; gc.collect()
        pipe.transformer.to("cuda"); pipe.vae.to("cuda", dt); pipe.vae.enable_tiling()
        for name, img, box, _ in CLIPS:
            src = glob.glob(f"/kaggle/input/**/{img}", recursive=True)[0]
            pe, pm, ne, nm = embs[name]
            fr = pipe(image=crop(src, box), prompt_embeds=pe, prompt_attention_mask=pm, negative_prompt_embeds=ne, negative_prompt_attention_mask=nm,
                      width=W, height=H, num_frames=nf, num_inference_steps=40, guidance_scale=3.0,
                      generator=torch.Generator("cuda").manual_seed(7), **extra).frames[0]
            export_to_video(fr, f"{OUT}/{vname}_{name}.mp4", fps=24)
            print("saved", vname, name, round(time.time() - t0), "s", flush=True)
        del pipe; gc.collect(); torch.cuda.empty_cache()
    except Exception as e:
        print("FAILED", vname, repr(e)[:300], flush=True)
        gc.collect(); torch.cuda.empty_cache()
print("done", round((time.time() - t0) / 60, 1), "min")
