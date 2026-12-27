"""Turns a rendered shatter half (<shape>.mp4 + events json) into the finished looping short:
shatter (one bell note of Jingle Bells per ornament + glass break) -> fast rewind rebuild -> loops.
No voice, no text.

  python assemble.py shatter.mp4 events.json out.mp4
"""
import json, os, subprocess, sys, tempfile, wave

import numpy as np

SR = 44100
REWIND_SPEED = 2.6
NOTE_HZ = {"G4": 392.0, "A4": 440.0, "B4": 493.88, "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99, "A5": 880.0, "C6": 1046.5, "D6": 1174.66}


def bell(f, dur=1.6, amp=1.0):
    t = np.arange(int(dur * SR)) / SR
    parts = [(1, 1.0, 1.4), (2.0, 0.35, 0.9), (2.76, 0.45, 0.55), (5.4, 0.22, 0.3), (8.93, 0.1, 0.16)]
    y = sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * m * t) for m, a, d in parts)
    att = np.minimum(1, t / 0.002)
    return amp * y * att / 1.6


def shatter(rng, dur=0.9, amp=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    # crude high-pass: difference of noise
    hp = np.diff(noise, prepend=0)
    burst = hp * np.exp(-t / 0.05) * 0.35
    y = burst
    for _ in range(22):  # tinkling shards
        t0 = rng.uniform(0.0, 0.75) ** 1.6
        f = rng.uniform(2800, 7500)
        k = int(t0 * SR); L = int(0.07 * SR)
        if k + L >= n:
            continue
        tt = np.arange(L) / SR
        y[k:k + L] += rng.uniform(0.05, 0.22) * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.018)
    return amp * y


def jingle(rng, amp=0.08):
    L = int(0.12 * SR); t = np.arange(L) / SR
    y = np.zeros(L)
    for f in (5200, 6300, 7400, 8100):
        y += np.sin(2 * np.pi * (f + rng.uniform(-150, 150)) * t)
    y += np.diff(rng.standard_normal(L), prepend=0) * 0.6
    return amp * y * np.exp(-t / 0.035)


def add(buf, sig, at):
    k = int(at * SR)
    if k >= len(buf):
        return
    e = min(len(buf), k + len(sig))
    buf[k:e] += sig[:e - k]


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    st = np.stack([x, x], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def whoosh(rng, dur=0.36, amp=0.16):
    """glass pieces flying back together: a shatter played backwards"""
    y = shatter(rng, dur=dur + 0.55)[:int(dur * SR)][::-1]
    return amp * y / max(1e-6, np.abs(y).max())


def bounce_audio(ev, total):
    """bouncing ball: a round mallet note per bounce, soft bass, jingles, sparkle at the end"""
    rng = np.random.default_rng(4); a = np.zeros(int((total + .1) * SR) + 3 * SR); evs = ev["events"]
    for e in evs:
        f = NOTE_HZ[e["note"]]; n = int(1.1 * SR); x = np.arange(n) / SR
        add(a, .55 * (np.sin(2 * np.pi * f * x) * np.exp(-4.2 * x) + .35 * np.sin(2 * np.pi * 4 * f * x) * np.exp(-13 * x)) * np.clip(x * 900, 0, 1), e["t"])
        add(a, bell(f * 2, .9, .13), e["t"]); add(a, .28 * np.sin(2 * np.pi * f / 4 * x) * np.exp(-5 * x) * np.clip(x * 300, 0, 1), e["t"])
        m = int(.05 * SR); add(a, .16 * rng.normal(size=m) * np.exp(-np.arange(m) / SR * 90), e["t"]); add(a, jingle(rng, .05), e["t"])
    last = evs[-1]["t"]
    for i, f in enumerate((1046.5, 1318.5, 1568, 2093, 2637, 2093, 2637, 3136)): add(a, bell(f, 1.5, .2), last + .15 + i * .11)
    for k in range(8): add(a, jingle(rng, .14), last + .3 + k * .28)
    return a[:int((total + .05) * SR)]


def build_audio(ev, total):
    rng = np.random.default_rng(11); a = np.zeros(int((total + 0.05) * SR))
    for k in range(5):  # everything breaks at once
        add(a, shatter(rng, dur=1.4, amp=1.5), ev["burst"] + 0.012 * k)
    beat = 60.0 / {"wish": 176, "auld": 190}.get(ev.get("song"), 200)
    t, last = ev["events"][0]["t"], ev["events"][-1]["t"]
    while t < last + beat:
        add(a, jingle(rng), t); add(a, jingle(rng, 0.04), t + beat / 2); t += beat
    for e in ev["events"]:
        add(a, whoosh(rng), e["t"] - 0.36); add(a, bell(NOTE_HZ[e["note"]], amp=0.6), e["t"])
    for f in (1046.5, 1318.5, 1568.0, 2093.0):
        add(a, bell(f, 1.4, 0.2), last + 0.45)
    fw = ev["events"][-1].get("fireworks", [])
    for i, tf in enumerate(fw):  # soft boom + crackle, and a last run of bells over the wave
        n = int(0.5 * SR); tt = np.arange(n) / SR
        add(a, 0.55 * np.sin(2 * np.pi * (70 - 40 * tt) * tt) * np.exp(-9 * tt), tf)
        add(a, shatter(rng, dur=0.8, amp=0.22), tf + 0.08)
        add(a, bell((784.0, 1046.5, 1318.5, 1568.0, 1318.5, 2093.0)[i % 6], 1.4, 0.32), tf + 0.12)
    if "voice" in ev["events"][-1]:  # "Ho ho ho, Merry Christmas!" with the music turned down under it
        with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice_merry.wav")) as w:
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16) / 32768.0
        tv = ev["events"][-1]["voice"]; i0, i1 = int((tv - .15) * SR), int((tv + len(v) / SR) * SR)
        t = last + beat
        while t < total - 0.5:
            add(a, jingle(rng), t); t += beat
        g = np.ones(len(a)); g[i0:i1] = 0.3; k = int(.12 * SR); g = np.convolve(g, np.ones(k) / k, "same"); a *= g
        add(a, v * 1.5, tv)
        fw = []
    if fw:
        t = last + beat
        while t < total - 0.5:
            add(a, jingle(rng), t); t += beat
    return a


def master(a):
    a = a / max(1e-6, np.sqrt(np.mean(a ** 2))) * 0.16
    return np.tanh(a * 1.4) / np.tanh(1.4) * 0.95


def main(src, ev_path, out):
    ev = json.load(open(ev_path))
    if ev["events"][0].get("style") == "sing":
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-i", os.path.join(os.path.dirname(os.path.abspath(__file__)), ev["events"][0].get("audio", "carolers.wav")),
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
        print("wrote", out); return
    if ev.get("mode") == "build":
        total = ev["frames"] / ev["fps"]; tmp = tempfile.mkdtemp()
        write_wav(f"{tmp}/a.wav", master((bounce_audio if ev["events"][0].get("style") == "bounce" else build_audio)(ev, total))[:int(total * SR)])
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-i", f"{tmp}/a.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", out], check=True)
        print("wrote", out, round(total, 2), "s"); return
    fps, nfr = ev["fps"], ev["frames"]
    fwd = nfr / fps
    rew = fwd / REWIND_SPEED
    total = fwd + rew
    rng = np.random.default_rng(11)
    a = np.zeros(int((total + 0.05) * SR))
    beat = 60.0 / {"wish": 176, "auld": 190}.get(ev.get("song"), 200)
    # sleigh bells on every beat while the song plays
    t_first, t_last = ev["events"][0]["t"], ev["events"][-1]["t"]
    t = t_first
    while t < t_last + beat:
        add(a, jingle(rng), t); add(a, jingle(rng, 0.04), t + beat / 2); t += beat
    for e in ev["events"]:
        add(a, bell(NOTE_HZ[e["note"]], amp=0.55), e["t"])
        add(a, shatter(rng, amp=0.42), e["t"] + 0.01)
    # rewind: reversed + sped-up copy of the shatter half, then a sparkle chord as the figure snaps back together
    fw = a[:int(fwd * SR)].copy()
    idx = np.arange(0, len(fw), REWIND_SPEED).astype(int)
    rv = fw[::-1][idx[idx < len(fw)]] * 0.5
    L = int(rew * SR)
    tt = np.arange(L) / SR
    swell = np.minimum(1, tt / rew) ** 2
    gl = sum(np.sin(2 * np.pi * (900 + 2600 * tt / rew) * k * tt) / k for k in (1, 2, 3)) * 0.05 * swell
    seg = np.zeros(L); seg[:min(L, len(rv))] += rv[:L]; seg += gl
    a[int(fwd * SR):int(fwd * SR) + L] += seg[:len(a) - int(fwd * SR)]
    for f in (1046.5, 1318.5, 1568.0):  # final 'ding' right at the loop point
        add(a, bell(f, 1.0, 0.22), total - 0.12)
    a = a / max(1e-6, np.sqrt(np.mean(a ** 2))) * 0.16  # RMS about -16 dBFS
    a = np.tanh(a * 1.4) / np.tanh(1.4) * 0.95  # soft limiter
    tmp = tempfile.mkdtemp()
    write_wav(f"{tmp}/a.wav", a[:int(total * SR)])
    vf = (f"[0:v]split[f][r];[r]reverse,setpts=PTS/{REWIND_SPEED},fps={fps}[rw];[f][rw]concat=n=2:v=1:a=0,"
          f"format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-i", f"{tmp}/a.wav", "-filter_complex", vf,
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out, round(total, 2), "s")


if __name__ == "__main__":
    main(*sys.argv[1:4])
