#!/usr/bin/env python3
"""Free speech-to-text with exact word timings (faster-whisper, local, no limits).

Setup (once per workspace; needs huggingface.co + *.hf.co allowed):
  pip install --break-system-packages faster-whisper
  model 'small' (~480 MB) is downloaded to /home/claude/work/whisper on first run.
Usage:
  python3 -I tools/transcribe.py AUDIO_OR_VIDEO [--lang ru|en|auto] [--model small|medium]
         [--offset 3.2] [--w 1080 --h 1920] [--out name]
Writes:
  name.words.json  [{"w":"слово","s":0.42,"e":0.71}, ...]
  name.srt         subtitles (≤ 2 words per cue, Shorts style)
  name.texts.json  ready-made edit60 "texts" entries (word-by-word captions,
                   shifted by --offset = where the audio starts in the edit)
Use it for the owner's own recorded voice, interviews, or to re-time TTS captions exactly.
"""
import argparse, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f'{int(h):02}:{int(m):02}:{int(s):02},{int((s % 1) * 1000):03}'

def main():
    a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('--lang', default='auto')
    a.add_argument('--model', default='small'); a.add_argument('--offset', type=float, default=0.0)
    a.add_argument('--w', type=int, default=1080); a.add_argument('--h', type=int, default=1920)
    a.add_argument('--out'); o = a.parse_args()
    out = o.out or o.src.rsplit('.', 1)[0]
    m = WhisperModel(o.model, device='cpu', compute_type='int8', download_root='/home/claude/work/whisper')
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', o.src, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768  # ffmpeg decode (bundled PyAV breaks)
    segs, info = m.transcribe(audio, language=None if o.lang == 'auto' else o.lang, word_timestamps=True,
                              vad_filter=True, beam_size=5)
    words = [{'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2)} for s in segs for w in s.words if w.word.strip()]
    json.dump(words, open(out + '.words.json', 'w'), ensure_ascii=False, indent=0)
    # 2-word chunks; break after punctuation or a long word
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 2 or len(w['w']) > 7 or w['w'][-1] in '.,!?…':
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    with open(out + '.srt', 'w') as f:
        for i, c in enumerate(chunks, 1):
            f.write(f"{i}\n{ts(c[0]['s'])} --> {ts(c[-1]['e'])}\n{' '.join(x['w'] for x in c)}\n\n")
    vert = o.h > o.w; SC = o.w / (1080 if vert else 1280); texts = []
    for i, c in enumerate(chunks):
        t0 = c[0]['s'] + o.offset
        t1 = (chunks[i + 1][0]['s'] if i + 1 < len(chunks) else c[-1]['e'] + 0.3) + o.offset
        t1 = min(t1, c[-1]['e'] + o.offset + 0.6)
        texts.append({'t0': round(t0, 2), 't1': round(t1, 2), 'text': ' '.join(x['w'] for x in c).upper().strip('.,'),
                      'size': int((92 if vert else 66) * SC), 'y': 0.62 if vert else 0.70})
    json.dump(texts, open(out + '.texts.json', 'w'), ensure_ascii=False, indent=1)
    print(f'lang={info.language} ({info.language_probability:.2f})  words={len(words)}  cues={len(chunks)}')
    print(' '.join(x['w'] for x in words))

if __name__ == '__main__':
    main()
