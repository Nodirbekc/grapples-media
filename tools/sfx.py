# Synthesize a gameplay SFX track from the bot's event log (frame-accurate, 60 fps).
# usage: python3 -I sfx.py events.json out.wav seconds [start_frame] [speed]
import numpy as np, sys, json
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 44100
ev = json.load(open(sys.argv[1])); out = sys.argv[2]; dur = float(sys.argv[3])
f0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
rng = np.random.default_rng(1)
N = int(SR * dur); y = np.zeros(N)
def t(d): return np.arange(int(SR * d)) / SR
def lp(x, fc): b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc): b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def nz(d): return rng.standard_normal(len(t(d)))
def mg():
    x = t(0.09); return (lp(nz(0.09), 3000) * 0.7 + np.sin(2 * np.pi * 110 * x) * 0.5) * np.exp(-x * 45) * 0.35
def sniper():
    x = t(0.9); boom = lp(nz(0.9), 2500) * np.exp(-x * 7) * 0.8
    crack = hp(nz(0.9), 3000) * np.exp(-x * 60) * 0.6
    return (boom + crack + np.sin(2 * np.pi * 60 * x) * np.exp(-x * 9) * 0.6) * 0.6
def rocket():
    x = t(0.6); f = 300 * np.exp(-x * 3) + 80
    return (lp(nz(0.6), 1200) * np.exp(-x * 4) * 0.7 + np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 5) * 0.3) * 0.5
def boom():
    x = t(1.2); return (lp(nz(1.2), 700) * np.exp(-x * 4) + np.sin(2 * np.pi * (40 + 40 * np.exp(-x * 10)) * x) * np.exp(-x * 5)) * 0.55
def blade():
    x = t(0.25); f = 900 + 2200 * x / 0.25
    return (hp(nz(0.25), 2000) * np.sin(np.pi * x / 0.25) * 0.4 + np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 14) * 0.15) * 0.5
def hook():
    x = t(0.3); f = 1800 * np.exp(-x * 8) + 400
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15 + hp(nz(0.3), 4000) * 0.1) * np.exp(-x * 9)
def latch():
    x = t(0.15); return (np.sin(2 * np.pi * 1300 * x) + 0.5 * np.sin(2 * np.pi * 2600 * x)) * np.exp(-x * 40) * 0.18
def kill():
    x = t(0.18); return (np.sin(2 * np.pi * 1760 * x) * 0.5 + np.sin(2 * np.pi * 2640 * x) * 0.3) * np.exp(-x * 25) * 0.22
def nade():
    x = t(0.2); return hp(nz(0.2), 1500) * np.exp(-x * 20) * 0.2
S = {'mg': mg, 'sniper': sniper, 'rocket': rocket, 'blade': blade, 'hook': hook, 'latch': latch, 'kill': kill, 'nade': nade}
last = {}
for fr, kind in ev:
    tm = (fr - f0) / 60
    if tm < 0 or tm >= dur or kind not in S: continue
    if kind == 'mg' and tm - last.get('mg', -1) < 0.06: continue
    last[kind] = tm
    s = S[kind]()
    i = int(tm * SR); j = min(N, i + len(s)); y[i:j] += s[:j - i]
    if kind == 'rocket':
        s2 = boom(); i = int((tm + 0.35) * SR); j = min(N, i + len(s2))
        if i < N: y[i:j] += s2[:j - i]
y = np.tanh(y * 1.5) * 0.8
wavfile.write(out, SR, (y * 32767).astype(np.int16))
print('sfx events', len(ev))
