"""Assemble final vertical videos from Kaggle outputs (CPU only; runs on GitHub Actions).

For each video in jobs.json:
  1. narration -> speech with Kokoro TTS (Apache-2.0), one fixed voice for the brand
  2. each shot: video clip (stretched to the narration length) or still image (slow zoom)
  3. captions = the narration text itself (we already know it, so no speech-to-text needed)
  4. hook text on screen for the first 2 s
  5. background music (royalty-free file from assets/music/, ducked under the voice)
Output: dist/<video_id>.mp4  (1080x1920, H.264, AAC) + dist/<video_id>.json (caption, tags, labels)

Usage: python assemble.py jobs.json raw_dir dist_dir
Needs: ffmpeg, espeak-ng (apt) ; pip install kokoro soundfile numpy
"""
import json, os, subprocess, sys, glob, random, shlex

VOICE = os.environ.get("TTS_VOICE", "bf_emma")   # Kokoro British female storyteller voice
W, H = 1080, 1920
MIN_SHOT = 3.0      # seconds; shots without narration
FONT = os.environ.get("CAPTION_FONT", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def run(cmd):
    print("+", cmd[:200], flush=True)
    subprocess.run(cmd, shell=True, check=True)


def duration(path):
    out = subprocess.check_output(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {shlex.quote(path)}", shell=True)
    return float(out.strip() or 0)


_tts = None
def tts(text, path):
    global _tts
    import soundfile as sf, numpy as np
    if _tts is None:
        from kokoro import KPipeline
        _tts = KPipeline(lang_code="b")  # b = British English
    audio = [a for _, _, a in _tts(text, voice=VOICE, speed=0.92)]
    sf.write(path, np.concatenate(audio), 24000)
    return duration(path)


def esc(t):  # ffmpeg drawtext escaping
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")


def wrap(t, n=28):
    words, lines, cur = t.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return "\n".join(lines)


def shot_clip(src, kind, secs, out):
    """Make one 1080x1920 shot of exactly `secs` seconds."""
    if kind == "V":
        src_d = max(duration(src), 0.1)
        speed = src_d / secs  # slow down (<1) or speed up to fit the narration
        run(f"ffmpeg -y -v error -i {shlex.quote(src)} -vf \"setpts=PTS/{speed:.4f},scale={W}:{H}:flags=lanczos,fps=30\" "
            f"-t {secs:.2f} -an -c:v libx264 -preset veryfast -crf 20 {shlex.quote(out)}")
    else:  # still image -> slow Ken Burns zoom
        frames = int(secs * 30)
        z = random.choice(["min(zoom+0.0008,1.15)", "if(eq(on,1),1.15,max(zoom-0.0008,1.0))"])
        run(f"ffmpeg -y -v error -loop 1 -i {shlex.quote(src)} -vf \"scale={W*2}:{H*2},zoompan=z='{z}':d={frames}:"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps=30\" -t {secs:.2f} -c:v libx264 -preset veryfast -crf 20 {shlex.quote(out)}")


def assemble(v, raw, dist, music_dir="assets/music"):
    vid = v["id"]; work = os.path.join(dist, "_work", vid); os.makedirs(work, exist_ok=True)
    parts, voice_parts, caps, t = [], [], [], 0.0
    for i, s in enumerate(v["shots"], 1):
        src = os.path.join(raw, vid, f"shot_{i:02d}." + ("mp4" if s["type"] == "V" else "png"))
        if not os.path.exists(src):
            print("missing", src); return None
        if s["narration"]:
            wav = os.path.join(work, f"n{i}.wav"); d = tts(s["narration"], wav) + 0.4
            voice_parts.append((wav, t)); caps.append((t, t + d, s["narration"]))
        else:
            d = MIN_SHOT
        p = os.path.join(work, f"s{i}.mp4"); shot_clip(src, s["type"], d, p); parts.append(p); t += d
    lst = os.path.join(work, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    silent = os.path.join(work, "silent.mp4")
    run(f"ffmpeg -y -v error -f concat -safe 0 -i {lst} -c copy {silent}")
    # text overlays: hook (0-2 s) + captions
    draws = [f"drawtext=fontfile={FONT}:expansion=none:text='{esc(wrap(v['hook'], 20))}':fontsize=72:fontcolor=white:borderw=6:bordercolor=black@0.8:"
             f"x=(w-text_w)/2:y=h*0.12:enable='between(t,0,2)'"]
    for a, b, txt in caps:
        draws.append(f"drawtext=fontfile={FONT}:expansion=none:text='{esc(wrap(txt))}':fontsize=54:fontcolor=white:borderw=5:bordercolor=black@0.8:"
                     f"line_spacing=10:x=(w-text_w)/2:y=h*0.72:enable='between(t,{a:.2f},{b:.2f})'")
    # audio: voice clips at their offsets + music bed
    music = sorted(glob.glob(os.path.join(music_dir, "*.mp3")))
    inputs = f"-i {silent} " + "".join(f"-i {shlex.quote(w)} " for w, _ in voice_parts)
    amix, labels = [], []
    for k, (_, off) in enumerate(voice_parts, 1):
        amix.append(f"[{k}:a]adelay={int(off*1000)}|{int(off*1000)}[v{k}]"); labels.append(f"[v{k}]")
    if music:
        inputs += f"-stream_loop -1 -i {shlex.quote(random.choice(music))} "
        m = len(voice_parts) + 1
        amix.append(f"[{m}:a]volume={'0.12' if voice_parts else '0.5'},atrim=0:{t:.2f}[m]"); labels.append("[m]")
    final = os.path.join(dist, f"{vid}.mp4")
    vf = ",".join(draws)
    if labels:
        fc = ";".join(amix) + f";{''.join(labels)}amix=inputs={len(labels)}:normalize=0[a];[0:v]{vf}[vo]"
        run(f"ffmpeg -y -v error {inputs} -filter_complex \"{fc}\" -map [vo] -map [a] -t {t:.2f} "
            f"-c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart {final}")
    else:
        run(f"ffmpeg -y -v error -i {silent} -vf \"{vf}\" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p {final}")
    meta = {k: v[k] for k in ("id", "date", "slot", "title", "caption", "hashtags", "ai_label", "made_for_kids")}
    meta["file"] = final; meta["seconds"] = round(t, 1)
    json.dump(meta, open(os.path.join(dist, f"{vid}.json"), "w"), indent=2, ensure_ascii=False)
    return final


if __name__ == "__main__":
    jobs, raw, dist = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(dist, exist_ok=True)
    done = [assemble(v, raw, dist) for v in json.load(open(jobs))]
    print(f"assembled {sum(1 for d in done if d)}/{len(done)}")
