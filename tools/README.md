# Promo pipeline v2 (cloud) — 60 FPS, since 2026-12-09

USE tools/bot4.js + latest game (v16 since 12-12: + HOOK CHAIN counter, set Save.data.bestChain too; v15: height record; set Save.data.bestAlt in setup js to control the 🏆 value; Save.data.ctrlTip=1 hides the controls tip) (since 12-10. Options: S.rocket,every,crowd:['grunt','boss','mix','tank'],focus,nade,rlen,roof,pitch — 12-10 takes: dusk+pitch -0.32 gave the best high footage, owner: bot3 missed buildings and stayed near the ground). bot4 predicts every hook shot with the game's real projectile physics (0 misses in tests), anchors on roof edges and zips over them → flies 20–60 m high; S.rocket:true,every:200 = rockets fired down from height (readable). Its takes still drop to street level now and then → pick the high stretches (ev.json has 'yNN' height samples every 0.5 s). Old note: bot3.js (cinematic pilot: starts on the tallest roof, smooth rate-limited camera, hooks only real building tops ahead via raycast, releases on the upswing). Game copy for recording must expose internals: replace `window.__grp={goFull,` with `window.__grpx={rayWorld,boxes,releaseHook};window.__grp={goFull,`. Pass preroll 0.3 as the 8th arg of rec60.py. Owner 12-09 (2): jumpy multi-cut edits look weird → build each video from 1–2 LONG continuous shots (5–10 s), cut only on the beat; trim the first ~2.5 s (bot aims at sky).

VOICEOVER: tools/voice.py (Kokoro TTS, setup in its header; models live in /home/claude/work/kokoro, re-download each run). edit60 spec field "vo": [{"t":0.15,"text":"...","voice":"am_puck","style":"cocky"}], music is auto-ducked under the voice.

RULES (owner, 12-09): every video smooth **60 fps**, never less. Different music in every video (rotate genres). Show different game features (blade, rocket, boss, drones, focus slow-mo, grenade), not only swinging. Some videos in **16:9** too. Answer hate with proof (videos + game improvements).

1. Game: latest `claude/grapples-vNN.html` from the project (v13 = v12 + camera roll on swings + speed lines) → /home/claude/work/game.html; replace the three.js CDN with `file:///home/claude/work/node_modules/three/build/three.min.js` (`npm i three@0.128.0` in /home/claude/work).
2. Record (frame-stepped, exact 60 fps, ~0.27 s per frame → a 45 s take ≈ 12–13 min; run takes in the background with nohup, ONE at a time):
   `python3 tools/rec60.py <game.html> tools/bot2.js A.mp4 45 720 1280 "<setup js>"` (1280 720 for 16:9).
   Setup js example: `window.__SCN={plan:['swing','rocket','swing','blade','swing','boss'],seg:150,focus:true,nade:true}; window.__grp.Save.data.pets={hornet:3,bolt:3}; window.__grp.Save.data.petEq=['hornet','bolt']; window.__grp.startEndless(1)`
   plan modes: swing, mg, rocket, blade, boss (sniper mostly films walls → avoid). setEnvironment() BEFORE startEndless gets reset — call it after (e.g. in a setTimeout) if you want night/dusk.
   Writes A.mp4 + A.mp4.ev.json (frame events: hook/latch/mg/rocket/blade/kill/nade).
3. SFX: `python3 -I tools/sfx.py A.mp4.ev.json A_sfx.wav 45` then `ffmpeg -i A.mp4 -i A_sfx.wav -c:v copy -c:a aac -shortest A_s.mp4`.
4. Contact sheet: `ffmpeg -i A.mp4 -vf "fps=1,scale=144:-1,tile=9x5" -frames:v 1 sheet.png` → pick segments (avoid walls/dark).
4b. Captions/header/chapters: write name.in.json (segs, header, chapters, vo, music, end) → python3 tools/refs_captions.py in.json spec.json → edit60.
5. Edit: `python3 -I tools/edit60.py spec.json` (segments from *_s.mp4, hook text, end card, original music via tools/music.py genre+seed, crf 21). Music genres: phonk, drill, jersey, synthwave, hyperpop, trap, dnb, funk (Brazilian-phonk style) — never the same genre+seed twice in a row; log what was used.
6. Commit to videos/, public URL = https://raw.githubusercontent.com/Nodirbekc/grapples-media/main/videos/<file>
7. Post via Windsor: YouTube upload_video (1/day limit), Instagram create_video_post.
Old pipeline (rec.py/vt.js/bot*.js/beat.py/edit.py) = real-time capture at 6–9 fps → DO NOT USE.

THUMBNAILS / COVERS (free, replaces vidIQ generate_thumbnail): `python3 -I tools/thumb.py RAW_TAKE.mp4 --text "ЛЕТАЙ КАК|SPIDER-MAN" --hl SPIDER-MAN --badge "FREE GAME" --size both --out thumb` (fonts: `cd /home/claude/work && npm i @fontsource/anton @fontsource/oswald`). Feed RAW takes (*_s.mp4), not edited videos (their captions end up in the cover); 9:16 cover from a 9:16 take, 16:9 from a 16:9 take. Auto-picks the sharpest, most colorful frame; --t N to force a second.

NOT POSSIBLE FREE IN THIS SANDBOX (checked 2026-12-10): AI text-to-video (no GPU, 2 CPU); Whisper/Vosk speech-to-text (huggingface.co, openaipublic, alphacephei blocked by the session network — owner can allow huggingface.co in claude.ai Settings > Capabilities). YouTube/Google suggest are blocked from the shell too → keyword/trend research via WebSearch + Windsor analytics.

SPEECH-TO-TEXT (free, since 2026-12-10; owner allowed huggingface.co + *.hf.co): `pip install --break-system-packages faster-whisper`, then `python3 -I tools/transcribe.py VOICE.m4a --lang ru --offset 2.0 --w 1080 --h 1920 --out vo` → vo.words.json (exact word times), vo.srt, vo.texts.json (paste into edit60 spec "texts"). Model small (~480 MB) auto-downloads to /home/claude/work/whisper. ~10 s per 40 s clip on CPU; works under music. Use for the owner's own recorded voice or to re-time TTS captions exactly (refs_captions.py only estimates by character count).

NOTES 12-12: edit60 drawtext uses expansion=none ('%' now renders). Memory: only ONE chromium/swiftshader at a time (a 2nd one got OOM-killed). setEnvironment('neon') shows no visible change; dusk/night takes are very dark (YAVG 30–60) — prefer day/sunset. For 720p (tt) set end.size ≈58 or long end lines get cut.
