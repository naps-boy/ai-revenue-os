"""Makes promise.wav + promise.json: Santa and the lamb say the toy promise over soft bells (Auld Lang Syne, traditional)."""
import json, os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import assemble as A
SR = A.SR; k = Kokoro("/home/claude/tts/kokoro-v1.0.onnx", "/home/claude/tts/voices-v1.0.bin")
LINES = [("santa", "Ho ho ho! We have a New Year wish.", .35), ("lamb", "For every one hundred new followers, one child gets a New Year toy.", .4),
         ("lamb", "Up to one hundred toys! Will you help us fill the sack?", .45), ("lamb", "Follow us, and let's make a child smile.", 1.0)]
VO = {"santa": ("am_santa", .95, .97), "lamb": ("af_heart", .92, 1.04)}  # owner: a sweet, communicative voice -> the lamb tells it, soft and natural
t, parts, said = .35, [], []
for who, txt, gap in LINES:
    v, sp, pitch = VO[who]; y, sr = k.create(txt, voice=v, speed=sp / pitch if pitch > 1 else sp, lang="en-us")
    i = np.where(abs(y) > .012)[0]; y = y[max(0, i[0] - 200):i[-1] + 900]
    y = np.interp(np.arange(int(len(y) * SR / sr / pitch)) * sr * pitch / SR, np.arange(len(y)), y); y = y / np.sqrt(np.mean(y[abs(y) > .02] ** 2)) * .16
    y = np.tanh(y * 1.6) / 1.6; parts.append((t, y)); said.append((who, round(t, 3), round(t + len(y) / SR, 3), txt)); t += len(y) / SR + gap
total = t; N = int(total * SR); voc = {w: np.zeros(N + SR) for w in VO}
for (who, *_), (t0, y) in zip(said, parts):
    i = int(t0 * SR); voc[who][i:i + len(y)] += y
mus = np.zeros(N + 4 * SR); rng = np.random.default_rng(5)
AULD = "C5:1 F5:1.5 F5:.5 F5:1 A5:1 G5:1.5 F5:.5 G5:1 A5:1 F5:1.5 F5:.5 A5:1 C6:1 D6:3 D6:1 C6:1.5 A5:.5 A5:1 F5:1 G5:1.5 F5:.5 G5:1 A5:1 F5:1.5 D5:.5 D5:1 C5:1 F5:3"
notes = [q.split(":") for q in AULD.split()]; bt = (total - 1.0) / sum(float(d) for _, d in notes); tt = .3
for n, d in notes:
    A.add(mus, A.bell(A.NOTE_HZ[n], 1.3, .5), tt); tt += float(d) * bt
drops = [round(float(x), 3) for x in np.linspace(3.0, total - 2.1, 12)]  # a toy lands in the sack
for j, x in enumerate(drops):
    n = int(.18 * SR); q = np.arange(n) / SR; A.add(mus, .5 * np.sin(2 * np.pi * (150 - 200 * q) * q) * np.exp(-22 * q), x); A.add(mus, A.bell((1318.5, 1568, 2093)[j % 3], .7, .3), x); A.add(mus, A.jingle(rng, .12), x)
v = voc["santa"][:N] + voc["lamb"][:N]; h = SR // 30
gate = np.convolve((abs(v) > .01).astype(float), np.ones(SR // 5) / (SR // 5), "same"); mix = v * 1.6 + mus[:N] * (.34 - .2 * np.clip(gate * 2, 0, 1))
mix = np.tanh(mix / abs(mix).max() * 1.5) / np.tanh(1.5) * .95; f = int(.25 * SR); mix[-f:] *= np.linspace(1, 0, f)
sf.write(os.path.join(HERE, "promise.wav"), mix, SR, subtype="PCM_16"); env = {}
for w, y in voc.items():
    e = [float(np.sqrt((y[i:i + h] ** 2).mean())) for i in range(0, N, h)]; m = np.percentile([x for x in e if x > .01], 85); env[w] = [round(min(1, x / m), 3) for x in e]
json.dump({"total": total, "said": said, "drops": drops, "env": env}, open(os.path.join(HERE, "promise.json"), "w")); print(round(total, 2), said)
