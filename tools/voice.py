# Emotional voiceover with Kokoro TTS (Apache-2.0, local, offline).
# Setup once per machine (models from the official GitHub release, ~350 MB):
#   pip install --break-system-packages kokoro-onnx soundfile
#   mkdir -p /home/claude/work/kokoro && cd /home/claude/work/kokoro
#   curl -sLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
#   curl -sLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
# usage: python3 voice.py out.wav "text" [voice] [style] [lang]
# styles (emotion/timbre via speed + pitch + EQ + drive + space):
#   hype    — fast, bright, punchy, slightly higher pitch (trailers, challenges)
#   epic    — slower, deeper, big room (cinematic intros)
#   shock   — fast, higher, breathy top (reactions: "wait... WHAT?!")
#   whisper — quiet, soft, close, darker (suspense: "don't look down...")
#   cocky   — mid tempo, low-mid warmth, dry (answers to haters)
#   calm    — natural, light polish (dev-story)
# good voices: am_puck (young, energetic), am_michael (clear), am_fenrir (deep), am_onyx (dark),
#   bm_george / bm_fable (UK narrator), af_bella / af_nicole (female energetic / soft), af_heart (warm)
import sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, lfilter, resample
MD = os.environ.get("KOKORO_DIR", "/home/claude/work/kokoro")
STY = {
    "hype":    dict(speed=1.18, pitch=1.5,  hp=110, lp=11000, presence=1.6, drive=1.8, rev=0.06),
    "epic":    dict(speed=0.92, pitch=-2.5, hp=60,  lp=9000,  presence=1.1, drive=1.3, rev=0.22),
    "shock":   dict(speed=1.22, pitch=2.5,  hp=150, lp=12000, presence=1.8, drive=1.5, rev=0.08),
    "whisper": dict(speed=0.95, pitch=-0.5, hp=200, lp=6000,  presence=0.8, drive=1.0, rev=0.10, gain=0.6),
    "cocky":   dict(speed=1.05, pitch=-1.0, hp=80,  lp=10000, presence=1.3, drive=1.4, rev=0.03),
    "calm":    dict(speed=1.0,  pitch=0.0,  hp=80,  lp=11000, presence=1.2, drive=1.1, rev=0.05),
}
def bw(x, fc, sr, kind):
    b, a = butter(2, min(fc, 0.95 * sr / 2) / (sr / 2), kind); return lfilter(b, a, x)
def synth(text, voice="am_puck", style="hype", lang="en-us"):
    from kokoro_onnx import Kokoro
    st = STY.get(style, STY["calm"])
    k = Kokoro(os.path.join(MD, "kokoro-v1.0.onnx"), os.path.join(MD, "voices-v1.0.bin"))
    s, sr = k.create(text, voice=voice, speed=st["speed"], lang=lang)
    s = np.asarray(s, dtype=np.float64)
    if st["pitch"]:  # formant-ish pitch shift by resampling (also nudges tempo slightly: that's part of the energy)
        r = 2 ** (st["pitch"] / 12); s = resample(s, int(len(s) / r))
    s = bw(s, st["hp"], sr, "high"); s = bw(s, st["lp"], sr, "low")
    pres = bw(bw(s, 2500, sr, "high"), 5500, sr, "low"); s = s + pres * (st["presence"] - 1)
    s = np.tanh(s * st["drive"] / (np.max(np.abs(s)) + 1e-9)) / np.tanh(st["drive"])
    if st["rev"]:
        n = int(sr * 0.9); ir = np.random.default_rng(0).standard_normal(n) * np.exp(-np.arange(n) / sr * 6)
        w = np.convolve(s, bw(ir, 4000, sr, "low")); w = np.pad(w, (0, max(0, len(s) + n - len(w))))[:len(s) + n]; s = np.pad(s, (0, n)) + w / (np.max(np.abs(w)) + 1e-9) * st["rev"]
    s = s / (np.max(np.abs(s)) + 1e-9) * 0.95 * st.get("gain", 1.0)
    return s, sr
if __name__ == "__main__":
    out, text = sys.argv[1], sys.argv[2]
    voice = sys.argv[3] if len(sys.argv) > 3 else "am_puck"; style = sys.argv[4] if len(sys.argv) > 4 else "hype"
    lang = sys.argv[5] if len(sys.argv) > 5 else "en-us"
    s, sr = synth(text, voice, style, lang); sf.write(out, s.astype(np.float32), sr)
    print(out, round(len(s) / sr, 2), "s")
