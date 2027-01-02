# Original music generator, several trending-style genres. No samples, no copyrighted material.
# usage: python3 -I music.py out.wav seconds genre seed
# genres: phonk, drill, jersey, synthwave, hyperpop, trap, dnb, funk, slowfunk (funk rendered 0.8x slower + lower + more reverb = 'slowed' edit style, 2027-01 trend), electro (own 80s electro/italo 'electro edit' style: four-on-floor, offbeat octave bass, arp — gameplay-clip trend 2027-01)
import numpy as np, sys
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 44100
out_path, dur, genre = sys.argv[1], float(sys.argv[2]), sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
SLOW = 1.0
if genre == 'slowfunk': genre = 'funk'; SLOW = 0.8; out_dur = dur; dur = dur * SLOW + 0.2
rng = np.random.default_rng(seed)
N = int(SR * dur) + SR
L = np.zeros(N); R = np.zeros(N)
def t(d): return np.arange(int(SR * d)) / SR
def add(sig, at, pan=0.0, gain=1.0):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def lp(x, fc):
    b, a = butter(2, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc):
    b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def env(x, a=0.005, r=0.1, d=None):
    n = len(x); e = np.ones(n); ai = max(1, int(a * SR)); e[:ai] = np.linspace(0, 1, ai)
    ri = min(n, int(r * SR)); e[-ri:] *= np.linspace(1, 0, ri)
    return x * e
def saw(f, d, det=0.0):
    x = t(d); ph = np.cumsum(np.full(len(x), f)) / SR
    s = 2 * (ph % 1) - 1
    if det:
        ph2 = np.cumsum(np.full(len(x), f * (1 + det))) / SR; s = 0.5 * s + 0.5 * (2 * (ph2 % 1) - 1)
    return s
def sq(f, d): x = t(d); return np.sign(np.sin(2 * np.pi * f * x))
def sine(f, d): return np.sin(2 * np.pi * f * t(d))
def noise(d): return rng.standard_normal(len(t(d)))
def kick(punch=1.0, d=0.4):
    x = t(d); f = 45 + 140 * punch * np.exp(-x * 35); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 6) * 0.95
def b808(fr, d, slide=None):
    x = t(d); f = np.full(len(x), fr)
    if slide: f = fr * (slide / fr) ** np.clip(x / min(d, 0.12), 0, 1)
    s = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)); return env(s, 0.003, 0.05) * np.exp(-x * 1.2) * 0.6
def snare(d=0.22, tone=200):
    x = t(d); return (hp(noise(d), 1500) * 0.6 + np.sin(2 * np.pi * tone * x) * 0.4) * np.exp(-x * 16) * 0.55
def clap():
    x = t(0.25); n = hp(noise(0.25), 1000); e = np.exp(-x * 20); e[:int(0.01*SR)] *= 0.6
    return n * e * 0.5
def hat(open_=False):
    d = 0.25 if open_ else 0.05; x = t(d); return hp(noise(d), 7000) * np.exp(-x * (12 if open_ else 80)) * 0.22
def cowbell(fr):
    d = 0.35; x = t(d); s = sq(fr, d) * 0.5 + sq(fr * 1.48, d) * 0.5
    return lp(s, 3500) * np.exp(-x * 9) * 0.22
def pluck(fr, d=0.25, bright=4000):
    return lp(saw(fr, d, 0.006), bright) * np.exp(-t(d) * 10) * 0.25
def pad(fr, d):
    s = sum(saw(fr * m, d, 0.004) for m in (1, 1.5, 2)) / 3; return env(lp(s, 1800), 0.3, 0.4) * 0.12
def reverb(x, amt=0.25, length=1.6):
    ir = rng.standard_normal(int(SR * length)) * np.exp(-np.arange(int(SR * length)) / SR * 3.5)
    ir = lp(ir, 5000); w = np.convolve(x, ir)[:len(x)]; w /= (np.max(np.abs(w)) + 1e-9)
    return x + w * amt * np.max(np.abs(x))

SCALES = {'minor': [0, 2, 3, 5, 7, 8, 10], 'phrygian': [0, 1, 3, 5, 7, 8, 10], 'harm': [0, 2, 3, 5, 7, 8, 11]}
cfg = {
    'phonk':     dict(bpm=(125, 140), scale='phrygian'),
    'drill':     dict(bpm=(140, 146), scale='harm'),
    'jersey':    dict(bpm=(140, 150), scale='minor'),
    'synthwave': dict(bpm=(96, 110),  scale='minor'),
    'hyperpop':  dict(bpm=(150, 165), scale='minor'),
    'trap':      dict(bpm=(130, 145), scale='minor'),
    'dnb':       dict(bpm=(170, 175), scale='minor'),
    'funk':      dict(bpm=(128, 134), scale='phrygian'),
    'electro':   dict(bpm=(122, 128), scale='minor'),  # Brazilian phonk / funk-style (2026 Shorts trend), own synthesis
}[genre]
bpm = rng.uniform(*cfg['bpm']); beat = 60 / bpm; st = beat / 4
root = 55 * 2 ** (rng.integers(0, 12) / 12)  # A1..G#2
sc = SCALES[cfg['scale']]
def note(deg, octv=0):
    o, d = divmod(deg, len(sc)); return root * 2 ** ((sc[d] + 12 * (o + octv)) / 12)
mel = [int(x) for x in rng.choice([0, 1, 2, 3, 4, 5, 6, 7], 8)]; mel[0] = 0
prog = [[0, 5, 3, 4], [0, 3, 5, 4], [0, 6, 5, 4], [0, 2, 5, 6]][rng.integers(0, 4)]
steps = int(dur / st) + 1
for k in range(steps):
    tm = k * st; s = k % 16; bar = k // 16; ch = prog[bar % 4]
    intro = tm < beat * 4  # first bar: lighter (hook text moment)
    if genre == 'phonk':
        if s in (0, 7, 10) and not intro: add(kick(1.2), tm)
        if s in (0, 10): add(b808(note(ch, 1), st * 5), tm)
        if s in (4, 12): add(snare(0.18, 180), tm, gain=0.9)
        if s % 2 == 1 or (s in (14, 15)): add(hat(), tm, 0.3)
        if s in (0, 3, 6, 8, 10, 13): add(cowbell(note(mel[(k // 2) % 8] + ch, 3)), tm, -0.2)
    elif genre == 'drill':
        if s in (0, 11) and not intro: add(kick(1.0), tm)
        if s in (0, 6, 11): add(b808(note(ch, 1), st * 4, slide=note(ch + (2 if s == 6 else 0), 1)), tm)
        if s in (6, 14): add(snare(0.22, 220), tm)
        if s % 3 == 0 or (s in (13, 15)): add(hat(), tm, 0.25)
        if s in (0, 4, 8, 12): add(pluck(note(mel[(k // 4) % 8] + ch, 3), 0.4, 2500), tm, -0.3)
    elif genre == 'jersey':
        if s in (0, 3, 6, 10, 12) and not intro: add(kick(1.1, 0.3), tm)
        if s in (4, 12): add(clap(), tm)
        if s % 2 == 1: add(hat(), tm, 0.2)
        if s in (0, 8): add(b808(note(ch, 1), st * 6), tm)
        if s in (0, 2, 5, 8, 11, 14): add(pluck(note(mel[(k // 2) % 8], 3), 0.2, 6000), tm, -0.25)
    elif genre == 'synthwave':
        if s in (0, 8) and not intro: add(kick(0.8), tm)
        if s in (4, 12): add(reverb(snare(0.3, 180), 0.4)[:int(0.6 * SR)], tm)
        if s % 2 == 0: add(hat(), tm, 0.3)
        add(lp(saw(note(ch, 1), st * 0.9), 900) * 0.25, tm)
        arp = [0, 2, 4, 7][s % 4]; add(pluck(note(ch + arp, 3), 0.22, 3500), tm, 0.3 if s % 2 else -0.3)
        if s == 0: add(pad(note(ch, 2), beat * 4), tm)
    elif genre == 'hyperpop':
        if s in (0, 4, 8, 10, 12) and not intro: add(kick(1.4, 0.25), tm)
        if s in (4, 12): add(clap(), tm)
        add(hat(), tm, 0.2, 0.7)
        if s % 2 == 0: add(sq(note(mel[(k // 2) % 8] + ch, 4), 0.12) * np.exp(-t(0.12) * 15) * 0.12, tm, -0.2)
        if s in (0, 6): add(b808(note(ch, 1), st * 6), tm)
    elif genre == 'trap':
        if s in (0, 9) and not intro: add(kick(1.0), tm)
        if s in (0, 9): add(b808(note(ch, 1), st * 6), tm)
        if s in (8,): add(clap(), tm)
        roll = (bar % 2 == 1 and s >= 12)
        add(hat(), tm, 0.2) if (s % 2 == 0 or roll) else None
        if roll: add(hat(), tm + st / 2, 0.2)
        if s in (0, 6, 12): add(pluck(note(mel[(k // 4) % 8] + ch, 3), 0.5, 2200), tm, -0.3)
    elif genre == 'dnb':
        if s in (0, 10) and not intro: add(kick(1.0, 0.3), tm)
        if s in (4, 12): add(snare(0.2, 210), tm)
        if s % 2 == 1: add(hat(), tm, 0.25)
        if s in (0, 6, 10): add(lp(saw(note(ch, 1), st * 2), 600) * 0.35, tm)
        if s == 0: add(pad(note(ch, 2), beat * 4), tm)
    elif genre == 'funk':
        # tamborzao-style groove: kick 0,3,6,10 + 808 hits, snappy claps, cowbell lead on off-steps, distorted
        if s in (0, 3, 6, 10) and not intro: add(np.tanh(kick(1.5, 0.3) * 2.5) * 0.8, tm)
        if s in (0, 6, 10): add(np.tanh(b808(note(ch, 1), st * 3) * 2.0) * 0.7, tm)
        if s in (4, 12, 14): add(clap(), tm, 0.1, 0.9 if s != 14 else 0.5)
        if s % 2 == 0: add(hat(), tm, 0.25, 0.6)
        if s in (1, 3, 6, 9, 11, 14): add(cowbell(note(mel[(k // 2) % 8] + ch, 3)), tm, -0.2, 1.1)
    elif genre == 'electro':
        if s % 4 == 0 and not intro: add(kick(1.1, 0.3), tm)
        if s in (4, 12): add(clap(), tm, 0.0, 0.8)
        if s % 4 == 2: add(hat(True), tm, 0.25, 0.7)
        add(lp(saw(note(ch, 1 if s % 2 == 0 else 2), st * 0.8, 0.004), 1400) * (0.22 if s % 2 else 0.16), tm)
        arp = [0, 2, 4, 7, 9, 7, 4, 2][s % 8]; add(pluck(note(ch + arp, 3), 0.18, 5000), tm, 0.35 if s % 2 else -0.35, 0.8)
        if s == 0: add(pad(note(ch, 2), beat * 4) * 0.8, tm)
# optional seasonal layer (env BELLS=1): own synthesized sleigh-bell shaker on 8ths + bright bell tones on bar starts
import os
if os.environ.get('BELLS'):
    def jingle():
        n = noise(0.09); y = np.zeros_like(n)
        for f in (6200, 7800, 9400): y += np.sin(2 * np.pi * f * t(0.09)) * n
        return env(hp(y, 5000), 0.002, 0.08) * 0.10
    def bell(fr):
        x = t(1.2); return (np.sin(2*np.pi*fr*x) + 0.5*np.sin(2*np.pi*fr*2.76*x) + 0.25*np.sin(2*np.pi*fr*5.4*x)) * np.exp(-x*3.5) * 0.18
    tm = 0.0; i = 0
    while tm < dur:
        add(jingle(), tm + rng.uniform(0, 0.008), 0.35 if i % 2 else -0.35, 1.0 if i % 2 == 0 else 0.6)
        if i % 8 == 0: add(bell(note(mel[(i // 8) % 8], 4)), tm, 0.2)
        tm += beat / 2; i += 1
mix = np.stack([L, R], 1)[:int(SR * dur)]
if SLOW != 1.0:
    from scipy.signal import resample
    mix = resample(mix, int(len(mix) / SLOW), axis=0)[:int(SR * out_dur)]
    mix = np.stack([reverb(mix[:, 0], 0.22, 2.2), reverb(mix[:, 1], 0.22, 2.2)], 1)
mix = np.stack([reverb(mix[:, 0], 0.12), reverb(mix[:, 1], 0.12)], 1)
fade = int(SR * 1.5); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix = np.tanh(mix * 1.4 / (np.max(np.abs(mix)) + 1e-9)) * 0.85
wavfile.write(out_path, SR, (mix * 32767).astype(np.int16))
print(genre, round(bpm), 'bpm')
