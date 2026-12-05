import json, sys, subprocess, os
spec = json.load(open(sys.argv[1])); out = sys.argv[2]; W = '/home/claude/work'
F = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
tt = spec.get('tt', False); S = 2 if not tt else 4/3  # scale factor from 540 base... text coords in 1080 space
segs = spec['segs']; dur = sum(e - s for _, s, e in segs)
tmp = out + '.d'; os.makedirs(tmp, exist_ok=True)
fc = []; ins = ['-i', W + '/A.mp4', '-i', W + '/B.mp4']
for i, (src, s, e) in enumerate(segs):
    fc.append(f"[{0 if src=='A' else 1}:v]trim={s}:{e},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,setsar=1[s{i}]")
fc.append(''.join(f'[s{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=1:a=0[c]')
dt = []; k = 0
def txt(t, t0, t1, y, size, color, box=True):
    global k
    p = f'{tmp}/t{k}.txt'; open(p, 'w').write(t); k += 1
    b = ':box=1:boxcolor=black@0.45:boxborderw=18' if box else ''
    return f"drawtext=fontfile={F}:textfile={p}:fontsize={size}:fontcolor={color}:x=(w-text_w)/2:y={y}:borderw=4:bordercolor=black{b}:enable='between(t,{t0},{t1})'"
for t, t0, t1, y, size, color in spec.get('texts', []):
    dt.append(txt(t, t0, t1, y, size, color))
if spec.get('count'):
    n = spec['count']
    p = f'{tmp}/cnt.txt'
    dt.append(f"drawtext=fontfile={F}:text='%{{eif\\:max(0\\,min({n}\\,ceil({n}+0.4-t)))\\:d}}':fontsize=260:fontcolor=white:borderw=10:bordercolor=black:x=(w-text_w)/2:y=1150:enable='between(t,0.4,{n+0.4})'")
if spec.get('end'):
    e0 = dur - 3
    dt.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.6:t=fill:enable='gte(t,{e0})'")
    y = 700
    for t, size, color in spec['end']:
        dt.append(txt(t, e0, dur + 1, y, size, color, box=False)); y += int(size * 1.5)
chain = '[c]' + ','.join(dt) + (',scale=720:1280' if tt else '') + '[v]' if dt else '[c]copy[v]'
fc.append(chain)
bpm, sh, seed = spec['music']
subprocess.run(['python3', '-I', '/home/claude/grapples-media/tools/beat.py', f'{tmp}/b.wav', str(dur + 0.5), str(bpm), str(sh), str(seed)], check=True)
ins += ['-i', f'{tmp}/b.wav']
venc = ['-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30']
if tt:
    kb = int(3.3 * 8 * 1024 / dur) - 130
    venc += ['-b:v', f'{kb}k', '-maxrate', f'{kb}k', '-bufsize', f'{kb*2}k']
else:
    venc += ['-crf', '20']
cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '2:a', '-t', str(dur)] + venc + ['-c:a', 'aac', '-b:a', '128k', '-af', f'afade=t=out:st={dur-0.6}:d=0.6', '-movflags', '+faststart', out]
subprocess.run(cmd, check=True)
print(out, round(dur, 2), os.path.getsize(out) // 1024, 'KB')
