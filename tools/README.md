# Promo pipeline (cloud)

1. Get the game: latest `claude/grapples-vNN.html` from the claude.ai project → save as game.html.
   Replace three.js CDN with local `npm i three@0.128.0` path, drop the Playgama bridge script → local.html.
2. Record: `python3 -I tools/rec.py <local.html> <outdir> <seconds> 540 960` (swap bot.js for bot_swing.js in rec.py for swing-focused footage)
   - tools/vt.js = virtual 30fps clock, tools/bot.js = scripted "director" (swing → rocket on spawned grunts → MG vs runners → swing).
3. Dedupe frames: `ffmpeg -i out/*.webm -vf "mpdecimate=hi=64*4:lo=64*2:frac=0.1,setpts=N/30/TB" -r 30 clip.mp4`
4. Music: `python3 -I tools/beat.py beat.wav <secs>` (original track, no copyright).
5. Edit 1080x1920 with drawtext (Inter Black/Bold), hook text first 3s, end card last 3.5s.
6. Commit to videos/, public URL = https://raw.githubusercontent.com/Nodirbekc/grapples-media/main/videos/<file>
7. Post via Windsor: YouTube upload_video, Instagram create_video_post.
8. tools/edit.py <spec.json> <out.mp4>: JSON spec editor (see strategy log 12-04 for the format); expects A.mp4/B.mp4 in /home/claude/work.
