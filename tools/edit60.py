# 60 fps editor: python3 -I edit60.py spec.json
# spec: {"out":"x.mp4","w":1080,"h":1920,"segs":[["A_s.mp4",1.0,3.5],...],
#        "texts":[{"t0":0,"t1":2.5,"text":"LINE1\\nLINE2","size":84,"y":0.30}],
#        "music":{"genre":"phonk","seed":3,"vol":0.55},"sfx_vol":0.9,
#        "end":{"dur":2.6,"text":"PLAY FREE\\nlink in bio"},"crf":18,"maxbytes":0}
import json, sys, subprocess, os, tempfile
sp = json.load(open(sys.argv[1])); W, H = sp.get("w", 1080), sp.get("h", 1920)
TOOLS = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
tmp = tempfile.mkdtemp()
def esc(s): return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")
def run(c): subprocess.run(c, check=True)
inputs, fc, labels = [], [], []
for i, (src, a, b) in enumerate(sp["segs"]):
    inputs += ["-ss", str(a), "-t", str(b - a), "-i", src]
    fc.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps=60,setsar=1[v{i}];[{i}:a]aresample=44100,asetpts=PTS-STARTPTS[a{i}]")
    labels.append(f"[v{i}][a{i}]")
n = len(sp["segs"]); total = sum(b - a for _, a, b in sp["segs"])
fc.append("".join(labels) + f"concat=n={n}:v=1:a=1[vc][sfx]")
# text overlays
v = "[vc]"; k = 0
def text_filters(txt, t0, t1, size, y, box=True):
    out = []; lines = txt.split("\n"); lh = int(size * 1.18)
    y0 = int(H * y) - lh * len(lines) // 2
    for j, ln in enumerate(lines):
        out.append(f"drawtext=fontfile={FONT}:expansion=none:text='{esc(ln)}':fontsize={size}:fontcolor=white:borderw={max(4,size//12)}:bordercolor=black@0.9:"
                   f"x=(w-text_w)/2:y={y0 + j*lh}:enable='between(t,{t0},{t1})'")
    return out
flt = []
for tx in sp.get("texts", []):
    flt += text_filters(tx["text"], tx["t0"], tx["t1"], tx.get("size", 84), tx.get("y", 0.3))
end = sp.get("end")
if end:
    e0 = total - end["dur"]
    flt.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.55:t=fill:enable='gte(t,{e0})'")
    flt += text_filters(end["text"], e0, total + 1, end.get("size", 92), end.get("y", 0.45))
fc.append("[vc]" + (",".join(flt) if flt else "null") + "[vo]")
# music
m = sp.get("music")
mus = os.path.join(tmp, "m.wav")
subprocess.run(["python3", "-I", os.path.join(TOOLS, "music.py"), mus, str(total + 0.5), m.get("genre", "phonk"), str(m.get("seed", 0))], check=True, env=dict(os.environ, **({"BELLS": "1"} if m.get("bells") else {})))
inputs += ["-i", mus]
vos = sp.get("vo", [])
if vos:
    import numpy as np, soundfile as sf
    sys.path.insert(0, TOOLS); from voice import synth
    SRV = 24000; track = np.zeros(int(SRV * (total + 1)))
    for v_ in vos:
        a_, sr_ = synth(v_["text"], v_.get("voice", "am_puck"), v_.get("style", "hype"), v_.get("lang", "en-us"))
        i_ = int(v_["t"] * SRV); j_ = min(len(track), i_ + len(a_)); track[i_:j_] += a_[:j_ - i_] * v_.get("gain", 1.0)
    vop = os.path.join(tmp, "vo.wav"); sf.write(vop, track.astype(np.float32), SRV); inputs += ["-i", vop]
    fc.append(f"[{n+1}:a]aresample=44100,volume={sp.get('vo_vol',1.5)},asplit=2[vo1][vo2];[{n}:a]volume={m.get('vol',0.55)}[mu0];[mu0][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=250[mu];[sfx]volume={sp.get('sfx_vol',0.9)}[sx];[mu][sx][vo2]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[ao]")
else:
    fc.append(f"[{n}:a]volume={m.get('vol',0.55)}[mu];[sfx]volume={sp.get('sfx_vol',0.9)}[sx];[mu][sx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[ao]")
crf = sp.get("crf", 18)
cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[vo]", "-map", "[ao]", "-t", str(total),
       "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "60",
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sp["out"]]
run(cmd)
mb = sp.get("maxbytes", 0)
if mb and os.path.getsize(sp["out"]) > mb:
    br = int(mb * 8 / total * 0.93) - 192000
    t2 = sp["out"] + ".tmp.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", sp["out"], "-c:v", "libx264", "-b:v", str(br), "-maxrate", str(br), "-bufsize", str(br * 2),
         "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "60", "-c:a", "copy", "-movflags", "+faststart", t2])
    os.replace(t2, sp["out"])
print(sp["out"], round(total, 2), "s", os.path.getsize(sp["out"]) // 1024, "KB")
