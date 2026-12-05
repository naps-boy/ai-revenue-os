"""Kaggle GPU: original background music library for Hollyhop (ACE-Step, Apache-2.0)."""
import os, subprocess, sys, time
# ace-step pins spacy==3.8.4, which has no build for Kaggle's Python 3.13: install it without deps, then its deps unpinned
PIP = [sys.executable, "-m", "pip", "install", "-q"]
subprocess.run(PIP + ["--no-deps", "git+https://github.com/ace-step/ACE-Step.git"], check=False)
subprocess.run(PIP + ["transformers==4.50.0", "diffusers>=0.33.0", "accelerate", "peft", "librosa", "soundfile", "datasets",
                      "pytorch_lightning", "loguru", "click", "pypinyin", "py3langid==0.2.2", "hangul-romanize", "num2words",
                      "cutlet", "fugashi[unidic-lite]", "spacy"], check=False)
from acestep.pipeline_ace_step import ACEStepPipeline
OUT = "/kaggle/working/music"; os.makedirs(OUT, exist_ok=True)
TRACKS = [
 ("mystery_musicbox", "instrumental, christmas, mysterious, music box, celesta, soft pizzicato strings, sleigh bells, curious, magical, 80 bpm, minor key, cinematic, lullaby"),
 ("tension_build", "instrumental, cinematic tension, soft ticking clock, low strings ostinato, celesta, rising suspense, christmas magic, 90 bpm, minor key"),
 ("cozy_village", "instrumental, cozy christmas, acoustic guitar, glockenspiel, warm piano, sleigh bells, gentle, heartwarming, 100 bpm, major key"),
 ("joyful_payoff", "instrumental, joyful christmas orchestra, bells, choir oohs, warm brass, uplifting, magical finale, 110 bpm, major key"),
 ("funny_bramble", "instrumental, playful cartoon, pizzicato strings, bassoon, xylophone, sneaky, comedic, christmas, 120 bpm"),
 ("countdown_pop", "instrumental, upbeat christmas pop, handclaps, sleigh bells, glockenspiel, bright synth plucks, catchy, 118 bpm, major key"),
 ("heartfelt", "instrumental, emotional christmas, solo piano, soft strings, gentle choir pad, tender, nostalgic, 72 bpm"),
 ("craft_time", "instrumental, light lofi christmas, soft piano, vinyl crackle, glockenspiel, chill, cozy, 85 bpm"),
]
p = ACEStepPipeline(checkpoint_dir=None, dtype="float32", torch_compile=False, cpu_offload=True, overlapped_decode=True)
t0 = time.time()
for i, (name, prompt) in enumerate(TRACKS):
    try:
        p(audio_duration=60, prompt=prompt, lyrics="[inst]", infer_step=60, guidance_scale=15, scheduler_type="euler",
          cfg_type="apg", omega_scale=10, manual_seeds=str(100 + i), guidance_interval=0.5, guidance_interval_decay=0.0,
          min_guidance_scale=3, use_erg_tag=True, use_erg_lyric=True, use_erg_diffusion=True, oss_steps=[],
          guidance_scale_text=0.0, guidance_scale_lyric=0.0, save_path=f"{OUT}/{name}.wav")
        print("saved", name, round(time.time() - t0), "s", flush=True)
    except Exception as e:
        print("FAILED", name, repr(e), flush=True)
print("done", round((time.time() - t0) / 60, 1), "min")
