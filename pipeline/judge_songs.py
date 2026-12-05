import re, json, sys
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
ref = set(re.findall(r"[a-z']+", """jingle bells jingle all the way oh what fun it is to ride in a one horse open sleigh dashing through the snow
o'er the fields we go laughing all the way bells on bobtail ring making spirits bright what fun it is to ride and sing a sleighing song tonight
lights are on in hollyhop snow is falling never stop everybody sing along this is our christmas song"""))
out = {}
d = sys.argv[1]
for f in ["jingle_pop.wav", "jingle_pop2.wav", "jingle_swing.wav"]:
    segs, _ = m.transcribe(f"{d}/{f}", language="en", vad_filter=False)
    segs = list(segs); txt = " ".join(s.text for s in segs).lower()
    words = re.findall(r"[a-z']+", txt); hit = sum(1 for w in words if w in ref)
    out[f] = {"words": len(words), "match_pct": round(100 * hit / max(1, len(words))),
              "jingle_count": txt.count("jingle"), "first_vocal_s": round(segs[0].start, 1) if segs else None, "text": txt[:400]}
json.dump(out, open(f"{d}/judge.json", "w"), indent=1)
print("done")
