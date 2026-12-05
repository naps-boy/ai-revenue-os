"""Kaggle GPU: sung Christmas song for the 6th daily short (ACE-Step, Apache-2.0). Same install recipe as gen_music.py.
Classic public-domain lyrics (Jingle Bells, 1857) + our own Hollyhop bridge. 3 versions -> best one is picked by ear."""
import os, subprocess, sys, time
PIP = [sys.executable, "-m", "pip", "install", "-q"]
subprocess.run(PIP + ["--no-deps", "git+https://github.com/ace-step/ACE-Step.git"], check=False)
subprocess.run(PIP + ["transformers==4.50.0", "diffusers>=0.33.0", "accelerate", "peft", "librosa", "soundfile", "datasets",
                      "pytorch_lightning", "loguru", "click", "pypinyin", "py3langid==0.2.2", "hangul-romanize", "num2words",
                      "cutlet", "fugashi[unidic-lite]", "spacy"], check=False)
from acestep.pipeline_ace_step import ACEStepPipeline
OUT = "/kaggle/working/songs"; os.makedirs(OUT, exist_ok=True)

LYRICS = """[chorus]
Jingle bells, jingle bells,
Jingle all the way!
Oh what fun it is to ride
In a one-horse open sleigh, hey!
Jingle bells, jingle bells,
Jingle all the way!
Oh what fun it is to ride
In a one-horse open sleigh!

[verse]
Dashing through the snow
In a one-horse open sleigh,
O'er the fields we go,
Laughing all the way!
Bells on bobtail ring,
Making spirits bright,
What fun it is to ride and sing
A sleighing song tonight!

[bridge]
Lights are on in Hollyhop,
Snow is falling, never stop,
Everybody sing along,
This is our Christmas song!

[chorus]
Jingle bells, jingle bells,
Jingle all the way!
Oh what fun it is to ride
In a one-horse open sleigh, hey!
Jingle bells, jingle bells,
Jingle all the way!
Oh what fun it is to ride
In a one-horse open sleigh!
"""
VERSIONS = [
    ("jingle_pop", "christmas pop, upbeat, joyful, bright female vocal, children's choir, sleigh bells, glockenspiel, handclaps, warm piano, bouncy bass, 128 bpm, festive, catchy, polished modern production", 42),
    ("jingle_swing", "christmas swing, big band, playful brass, upright bass, finger snaps, cheerful female vocal, kids choir backing, 140 bpm, retro festive, catchy", 7),
    ("jingle_pop2", "festive christmas pop, energetic, female lead vocal, choir, sleigh bells, synth bells, claps, punchy drums, 124 bpm, happy, radio ready", 123),
]
p = ACEStepPipeline(checkpoint_dir=None, dtype="float32", torch_compile=False, cpu_offload=True, overlapped_decode=True)
t0 = time.time()
for name, prompt, seed in VERSIONS:
    try:
        p(audio_duration=80, prompt=prompt, lyrics=LYRICS, infer_step=60, guidance_scale=15, scheduler_type="euler",
          cfg_type="apg", omega_scale=10, manual_seeds=str(seed), guidance_interval=0.5, guidance_interval_decay=0.0,
          min_guidance_scale=3, use_erg_tag=True, use_erg_lyric=True, use_erg_diffusion=True, oss_steps=[],
          guidance_scale_text=0.0, guidance_scale_lyric=0.0, save_path=f"{OUT}/{name}.wav")
        print("saved", name, round(time.time() - t0), "s", flush=True)
    except Exception as e:
        print("FAILED", name, repr(e), flush=True)
print("done", round((time.time() - t0) / 60, 1), "min")
