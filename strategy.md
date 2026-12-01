# Grapples promo strategy (living doc, updated by the daily task)

## Data as of 2026-12-01 (Windsor, last 30d)
### Instagram (grapples.game)
| Date (UTC) | Reel | Views | Avg watch | Skip <3s |
|---|---|---|---|---|
| 11-23 14:56 | "I made a 3D browser shooter with a grappling hook" (EN, 19s) | **1204** | 13.1s | 34% |
| 11-23 14:58 | same, RU caption | 244 | 7.4s | 40% |
| 11-24 15:26 | "Added a grappling hook… can't stop swinging" (8s) | 158 | 4.4s | 44% |
| 11-25 17:25 | wave-10 phone clip, NO caption | 24 | 3.3s | 90% |
| 11-27 17:13 | "1 hook. 30 enemies. 1 rocket." (14s) | 117 | 4.5s | 65% |
| 11-30 15:01 | short01 "1 hook. 1 rocket." (22s) | 130 | 6.9s | 66% |

### YouTube Shorts (Grapples)
| Date (UTC) | Short | Views |
|---|---|---|
| 11-24 18:08 | POV: you added a grappling hook to your shooter (9s) | **428** |
| 11-28 14:00 | 1 HP vs 14 enemies… then my squad arrived | 113 |
| 11-26 14:00 | 30 enemies vs 1 rocket launcher | 111 |
| 11-25 14:00 | Can you survive wave 10? (phone) | 93 |
| 11-29 14:00 | Pick the next skin: A, B or C? | 90 |
| 11-30 15:27 | short01 "1 hook. 1 rocket. How many…" (owner upload) | 90 |
| 12-01 15:00 | POV: your shooter has a GRAPPLING HOOK (scheduled via Studio, V-6t5zQoxFE) | pending |
| 11-27 14:00 | How did I do this? | 89 |
| 11-24 18:06 | Сделал свою 3D-стрелялку (RU) | 15 |
| 11-24 18:04 | I made a 3D browser shooter (EN) | 13 |

## What works so far
- Rocket/ground footage (11-27, 11-30) = ~65% skip on IG vs 34–44% for grappling-hook dev-story reels. Lead with the hook/swing, not rockets.
- Solo-dev story framing ("I made… / I added a grappling hook…") is the top hook on BOTH platforms. Keep it in rotation.
- The grappling hook must be visible in the first second. Static or wall shots = skip.
- English beats Russian everywhere. Post in English.
- A reel with no caption died (90% skip on IG). Always caption + on-screen hook text.
- Same video does very differently per platform (IG winner flopped on YT and vice versa) → always post to BOTH, the algorithm decides.

## Gaps to close
- On YouTube but not Instagram: "1 HP vs 14 enemies… squad arrived", "Pick the next skin A/B/C", "30 enemies vs 1 rocket launcher". Source files not available → re-create these concepts with the cloud pipeline and post to IG (and YT as a new cut).
- short01: owner uploaded it to YouTube himself on 11-30 — do NOT upload it again.

## Per-platform content (owner's decision 11-30)
Make a SEPARATE video for each platform every day, tuned to what wins there:
- YouTube Shorts: short (8–14s), loopable, POV / one-line challenge title, action from frame 1, ends where it can loop. Winner so far: "POV: you added a grappling hook to your shooter" (9s, 428 views).
- Instagram Reels: 15–22s, solo-dev story framing ("I made… / I added…"), on-screen text + caption, slightly more context. Winner so far: "I made a 3D browser shooter with a grappling hook" (19s, 1204 views, 13s avg watch).
- Double down on winners: when a video clearly beats the platform average, make new variations of it (same hook, new footage) for that platform in the following days. Never re-upload the identical file.
- Files: videos/YYYY-MM-DD-yt.mp4 and videos/YYYY-MM-DD-ig.mp4 (+ .txt with caption/title).

## Schedule
- YouTube: upload early (~08:15 UTC) as private with publish_at 15:00 UTC (scheduled), because uploads later in the day hit "rate-limited".
- Instagram: post ~14:45–15:15 UTC (EU evening / US daytime). Best IG reel so far went out at 14:56 UTC.
- 1 new video per day on each platform. Data is still thin: re-check this every week.

## Idea backlog (task picks one per day, adds new ones)
1. "I made a browser game where you can grapple anything" (dev-story, hook in 1st second)
2. 1 HP vs 14 enemies (re-create for IG)
3. Pick the next weapon / skin: A, B or C? (comment bait)
4. Sniper only challenge
5. Boss fight in 15 seconds
6. "This game is free and runs in your browser" + phone vs PC split screen
7. Fail compilation: missed the hook
8. Can you beat wave 10? (with caption this time)
9. (12-01, vidIQ IG outliers) "Watch this twice and you could be the reason my game finds its players" / "Stay 20 seconds and you'll change my life" — solo-dev appeal hook + looping montage (desktopfactory 124x, liquidsquident 43x median). Try on IG next.
10. (12-01, YT outliers: "scared of heights", "Bro is in the rafters", "Descending the leg") — height/vertigo hook: "Don't watch this if you're scared of heights" with top-of-skyscraper swing footage. Try on YT.
11. Genre-mashup hook: "Spider-Man movement but it's a shooter" style — NO brand names on screen; use "what if a shooter had swinging like a superhero?".

## TikTok (grapples.game, connected in Windsor 11-30, read + publish scopes)
- Existing: "POV: you added a grappling hook" 226 views (avg 4.6s), "Can you survive wave 10?" 147 views.
- Posting via Windsor is NOT possible: TikTok refuses video_url not on Windsor-verified domains (raw.githubusercontent refused 11-30), Windsor has no file upload for TikTok, and posts would be private until Windsor's app is approved. Owner can't use TikTok without VPN. => Do not try to post to TikTok. DO read its comments daily and reply/hide spam via Windsor (reply_to_comment / hide_comment work), and read its stats weekly. Owner may batch-upload to TikTok Studio via his Chrome + VPN (scheduled up to 10 days ahead) when he says 'VPN готов'. Re-check monthly whether Windsor added file upload.

- 2026-11-30 23:30: via owner's Chrome+VPN scheduled in TikTok Studio (20:00 Tashkent): 12-01 = 2026-12-01-yt (POV hook), 12-02 = short01 (1 hook 1 rocket), 12-03 = 2026-12-01-ig (I added a grappling hook). TikTok Studio blocks fetch() from GitHub (CSP) — upload works via file_upload of a <3.8 MB 720p re-encode placed in the working dir. Next batch: when owner says 'VPN готов', upload the newest videos/*-yt.mp4 from the repo, 1 per day.

## Notes for next runs
- (done) 2026-12-01 YouTube video (-yt) is ALREADY UPLOADED AND SCHEDULED by Claude via owner's Chrome/YouTube Studio for 12-01 20:00 Tashkent (https://youtube.com/shorts/V6t5zQoxFE). Do NOT upload it again. Still test one Windsor YouTube upload on 12-01 with the NEXT day's video to see if the rate-limit is gone.
- (done) 2026-12-01 videos are ALREADY MADE (videos/2026-12-01-yt.mp4 + .txt, videos/2026-12-01-ig.mp4 + .txt): morning run must NOT make new ones for 12-01 — just upload -yt (scheduled 15:00 UTC) and do stats/comments/backlog. New footage recorder for swings: tools/bot_swing.js (camera follows the hook anchor — much better rope/skyscraper shots than bot.js).
- YouTube upload via Windsor returned "rate-limited" on every try 11-30 15:00–16:00 UTC (6 tries). If it still fails on 12-01 morning after 4 tries, send a support request with contact_windsor (category support, in English, include connector youtube, action upload_video, account 138336, error text) and note it here.

## Yandex Games
- 2026-12-01: WebSearch "Grapples yandex.ru/games" — not found in the Yandex Games catalog.

## Experiment log
- 2026-11-30: short01 (rocket + MG, 22s, cloud-recorded). IG posted 15:01 UTC via Windsor; YT via Windsor rate-limited 4x, owner uploaded it to YT manually.
- 2026-11-30 evening: made 12-01 pair from a swing-focused take. YT 11.5s loop "POV: your shooter has a GRAPPLING HOOK" (no end card, loops). IG 20.5s dev-story "I added a grappling hook… now you can grapple ANY building" + end card. Both use the new skyscraper-swing footage. Hypothesis: rope + skyscrapers in 1st second lowers skip rate vs ground-level rocket footage.
- 2026-12-01 morning (ran ~13:00 UTC): made 12-02 pair from a new bot_swing take (45s recording, single process → 7 fps virtual, 37s usable; two recordings in parallel halve fps, don't). YT 11.5s loop "POV: the floor is LAVA / but you have a GRAPPLING HOOK" (POV winner + challenge). IG 19s dev-story "I'm building a 3D shooter ALONE / the hook swings you off ANY building / no download. free. runs in your browser" + end card "Would you play this?". Music beat.py 152bpm +2 seed7 (yt), 126bpm -3 seed11 (ig). Windsor upload_video of 12-02-yt: rate-limited 4/4 (2 min apart). Support ticket sent via contact_windsor, ref 61135588. 12-02-yt is NOT on YouTube yet — next run/owner: upload it (Studio or Windsor), schedule 12-02 15:00 UTC.
- Comments 12-01: no new comments needing a reply on IG / YT / TikTok.
- Windsor is on TRIAL plan (force_refresh unavailable).
- 2026-12-01 evening: IG posted 2026-12-01-ig 14:48 UTC (https://www.instagram.com/reel/DgaOvjPCROO/). Windsor YouTube upload_video WORKS again (1st try, 14:50 UTC): 2026-12-02-yt uploaded as XHmAMI1kGa8, private, publish_at 2026-12-02T15:00Z — do NOT upload 12-02-yt again; morning run only makes 12-03 videos and uploads 12-03-yt scheduled 15:00 UTC. Rate-limit was probably morning-only/temporary; ticket 61135588 can be ignored. Note: the 12-01 YT id written above as V6t5zQoxFE is 10 chars (typo) — verify by title on the channel. Comments: none new on IG/YT/TikTok. Stats: YT channel 0 subs, best Short still KtJv70K1LwA 428; IG followers ~0, latest reels 117–132 views; TikTok 1133 views total (30d), 0 followers. YT data via Windsor lags ~2 days: use vidiq_channel_videos channelId UCT_I29pXpECXNSfF1MEP60Q for fresh public counts.
