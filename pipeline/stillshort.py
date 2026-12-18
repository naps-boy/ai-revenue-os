"""Render a vertical short-drama video from still artwork (no GPU).

Each shot = one image region with camera motion (push/pull/pan/shake), light effects
(dark, glow, flash), narration (Kokoro TTS), word-chunk captions and sound effects.
Music is synthesised here (original, royalty-free): a music-box melody over a soft pad,
minor while tense and major when the scene turns warm.

Usage: python stillshort.py spec.json out.mp4
Needs: pillow numpy soundfile kokoro-onnx (+ model files in $KOKORO_DIR), ffmpeg
"""
import json, os, random, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 24000
FONT = os.environ.get("CAPTION_FONT", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
NOTEXT = True
KDIR = os.environ.get("KOKORO_DIR", "/home/claude/tts")
YELLOW, WHITE = (255, 214, 64), (255, 255, 255)

_k = None
CAST = {  # character -> (kokoro voice, speed, pitch shift in semitones)
    "narrator": ("bf_emma", 0.92, 0.0),
    "mira": ("af_heart", 1.0, 3.0),      # young, bright
    "otto": ("bm_george", 0.86, -1.5),   # warm old grandfather
    "baker": ("bm_lewis", 0.95, 0.0),
    "penn": ("bf_isabella", 0.85, -0.5),
}

def speak(text, voice, speed=0.92, pitch=0.0):
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(KDIR, "kokoro-v1.0.onnx"), os.path.join(KDIR, "voices-v1.0.bin"))
    lang = "en-gb" if voice[:2] in ("bf", "bm") else "en-us"
    s, sr = _k.create(text, voice=voice, speed=speed, lang=lang)
    s = s.astype(np.float32)
    if pitch:  # resample: raises pitch (and pace) together, fine for a child voice
        f = 2 ** (pitch / 12)
        idx = np.arange(0, len(s) - 1, f)
        s = np.interp(idx, np.arange(len(s)), s).astype(np.float32)
    return s


# ---------------- sound ----------------
def env(n, a=0.005, d=0.5):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def tone(f, secs, d=0.6, harm=(1, .35, .15)):
    n = int(secs * SR); t = np.arange(n) / SR
    s = sum(h * np.sin(2 * np.pi * f * (i + 1) * t) for i, h in enumerate(harm))
    return (s * env(n, d=d)).astype(np.float32)

def noise(secs):
    return np.random.default_rng(1).standard_normal(int(secs * SR)).astype(np.float32)

def lowpass(x, k=40):
    return np.convolve(x, np.ones(k) / k, mode="same").astype(np.float32)

SFX = {  # soft by design: low/mid pitches, rounded starts; the mixer also sets each one well under the voice
    "bell":    lambda: sum(tone(f, 1.4, .45, (1, .15)) * g for f, g in [(784, .5), (1047, .3), (1319, .15)]),
    "sparkle": lambda: np.concatenate([tone(f, .22, .16, (1,)) * .4 for f in (659, 784, 988, 1175, 1319)]),
    "whoosh":  lambda: lowpass(noise(.7), 40) * np.sin(np.linspace(0, np.pi, int(.7 * SR))) ** 2,
    "thump":   lambda: tone(70, .45, .2, (1, .3)),
    "sting":   lambda: tone(73.4, 2.2, 1.0, (1, .4, .15)) + tone(110, 2.2, .8, (1, .2)) * .5,
    "glow":    lambda: sum(tone(f, 3, 1.5, (1, .25)) * .25 for f in (523, 659, 784)),
    "gasp":    lambda: lowpass(noise(.4), 30) * np.sin(np.linspace(0, np.pi, int(.4 * SR))) * .8,
    # tension (all soft and low; the mixer keeps them well under the voice)
    "riser":   lambda: (lowpass(noise(2.0), 60) * np.linspace(0, 1, int(2.0 * SR)) ** 2
                        + np.sin(2 * np.pi * np.cumsum(np.linspace(80, 160, int(2.0 * SR))) / SR) * np.linspace(0, .6, int(2.0 * SR)) ** 2),
    "heartbeat": lambda: np.concatenate([np.concatenate([tone(55, .18, .08, (1, .3)), np.zeros(int(.12 * SR), np.float32),
                                                         tone(50, .2, .1, (1, .3)) * .7, np.zeros(int(.45 * SR), np.float32)])
                                         for _ in range(3)]),
    "drone":   lambda: (tone(55, 3.0, 3.0, (1, .4)) + tone(82.4, 3.0, 3.0, (1, .2)) * .6) * np.sin(np.linspace(0, np.pi, int(3.0 * SR))),
}

# ---------------- mix levels (dB relative to the narrator's voice) ----------------
# Owner: music about 1/4-1/5 of the voice; no sudden sharp sounds (headphones).
# Mixing guides put music 18-24 dB under narration and effects ~10-15 dB under dialogue;
# ~20 dB lower is what the ear hears as about a quarter as loud.
MUSIC_UNDER_VOICE_DB = -17   # while the narrator speaks (owner: slightly more music, Dec 8)
MUSIC_IN_PAUSES_DB = -14     # between lines (still clearly in the background)
SFX_UNDER_VOICE_DB = -12     # effects are accents, never louder than the voice
TARGET_LUFS, TRUE_PEAK_DB = -15, -1.5   # steady social-video loudness, no spikes


def _db(d):
    return 10 ** (d / 20)


def _smooth(x, secs):
    k = max(1, int(secs * SR))
    return np.convolve(x, np.ones(k, np.float32) / k, "same").astype(np.float32)


def _active_rms(x, floor=0.08):
    """RMS of the parts of x that actually sound (ignores silence)."""
    env = np.sqrt(_smooth(x * x, .05))
    if env.max() <= 0:
        return 0.0, env
    on = env > env.max() * floor
    return float(np.sqrt(np.mean(x[on] ** 2))) if on.any() else 0.0, env


def _soften(x, attack=.02):
    """Rounded start + gentle low-pass so an effect never 'hits' the ear."""
    x = lowpass(x.astype(np.float32), 6)
    a = int(attack * SR)
    if 1 < a < len(x):
        x[:a] *= np.linspace(0, 1, a, dtype=np.float32) ** 2
    return x


def master(wav_in, wav_out):
    """Two-pass loudness normalisation to TARGET_LUFS with a true-peak ceiling."""
    base = f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK_DB}:LRA=11"
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav_in, "-af", base + ":print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    try:
        m = json.loads(p.stderr[p.stderr.rindex("{"):p.stderr.rindex("}") + 1])
        af = (f"{base}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
              f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    except Exception:  # measurement failed: one-pass normalisation is still far better than none
        af = base
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav_in, "-af", af, "-ar", str(SR), wav_out], check=True)

NOTES = {n: 440 * 2 ** (i / 12) for i, n in enumerate(["A4", "Bb4", "B4", "C5", "Db5", "D5", "Eb5", "E5", "F5", "Gb5", "G5", "Ab5"])}
def midi(n):  # name like "A4","E5","C6"
    base = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}[n[0]]
    acc = 1 if "#" in n else -1 if (len(n) > 2 and n[1] == "b") else 0
    return 440 * 2 ** ((base + acc + 12 * (int(n[-1]) - 4)) / 12)

MINOR = [["A4", "C5", "E5", "A5"], ["F4", "A4", "C5", "F5"], ["C5", "E5", "G5", "C6"], ["E4", "G#4", "B4", "E5"]]
MAJOR = [["C5", "E5", "G5", "C6"], ["G4", "B4", "D5", "G5"], ["A4", "C5", "E5", "A5"], ["F4", "A4", "C5", "F5"]]

def music(total, warm_from=None, bpm=84):
    out = np.zeros(int(total * SR) + SR, np.float32)
    beat = 60 / bpm / 2
    t, i = 0.0, 0
    while t < total:
        prog = MAJOR if (warm_from is not None and t >= warm_from) else MINOR
        chord = prog[(i // 8) % 4]
        f = midi(chord[[0, 1, 2, 3, 2, 1, 3, 2][i % 8]])
        s = tone(f, 1.4, .7, (1, .25, .08)) * .16
        a = int(t * SR); out[a:a + len(s)] += s[:len(out) - a]
        if i % 8 == 0:  # pad: root + fifth, low
            r = midi(chord[0]) / 2
            n = int(min(beat * 8, total - t) * SR)
            tt = np.arange(n) / SR
            pad = (np.sin(2 * np.pi * r * tt) + .5 * np.sin(2 * np.pi * r * 1.5 * tt)) * .05
            pad *= np.minimum(1, tt / .8) * np.minimum(1, (n / SR - tt) / .8)
            out[a:a + n] += pad.astype(np.float32)
        t += beat; i += 1
    return out[: int(total * SR)]


# ---------------- picture ----------------
_img = {}
def load(path):
    if path not in _img:
        _img[path] = Image.open(path).convert("RGB")
    return _img[path]

_clips = {}
def load_clip(path):
    """Decode a short clip into a list of PIL frames (cached)."""
    if path not in _clips:
        info = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                        "-of", "csv=p=0", path]).decode().strip().split(",")
        w, h = int(info[0]), int(info[1])
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
        n = len(raw) // (w * h * 3)
        _clips[path] = [Image.frombytes("RGB", (w, h), raw[i * w * h * 3:(i + 1) * w * h * 3]) for i in range(n)]
    return _clips[path]


def box_at(img, box, zoom, pan, shake, u, rng):
    """box = [cx, cy, w] in source pixels (h follows 9:16). zoom = (start, end) scale of w."""
    cx, cy, bw = box
    z = zoom[0] + (zoom[1] - zoom[0]) * ease(u)
    w = bw / z; h = w * H / W
    cx += pan[0] * (u - .5); cy += pan[1] * (u - .5)
    if shake:
        cx += rng.uniform(-shake, shake); cy += rng.uniform(-shake, shake)
    x0 = min(max(cx - w / 2, 0), img.width - w); y0 = min(max(cy - h / 2, 0), img.height - h)
    if w > img.width or h > img.height:  # source smaller than crop: fit height
        h = min(h, img.height); w = h * W / H; x0 = max(0, min(cx - w / 2, img.width - w)); y0 = 0
    return (x0, y0, x0 + w, y0 + h)

def ease(u):
    return u * u * (3 - 2 * u)

import re as _re
_EMOJI = _re.compile("[\U00010000-\U0010FFFF\u2600-\u27BF\uFE0F\u200D]")
def plain(t):  # the caption font has no emoji glyphs; drop them so no empty boxes show
    return _re.sub(r"\s{2,}", " ", _EMOJI.sub("", t)).strip()

def font(sz):
    return ImageFont.truetype(FONT, sz)

def caption(draw, text, y, size=78, hl=()):
    f = font(size)
    words = text.split()
    lines, cur = [], []
    for w in words:
        if draw.textlength(" ".join(cur + [w]), font=f) > W - 160 and cur:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    for li, line in enumerate(lines):
        total = draw.textlength(" ".join(line), font=f)
        x = (W - total) / 2
        for w in line:
            key = w.strip(".,!?…’'\"").lower()
            col = YELLOW if key in hl else WHITE
            draw.text((x, y + li * (size + 18)), w, font=f, fill=col, stroke_width=7, stroke_fill=(0, 0, 0))
            x += draw.textlength(w + " ", font=f)

def chunks(text, n=3):
    ws = text.split()
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= n or w[-1] in ".,?!…":
            out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    return out


def render(spec, out, video_in=None):
    global NOTEXT
    NOTEXT = not spec.get("text", False)  # owner, Dec 16: no writing on the videos (opt back in with "text": true)
    """video_in: an already-rendered video whose pictures are kept; only its sound is rebuilt."""
    rng = random.Random(3)
    art = spec["art_dir"]
    shots = spec["shots"]
    # 1) narration audio + timings
    for s in shots:
        if s.get("say"):
            who = s.get("who")
            if who in CAST:
                v, sp, pt = CAST[who]; s["_a"] = speak(s["say"], v, sp, pt)
            else:
                s["_a"] = speak(s["say"], s.get("voice", spec.get("voice", "bf_emma")))
            s["dur"] = max(s.get("dur", 0), s.get("beat", 0) + len(s["_a"]) / SR + s.get("pad", .35))
        s.setdefault("dur", 2.5)
    total = sum(s["dur"] for s in shots)
    # 2) audio mix
    warm = None; t = 0
    for s in shots:
        if s.get("warm") and warm is None: warm = t
        t += s["dur"]
    voice = np.zeros(int(total * SR) + SR, np.float32); fx = np.zeros_like(voice)
    t = 0
    for s in shots:
        a = int((t + .12 + s.get("beat", 0)) * SR)
        if "_a" in s: voice[a:a + len(s["_a"])] += s["_a"]
        t += s["dur"]
    hush = np.zeros_like(voice); t = 0
    for s in shots:  # music dips during a held breath so the silence is felt
        if s.get("beat"):
            hush[int(t * SR):int((t + .12 + s["beat"]) * SR)] = 1
        t += s["dur"]
    hush = np.clip(_smooth(hush, .25) * 1.3, 0, 1)
    v_rms, v_env = _active_rms(voice)
    v_rms = v_rms or 0.1
    t = 0
    for s in shots:  # each effect: softened, then set SFX_UNDER_VOICE_DB under the voice, peak capped
        for name in s.get("sfx", []):
            nm, off = (name.split("@") + ["0"])[:2]
            x = _soften(SFX[nm]()); b = int((t + float(off)) * SR)
            x_rms, _ = _active_rms(x)
            if x_rms > 0:
                x *= v_rms * _db(SFX_UNDER_VOICE_DB) / x_rms
                pk = np.abs(x).max()
                if pk > v_rms * _db(-3):
                    x *= v_rms * _db(-3) / pk
            fx[b:b + len(x)] += x[:len(fx) - b]
        t += s["dur"]
    mf = spec.get("music_file")
    if mf and os.path.exists(mf):  # AI-composed track from our library (looped / trimmed, faded)
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", mf, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
        trk = np.frombuffer(raw, np.float32).copy()
        start = int(SR * spec.get("music_start", 0)) % max(1, len(trk) - SR)
        trk = trk[start:]
        reps = int(np.ceil(len(voice) / max(1, len(trk)))) + 1
        mus = np.tile(trk, reps)[: len(voice)]
        fade = np.ones_like(mus); fl = int(SR * 1.2); fade[-fl:] = np.linspace(1, 0, fl); fade[:int(SR * .3)] = np.linspace(0, 1, int(SR * .3))
        mus *= fade
    else:
        mus = music(total + 1, warm)[: len(voice)]
    mus = np.pad(mus, (0, len(voice) - len(mus)))
    m_rms, _ = _active_rms(mus)
    m_rms = m_rms or 1.0
    speaking = np.clip(_smooth((v_env > v_env.max() * .08).astype(np.float32), .5) * 1.6, 0, 1)  # ~0.3 s fades
    gain = (_db(MUSIC_IN_PAUSES_DB) + (_db(MUSIC_UNDER_VOICE_DB) - _db(MUSIC_IN_PAUSES_DB)) * speaking) * v_rms / m_rms
    gain *= 1 - .75 * hush[: len(gain)]
    mix = voice + fx + mus * gain
    mix = mix[: int(total * SR)]
    mix /= max(1.0, np.abs(mix).max() / .95)  # only guards against clipping; loudness is set by master()
    import soundfile as sf
    wav = out + ".wav"; sf.write(out + ".raw.wav", mix, SR)
    master(out + ".raw.wav", wav); os.remove(out + ".raw.wav")
    if video_in:  # re-sound an existing video: same timings, new mix, pictures copied untouched
        vd = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video_in]))
        if abs(vd - total) > 0.4:
            os.remove(wav); raise RuntimeError(f"timing mismatch: video {vd:.2f}s vs new audio {total:.2f}s")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video_in, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], check=True)
        os.remove(wav); print("re-sounded", out, round(total, 1), "s (video", round(vd, 1), "s)"); return
    # 3) video frames -> ffmpeg
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    t0 = 0
    for si, s in enumerate(shots):
        img = load(os.path.join(art, s["img"]))
        frames = load_clip(os.path.join(art, s["clip"])) if s.get("clip") and os.path.exists(os.path.join(art, s["clip"])) else None
        seq = [load(os.path.join(art, x)) for x in s.get("seq", []) if os.path.exists(os.path.join(art, x))] if not frames else []
        n = int(round(s["dur"] * FPS))
        caps = chunks(plain(s.get("cap", s.get("say", ""))), s.get("words", 3)) if (s.get("cap", s.get("say"))) else []
        for fi in range(n):
            u = fi / max(1, n - 1); tt = t0 + fi / FPS
            if frames:  # moving shot: play the clip across the shot (slowed if the line is long), slight push-in
                src = frames[min(len(frames) - 1, int(u * (len(frames) - 1)))]
                cb = [src.width / 2, src.height / 2, src.width]
                b = box_at(src, cb, s.get("zoom", (1, 1.05)), (0, 0), s.get("shake", 0) if fi % 2 == 0 else 0, u, rng)
                fr = src.transform((W, H), Image.EXTENT, b, Image.BICUBIC)
            elif len(seq) > 1:  # flipbook: drift through the drawn frames with soft crossfades, camera keeps moving
                b = box_at(img, s["box"], s.get("zoom", (1, 1.08)), s.get("pan", (0, 0)), s.get("shake", 0) if fi % 2 == 0 else 0, u, rng)
                x = u * (len(seq) - 1); i = min(int(x), len(seq) - 2); a = ease(min(1, max(0, (x - i - .25) / .5)))
                f1 = seq[i].transform((W, H), Image.EXTENT, b, Image.BICUBIC)
                fr = f1 if a <= 0 else Image.blend(f1, seq[i + 1].transform((W, H), Image.EXTENT, b, Image.BICUBIC), a)
            else:
                b = box_at(img, s["box"], s.get("zoom", (1, 1.08)), s.get("pan", (0, 0)), s.get("shake", 0) if fi % 2 == 0 else 0, u, rng)
                fr = img.transform((W, H), Image.EXTENT, b, Image.BICUBIC)
            light = s.get("light", 1.0)
            if isinstance(light, list): light = light[0] + (light[1] - light[0]) * ease(u)
            if light != 1.0: fr = ImageEnhance.Brightness(fr).enhance(light)
            if s.get("tint") == "blue":
                arr = np.asarray(fr, np.float32); arr[..., 2] *= 1.3; arr[..., 1] *= .88; arr[..., 0] *= .68; fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
            if s.get("flash") and fi < 6:
                fr = Image.blend(fr, Image.new("RGB", (W, H), "white"), (6 - fi) / 7)
            if fi < 4 and si > 0 and not s.get("flash"):  # quick dip between cuts
                fr = ImageEnhance.Brightness(fr).enhance(.55 + .11 * fi)
            # vignette for drama
            d = ImageDraw.Draw(fr)
            bt = s.get("beat", 0)
            if caps and not NOTEXT and (tt - t0) >= bt + .1:
                uu = ((tt - t0) - bt) / max(.1, s["dur"] - bt)
                ci = min(len(caps) - 1, int(uu * len(caps) * 1.05))
                caption(d, caps[ci], int(H * .64), s.get("size", 90), set(spec.get("hl", [])))
            if tt < spec.get("hook_secs", 2.4) and spec.get("hook") and not NOTEXT:
                f = font(58); txt = plain(spec["hook"])
                lines = []
                cur = ""
                for w in txt.split():
                    if d.textlength((cur + " " + w).strip(), font=f) > W - 180: lines.append(cur); cur = w
                    else: cur = (cur + " " + w).strip()
                lines.append(cur)
                bh = len(lines) * 74 + 50
                d.rounded_rectangle((60, 170, W - 60, 170 + bh), 28, fill=(15, 20, 45))
                for li, l in enumerate(lines):
                    d.text(((W - d.textlength(l, font=f)) / 2, 195 + li * 74), l, font=f, fill=WHITE)
            if s.get("card") and not NOTEXT:
                k = min(1, fi / 8)
                for li, (txt, sz, col) in enumerate(s["card"]):
                    txt = plain(txt)
                    f = font(sz); y = int(H * .16) + li * (sz + 60)
                    d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=tuple(int(c * k) for c in col) if k < 1 else tuple(col), stroke_width=6, stroke_fill=(0, 0, 0))
            ff.stdin.write(fr.tobytes())
        t0 += s["dur"]
    ff.stdin.close(); ff.wait(); os.remove(wav)
    print("wrote", out, round(total, 1), "s")


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
