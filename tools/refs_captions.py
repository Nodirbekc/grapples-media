# build an edit60 spec with persistent header, chapter labels and word-by-word VO captions
# usage: python3 gen.py in.json out_spec.json
import json, sys
sys.path.insert(0, "/home/claude/grapples-media/tools")
from voice import synth
sp = json.load(open(sys.argv[1]))
H = sp.get("h", 1920); vert = H > sp.get("w", 1080); SC = sp.get("w", 1080) / (1080 if vert else 1280)
total = sum(b - a for _, a, b in sp["segs"])
end0 = total - sp["end"]["dur"]
texts = []
hd = sp.pop("header", None)
if hd:
    texts.append({"t0": 0, "t1": round(end0, 2), "text": hd, "size": int((64 if vert else 50) * SC), "y": 0.18 if vert else 0.20})
for c in sp.pop("chapters", []):
    texts.append({"t0": c[0], "t1": c[1], "text": c[2], "size": int((58 if vert else 44) * SC), "y": 0.80 if vert else 0.84})
for v in sp.get("vo", []):
    a, sr = synth(v["text"], v.get("voice", "am_puck"), v.get("style", "hype"), v.get("lang", "en-us"))
    dur = len(a) / sr
    words = v["text"].split()
    # 2-word chunks (1 if a word is long), time weighted by characters
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 2 or len(w) > 7 or w[-1] in ".,!?…":
            chunks.append(" ".join(cur)); cur = []
    if cur: chunks.append(" ".join(cur))
    L = sum(len(c) + 1 for c in chunks); t = v["t"] + 0.05
    for c in chunks:
        d = dur * (len(c) + 1) / L
        if t >= end0 - 0.05: break
        texts.append({"t0": round(t, 2), "t1": round(min(t + d, end0), 2),
                      "text": c.upper().strip(".,"), "size": int((92 if vert else 66) * SC), "y": 0.62 if vert else 0.70})
        t += d
    print(f'vo @{v["t"]}: {dur:.2f}s  "{v["text"]}"')
sp["texts"] = texts
json.dump(sp, open(sys.argv[2], "w"), indent=1)
print("total", round(total, 2), "end card from", round(end0, 2))
