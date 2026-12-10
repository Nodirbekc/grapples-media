#!/usr/bin/env python3
"""Free thumbnail / cover generator (replaces vidIQ generate_thumbnail).

Picks the best frame of a video (sharp, colorful, not dark) or a given time,
crops to 16:9 (YouTube) and/or 9:16 (Shorts/Reels cover), punches up color,
adds a vignette, big outlined text (RU+EN) with highlighted words and an optional badge.

Setup (once per workspace):  cd /home/claude/work && npm i @fontsource/anton @fontsource/oswald
Usage:
  python3 -I tools/thumb.py VIDEO --text "FLY LIKE|SPIDER-MAN" --hl SPIDER-MAN --badge "FREE GAME" --size both --out thumb
  options: --t 12.5 (exact second, default auto), --top (text at top), --frames 30 (candidates for auto)
Writes thumb_16x9.jpg (1280x720) and/or thumb_9x16.jpg (1080x1920) + thumb_pick.txt (chosen time).
"""
import argparse, os, re, subprocess, tempfile, json
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat

FD = '/home/claude/work/node_modules/@fontsource/'
FONT_LAT = FD + 'anton/files/anton-latin-400-normal.woff2'
FONT_CYR = FD + 'oswald/files/oswald-cyrillic-700-normal.woff2'
YEL, WHITE, RED = (255, 221, 0), (255, 255, 255), (230, 30, 40)

def dur(v):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', v], capture_output=True, text=True).stdout
    return float(json.loads(o)['format']['duration'])

def frame(v, t, path):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', v, '-frames:v', '1', '-q:v', '2', path], check=True)
    return Image.open(path).convert('RGB')

def score(im):
    sm = im.resize((320, int(320 * im.height / im.width)))
    edges = ImageStat.Stat(sm.convert('L').filter(ImageFilter.FIND_EDGES)).var[0] ** 0.5
    sat = ImageStat.Stat(sm.convert('HSV')).mean[1]
    lum = ImageStat.Stat(sm.convert('L')).mean[0]
    return edges * 1.0 + sat * 0.35 - max(0, 70 - lum) * 2 - max(0, lum - 200) * 2

def pick(v, n, tmp):
    d = dur(v); best = (-1e9, None, None)
    for i in range(n):
        t = 1.0 + (d - 2.0) * i / max(1, n - 1)
        im = frame(v, t, os.path.join(tmp, f'c{i}.jpg')); s = score(im)
        if s > best[0]: best = (s, t, im)
    return best[1], best[2]

def crop(im, W, H):
    r = W / H
    if im.width / im.height > r:
        w = int(im.height * r); x = (im.width - w) // 2; im = im.crop((x, 0, x + w, im.height))
    else:
        h = int(im.width / r); y = (im.height - h) // 2; im = im.crop((0, y, im.width, y + h))
    return im.resize((W, H), Image.LANCZOS)

def grade(im):
    im = ImageEnhance.Color(im).enhance(1.35); im = ImageEnhance.Contrast(im).enhance(1.15)
    im = ImageEnhance.Sharpness(im).enhance(1.4)
    W, H = im.size; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    d.ellipse((-W * .25, -H * .25, W * 1.25, H * 1.25), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(min(W, H) * .18))
    return Image.composite(im, Image.new('RGB', (W, H), (0, 0, 0)), m)

def font(word, px):
    return ImageFont.truetype(FONT_CYR if re.search('[А-Яа-яЁё]', word) else FONT_LAT, px)

def text_block(im, lines, hl, top):
    W, H = im.size; d = ImageDraw.Draw(im)
    px = int(min(W * 0.15, H * 0.16 if W > H else W * 0.17)); stroke = max(4, px // 11)
    rows = []
    for ln in lines:
        while True:
            ws = ln.split(); widths = [d.textlength(w + ' ', font=font(w, px)) for w in ws]
            if sum(widths) < W * 0.92 or px < 30: break
            px = int(px * 0.92); stroke = max(4, px // 11)
        rows.append((ws, widths))
    lh = int(px * 1.12); y = int(H * 0.06) if top else int(H - lh * len(rows) - H * 0.07)
    for ws, widths in rows:
        widths = [d.textlength(w + ' ', font=font(w, px)) for w in ws]
        x = (W - sum(widths) + d.textlength(' ', font=font('a', px))) / 2
        for w, wd in zip(ws, widths):
            col = YEL if w.strip('!?.,').upper() in hl else WHITE
            d.text((x + stroke, y + stroke * 1.5), w, font=font(w, px), fill=(0, 0, 0))  # drop shadow
            d.text((x, y), w, font=font(w, px), fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))
            x += wd
        y += lh

def badge(im, txt, top):
    W, H = im.size; d = ImageDraw.Draw(im); px = int(min(W, H) * 0.065); f = font(txt, px)
    tw = d.textlength(txt, font=f); pad = px * 0.35
    x, y = W * 0.04, (H * 0.80 if top else H * 0.04)
    d.rounded_rectangle((x, y, x + tw + pad * 2, y + px * 1.35), radius=px * 0.25, fill=RED)
    d.text((x + pad, y + px * 0.1), txt, font=f, fill=WHITE)

def main():
    a = argparse.ArgumentParser(); a.add_argument('video'); a.add_argument('--text', default='')
    a.add_argument('--hl', default=''); a.add_argument('--badge', default=''); a.add_argument('--t', type=float)
    a.add_argument('--size', default='both', choices=['16x9', '9x16', 'both']); a.add_argument('--top', action='store_true')
    a.add_argument('--frames', type=int, default=30); a.add_argument('--out', default='thumb'); o = a.parse_args()
    tmp = tempfile.mkdtemp()
    if o.t is None: t, im = pick(o.video, o.frames, tmp)
    else: t, im = o.t, frame(o.video, o.t, os.path.join(tmp, 'f.jpg'))
    hl = {w.upper() for w in o.hl.split(',') if w} | {w.upper() for h in o.hl.split(',') for w in h.split()}
    lines = [l.upper() for l in o.text.split('|') if l]
    sizes = {'16x9': [(1280, 720)], '9x16': [(1080, 1920)], 'both': [(1280, 720), (1080, 1920)]}[o.size]
    for W, H in sizes:
        out = grade(crop(im, W, H))
        if lines: text_block(out, lines, hl, o.top)
        if o.badge: badge(out, o.badge.upper(), o.top)
        p = f'{o.out}_{"16x9" if W > H else "9x16"}.jpg'; out.save(p, quality=92); print(p)
    open(o.out + '_pick.txt', 'w').write(f'{t:.2f}\n'); print('frame at', round(t, 2), 's')

if __name__ == '__main__':
    main()
