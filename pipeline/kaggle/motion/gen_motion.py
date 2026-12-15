"""Kaggle GPU job (pushed by the kaggle-lab workflow with which=motion): renders the 3D 'ornament figure'
loops with Blender Cycles on the T4s. Scene code: pipeline/ornaments/scene.py (fetched from GitHub).
Output: /kaggle/working/motion/<shape>.mp4 (shatter half, silent) + <shape>_events.log (note timings, JSON)."""
import glob, json, os, shutil, subprocess, sys, tarfile, threading, time, urllib.request

SHAPES = ["santa"]  # quick batch: post today; the other 9 follow in the next run
SAMPLES = 16
SCALE = "0.6667"  # 720x1280, upscaled to 1080x1920 when encoding
REPO_RAW = "https://raw.githubusercontent.com/naps-boy/ai-revenue-os/main/pipeline/ornaments/scene.py"
OUT = "/kaggle/working/motion"; os.makedirs(OUT, exist_ok=True)
WORK = "/kaggle/temp"; os.makedirs(WORK, exist_ok=True)
t0 = time.time()


def log(*a):
    print(round(time.time() - t0), "s |", *a, flush=True)


urllib.request.urlretrieve(REPO_RAW + f"?t={int(t0)}", f"{WORK}/scene.py")
log("scene.py fetched", os.path.getsize(f"{WORK}/scene.py"), "bytes")

# Blender: portable Linux build (bundled Python, CUDA/OptiX kernels included)
BL = None
for ver in ["4.5.5", "4.5.4", "4.5.3", "4.5.2", "4.5.1", "4.5.0", "4.2.12", "4.2.9"]:
    url = f"https://download.blender.org/release/Blender{ver.rsplit('.', 1)[0]}/blender-{ver}-linux-x64.tar.xz"
    try:
        log("download", url)
        urllib.request.urlretrieve(url, f"{WORK}/bl.tar.xz")
        with tarfile.open(f"{WORK}/bl.tar.xz") as t:
            t.extractall(WORK)
        BL = glob.glob(f"{WORK}/blender-{ver}-linux-x64/blender")[0]
        break
    except Exception as e:
        log("failed", ver, repr(e)[:120])
assert BL, "no blender"
os.remove(f"{WORK}/bl.tar.xz")
for lib in ("libxrender1", "libxi6", "libxkbcommon0", "libsm6", "libxxf86vm1", "libgl1"):
    subprocess.run(["bash", "-c", f"dpkg -s {lib} >/dev/null 2>&1 || (apt-get install -y -qq {lib} >/dev/null 2>&1)"])
log("blender ready", BL)
subprocess.run(["nvidia-smi", "-L"])


def render_chunk(shape, gpu, lo, hi):
    fr = f"{WORK}/frames_{shape}"
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), REQUIRE_GPU="1")
    with open(f"{OUT}/{shape}_{lo}_render.log", "w") as lf:
        p = subprocess.Popen([BL, "-b", "--python-exit-code", "1", "-P", f"{WORK}/scene.py", "--",
                              "--shape", shape, "--out", fr, "--samples", str(SAMPLES), "--scale", SCALE,
                              "--frames", f"{lo}-{hi}"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in p.stdout:
            lf.write(line)
            if any(k in line for k in ("render device", " frame ", "done ", "Error", "Traceback")):
                log(shape, lo, line.strip()[:160])
        p.wait()
    if p.returncode != 0:
        log("RENDER FAILED", shape, lo)


def encode(shape):
    fr = f"{WORK}/frames_{shape}"
    if not os.path.exists(f"{fr}/events.json"):
        log("no frames", shape); return
    shutil.copy(f"{fr}/events.json", f"{OUT}/{shape}_events.log")
    n = json.load(open(f"{fr}/events.json"))["frames"]
    missing = [f for f in range(n) if not os.path.exists(f"{fr}/f{f:04d}.png")]
    if missing:
        log("MISSING FRAMES", shape, len(missing)); return
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "30", "-i", f"{fr}/f%04d.png",
                    "-vf", "scale=1080:1920:flags=lanczos", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p",
                    f"{OUT}/{shape}.mp4"], check=False)
    log("done", shape, os.path.getsize(f"{OUT}/{shape}.mp4") if os.path.exists(f"{OUT}/{shape}.mp4") else "NO MP4")


ngpu = max(1, len([l for l in subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout.splitlines() if "GPU" in l]))
NFR = 330  # frames per figure (scene.py: lead + 26 notes + tail at 30 fps)
queue = []
for s in SHAPES:  # every figure is split across all GPUs, so figures finish one after another
    step = -(-NFR // ngpu)
    for k in range(ngpu):
        queue.append((s, k * step, min(NFR, (k + 1) * step) - 1))
lock = threading.Lock()


def worker(gpu):
    while True:
        with lock:
            if not queue:
                return
            s, lo, hi = queue.pop(0)
        log("gpu", gpu, "start", s, lo, hi)
        render_chunk(s, gpu, lo, hi)


ths = [threading.Thread(target=worker, args=(g,)) for g in range(ngpu)]
[t.start() for t in ths]; [t.join() for t in ths]
for s in SHAPES:
    encode(s)
log("all done", sorted(os.listdir(OUT)))
