"""Thin wrapper around the official Kaggle API (pip install kaggle).

  python kaggle_push.py dataset <dir> <user/slug>                 create or version a private dataset
  python kaggle_push.py run <kernel_dir> <user/slug> --wait --out <dir>
        push generate.py as a private GPU notebook (T4 x2, internet on), wait, download outputs

Needs KAGGLE_USERNAME and KAGGLE_API_TOKEN (kaggle CLI >= 1.8) in the environment.
"""
import json, os, subprocess, sys, time


def sh(cmd, check=True):
    print("+", cmd, flush=True)
    return subprocess.run(cmd, shell=True, check=check, capture_output=True, text=True)


def dataset(d, slug):
    meta = {"title": slug.split("/")[1], "id": slug, "licenses": [{"name": "CC0-1.0"}]}
    json.dump(meta, open(os.path.join(d, "dataset-metadata.json"), "w"))
    r = sh(f"kaggle datasets version -p {d} -m update --dir-mode zip", check=False)
    if r.returncode != 0:  # first time: create it (private by default)
        print(r.stdout, r.stderr)
        sh(f"kaggle datasets create -p {d} --dir-mode zip")
    time.sleep(30)  # let Kaggle finish processing the new version


def run(kdir, slug, wait, out):
    user = slug.split("/")[0]
    meta = {
        "id": slug, "title": slug.split("/")[1], "code_file": "generate.py",
        "language": "python", "kernel_type": "script", "is_private": True,
        "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": [f"{user}/hollyhop-jobs"], "competition_sources": [], "kernel_sources": [],
    }
    json.dump(meta, open(os.path.join(kdir, "kernel-metadata.json"), "w"), indent=1)
    sh(f"kaggle kernels push -p {kdir}")
    if not wait:
        return
    for _ in range(360):  # up to 6 h
        time.sleep(60)
        st = sh(f"kaggle kernels status {slug}", check=False).stdout
        print(st.strip(), flush=True)
        if "complete" in st.lower():
            break
        if "error" in st.lower() or "cancel" in st.lower():
            sh(f"kaggle kernels output {slug} -p {out}", check=False)
            sys.exit("Kaggle run failed: " + st)
    os.makedirs(out, exist_ok=True)
    sh(f"kaggle kernels output {slug} -p {out}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "dataset":
        dataset(a[1], a[2])
    elif a[0] == "run":
        run(a[1], a[2], "--wait" in a, a[a.index("--out") + 1] if "--out" in a else "raw")
