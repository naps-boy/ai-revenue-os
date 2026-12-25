"""Makes carolers.wav + carolers.json: five synthetic voices sing the traditional 'We Wish You a Merry Christmas'.
Spoken words (Kokoro) are re-pitched and stretched onto the notes with the WORLD vocoder. Run once, commit the result."""
import json, os, sys
import numpy as np, pyworld as pw, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import assemble as A
SR = A.SR; BPM = 152; LEAD = 0.55; B = 60 / BPM
HZ = {"G4": 392.0, "A4": 440.0, "B4": 493.88, "C5": 523.25, "D5": 587.33, "E5": 659.26, "F5": 698.46}
SONG = [("We", "G4:1"), ("wish", "C5:1"), ("you", "C5:.5"), ("a", "D5:.5"), ("merry", "C5:.5 B4:.5"), ("Christmas", "A4:1 A4:1"), ("we", "A4:1"),
        ("wish", "D5:1"), ("you", "D5:.5"), ("a", "E5:.5"), ("merry", "D5:.5 C5:.5"), ("Christmas", "B4:1 G4:1"), ("we", "G4:1"),
        ("wish", "E5:1"), ("you", "E5:.5"), ("a", "F5:.5"), ("merry", "E5:.5 D5:.5"), ("Christmas", "C5:1 A4:1"), ("and", "G4:.5"), ("a", "G4:.5"),
        ("happy", "A4:1 D5:1"), ("new", "B4:1"), ("year", "C5:3")]
VOICES = [("af_heart", 1, 1.12, -.35, 1.0), ("af_bella", 1, 1.16, .35, .8), ("af_sarah", 1, 1.08, 0, .8), ("am_puck", .5, 1.08, -.6, .8), ("am_michael", .5, 1.04, .6, .8)]
k = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin"); cache = {}


def word(w, voice):
    if (w, voice) not in cache:
        y, sr = k.create({"a": "uh", "We": "we"}.get(w, w), voice=voice, speed=0.85, lang="en-us")
        i = np.where(abs(y) > .02 * abs(y).max())[0]; y = y[max(0, i[0] - 120):i[-1] + 480].astype(np.float64)
        f0, t = pw.harvest(y, sr); cache[(w, voice)] = (f0, pw.cheaptrick(y, f0, t, sr), pw.d4c(y, f0, t, sr), sr)
    return cache[(w, voice)]


def sing(w, notes, voice, octv, formant, detune):
    f0, sp, ap, sr = word(w, voice); n = len(f0); dur = sum(d for _, d in notes); m = max(8, int((dur * 0.97 + .05) / .005))
    h, tl = min(int(n * .3), 14), min(int(n * .25), 12)  # consonants keep their speed, the vowel is held
    if m > h + tl + 4:
        src = np.concatenate([np.arange(h), np.linspace(h, n - tl - 1, m - h - tl), np.arange(n - tl, n)])
    else:
        src = np.linspace(0, n - 1, m)
    i0 = np.clip(np.floor(src).astype(int), 0, n - 1); i1 = np.minimum(i0 + 1, n - 1); fr = (src - i0)[:, None]
    S = np.exp(np.log(sp[i0]) * (1 - fr) + np.log(sp[i1]) * fr); P = ap[i0] * (1 - fr) + ap[i1] * fr
    bins = np.arange(S.shape[1]); S = np.ascontiguousarray(np.array([np.interp(bins / formant, bins, r) for r in S]))
    tt = np.arange(len(src)) * .005; f = np.zeros(len(src)); t = 0
    for a, d in notes:
        f[(tt >= t)] = HZ[a] * octv; t += d
    f = np.convolve(np.pad(f, 5, "edge"), np.ones(11) / 11, "valid")  # small glide between notes
    f *= 2 ** (detune / 1200) * (1 + .006 * np.sin(2 * np.pi * 5.6 * tt) * np.clip((tt - .22) * 5, 0, 1))
    f = np.where(f0[i0] > 0, f, 0.0)
    y = pw.synthesize(f, S, np.ascontiguousarray(np.clip(P, 0, 1)), sr)
    y *= np.clip((len(y) - np.arange(len(y))) / (.04 * sr), 0, 1)
    y = np.interp(np.arange(int(len(y) * SR / sr)) * sr / SR, np.arange(len(y)), y)
    return y / max(1e-6, np.sqrt(np.mean(y ** 2))) * .1


beats = sum(float(q.split(":")[1]) for _, s in SONG for q in s.split()); sung = LEAD + beats * B; total = sung + 2.6
N = int(total * SR); voc = np.zeros(N + SR); marks = []
for vi, (v, o, fm, pan, g) in enumerate(VOICES):
    t = LEAD
    for w, s in SONG:
        notes = [(q.split(":")[0], float(q.split(":")[1]) * B) for q in s.split()]
        if w == "year":
            notes = [(notes[0][0], notes[0][1] * .85)]
        y = sing(w, notes, v, o, fm, (vi - 2) * 4) * g; i = int((t - .045 + .006 * vi) * SR); voc[i:i + len(y)] += y[:len(voc) - i]
        if vi == 0:
            marks.append((round(t, 3), w))
        t += sum(float(q.split(":")[1]) * B for q in s.split())
    y, sr = k.create("Merry Christmas!", voice=v, speed=1.0, lang="en-us")  # everybody shouts at the end
    y = np.interp(np.arange(int(len(y) * SR / sr / 1.06)) * sr * 1.06 / SR, np.arange(len(y)), y); j = np.where(abs(y) > .02)[0][0]; y = y[j:]
    i = int((sung + .1 + .012 * vi) * SR); y = y / np.sqrt(np.mean(y ** 2)) * .12 * g; voc[i:i + len(y)] += y[:len(voc) - i]
voc = voc[:N]; rng = np.random.default_rng(3); mus = np.zeros(N + SR * 3)
t = LEAD
for w, s in SONG:
    for q in s.split():
        a, d = q.split(":"); A.add(mus, A.bell(HZ[a] * 2, 1.2, .16), t); t += float(d) * B
CH = [(261.63, 329.63, 392), (220, 349.23, 440), (293.66, 370, 440), (246.94, 293.66, 392), (261.63, 329.63, 392), (220, 349.23, 440), (246.94, 349.23, 392), (261.63, 329.63, 392)]


def pluck(f, d=.5, amp=.1):
    x = np.arange(int(d * SR)) / SR; return amp * sum(np.sin(2 * np.pi * f * h * x) / h ** 1.6 for h in (1, 2, 3, 4)) * np.exp(-5 * x) * np.clip(x * 300, 0, 1)


for bar in range(8):
    t0 = LEAD + B + bar * 3 * B
    A.add(mus, pluck(CH[bar][0] / 2, .8, .3), t0)
    for j in (1, 2):
        for f in CH[bar][1:]:
            A.add(mus, pluck(f, .4, .1), t0 + j * B)
        n = int(.1 * SR); A.add(mus, .1 * rng.normal(size=n) * np.exp(-np.arange(n) / SR * 45), t0 + j * B)  # soft clap
t = 0.0
while t < total - .3:
    A.add(mus, A.jingle(rng), t + (LEAD % B)); t += B
for i, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0, 1568.0, 2093.0)):
    A.add(mus, A.bell(f, 1.4, .22), sung - B * 1.2 + i * .13)
mus = mus[:N]; mix = A.master(voc * 1.25 + mus * .62)[:N]; mix /= max(1, abs(mix).max() / .97)
sf.write(os.path.join(HERE, "carolers.wav"), mix, SR, subtype="PCM_16"); sf.write("/tmp/voc.wav", voc / abs(voc).max() * .9, SR)
h = SR // 30; env = [float(np.sqrt((voc[i:i + h] ** 2).mean())) for i in range(0, N - h, h)]; mx = np.percentile(env, 92)
json.dump({"bpm": BPM, "lead": LEAD, "sung": sung, "total": total, "marks": marks, "env": [round(min(1, e / mx), 3) for e in env]}, open(os.path.join(HERE, "carolers.json"), "w"))
print("total", round(total, 2), "sung", round(sung, 2))
