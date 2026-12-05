# Benchmark v4: single-GPU, no offload hooks. Encode prompt on GPU, drop text encoder, then generate.
get_ipython().system('pip install -q -U diffusers transformers accelerate ftfy imageio imageio-ffmpeg sentencepiece')
import gc, json, os, time, torch, numpy as np
from diffusers.utils import export_to_video
from PIL import Image
PROMPT = ('Cozy Christmas anime animation: a young girl in a red scarf hangs a glowing star on a snowy '
          'pine tree at night, soft falling snow, warm window lights, gentle camera push-in')
NEG = 'blurry, distorted, deformed hands, low quality, text, watermark, static'
OUT = '/kaggle/working/bench'; os.makedirs(OUT, exist_ok=True); results = []
DEV = 'cuda:0'

def test(name, cls, repo, fps, frames, steps, gs, dtype=torch.float16, vae32=True, **extra):
    print('==', name, flush=True)
    row = {'test': name}
    try:
        pipe = cls.from_pretrained(repo, torch_dtype=dtype)
        if vae32: pipe.vae.to(torch.float32)
        pipe.text_encoder.to(DEV, torch.bfloat16)  # T5 overflows in fp16 -> NaN/black video
        with torch.no_grad():
            enc = pipe.encode_prompt(prompt=PROMPT, negative_prompt=NEG, do_classifier_free_guidance=True, device=DEV)
        enc = tuple(e.to(dtype) if (e is not None and e.is_floating_point()) else e for e in enc)
        pipe.text_encoder.to('cpu'); pipe.text_encoder = None
        gc.collect(); torch.cuda.empty_cache()
        pipe.to(DEV)
        if hasattr(pipe.vae, 'enable_tiling'): pipe.vae.enable_tiling()
        torch.cuda.reset_peak_memory_stats(0); t = time.time()
        kw = dict(height=832, width=480, num_frames=frames, num_inference_steps=steps, guidance_scale=gs, **extra)
        if len(enc) == 4:  # LTX returns embeds+masks
            kw.update(prompt_embeds=enc[0], prompt_attention_mask=enc[1], negative_prompt_embeds=enc[2], negative_prompt_attention_mask=enc[3])
        else:
            kw.update(prompt_embeds=enc[0], negative_prompt_embeds=enc[1])
        frames_out = pipe(**kw).frames[0]
        secs = time.time() - t
        mid = np.asarray(frames_out[len(frames_out)//2], dtype=np.float32)
        export_to_video(frames_out, f'{OUT}/{name}.mp4', fps=fps)
        Image.fromarray((mid if mid.max() > 1.5 else mid*255).clip(0,255).astype('uint8')).save(f'{OUT}/{name}_mid.png')
        row.update(video_seconds=round(frames/fps,1), gen_minutes=round(secs/60,1),
                   peak_vram_gb=round(torch.cuda.max_memory_allocated(0)/1e9,1),
                   mean_pixel=round(float(mid.mean() if mid.max()>1.5 else mid.mean()*255),1))
        row['clips_per_day_1gpu_30h_week'] = round(30*3600/secs/7, 1)
    except Exception as e:
        import traceback; traceback.print_exc(); row['error'] = repr(e)[:400]
    print(row, flush=True); results.append(row)
    try: del pipe
    except: pass
    gc.collect(); torch.cuda.empty_cache()

from diffusers import WanPipeline, LTXPipeline
test('wan21_1p3b_fp16', WanPipeline, 'Wan-AI/Wan2.1-T2V-1.3B-Diffusers', 16, 81, 30, 5.0)
test('ltx_fp16', LTXPipeline, 'Lightricks/LTX-Video', 24, 97, 30, 3.0, vae32=False)
print(json.dumps(results, indent=2))
json.dump(results, open(f'{OUT}/results.json','w'), indent=2)
