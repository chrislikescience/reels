# Daily reel runbook (for the scheduled run)

The owner approved: one reel a day, posted automatically to Instagram (@allofit_explained, Windsor account
17841415715038624) and YouTube Shorts (channel Christhexplainer, Windsor account 220282), without asking first.
Follow every step. If a STOP rule fires, post nothing and message the owner.

## STOP rules (check before each step)
- **Fish Audio credits too low or Fish fails** → STOP immediately, post nothing, message the owner:
  "Fish Audio is out of credits (N left, need M). Posting is paused until you top up." (owner's standing order)
- Already posted today (state/log.md has today's date, or Windsor get_action_history shows an upload_video
  or create_video_post today) → STOP, nothing to do.
- Windsor says the YouTube daily limit is used → post to Instagram only and say so in the report.
- A fact can't be confirmed by 2 reliable sources → drop that line or pick the next topic.
- Render or checks fail twice → STOP and report what broke.
- Never mention AI in captions, titles or descriptions. Always is_ai_generated=true on Instagram. YouTube: made_for_kids=false.

## 0. Setup (cloud workspace)
```
git clone https://github.com/chrislikescience/reels.git && cd reels && bash setup.sh
```
Music: stage `C:\Users\foste\Downloads\Cornfield Chase • Hans Zimmer).mp3` from the PC with device_stage_files,
then `export MUSIC=<staged path>`. Never commit the music file (copyrighted).

## 0.5 Read today's research brief
state/daily_brief.md is rewritten every morning (~8:30 AM ET) by the daily research job from yesterday's numbers,
GeoGlobeTales' newest Shorts and a frame study. Apply its "DO TODAY" items in today's reel unless they clash with the
owner's rules or today's test in state/week_experiment.md; if you skip one, write why in week_experiment.md.
Mention which brief item you applied in the final message to the owner.

## 1. Learn from the numbers (5 min)
- Windsor get_data: Instagram media_views, media_reel_avg_watch_time, media_reel_skip_rate, media_shares,
  media_saved per reel; YouTube video_view_count, average_view_percentage per video. Add a row per reel to
  research/VIRAL_RESEARCH.md ("Our results") and one line on what worked or didn't.
- Re-rank state/topics.json if the numbers point somewhere (e.g. corrections beat quirks so far).

## 2. Pick the topic and write the script
- First `todo` topic in state/topics.json (skip any GeoGlobeTales already did — see research file).
- Verify each fact with WebSearch/WebFetch (2 sources). Keep source links for the description.
- Script rules (owner's "Script 2" voice; use the explainer-script-voice skill if available):
  conversational hook question with "you" in the first 2 s → twist within 5 s → 2+ more twists → short
  callback ending that answers the hook. 60–80 s spoken (about 900–1,200 characters). Every fact, date, name exact.
- Split into chunks of at most 490 characters, at sentence ends. Save to v/scripts.json under the slug.

## 3. Voice (Fish Audio in the owner's Chrome — Claude in Chrome tools)
- Open https://fish.audio/app/text-to-speech/?modelId=be01ea92181349ea8a9d9036208389fb (voice "explainer").
  If signed out: "Continue with GitHub" (no password needed). Never type a password.
- **Credit check:** read "N credits left" at the top. Need ≈ total characters × 1.1. If N is lower → STOP (rule above).
- For each chunk: paste text into the editor, click Generate Speech (real click on the button, not JS).
  A "two audio samples" popup may need closing first. Wait for players, then download one take.
  Downloads land in C:\Users\foste\Downloads as explainer-YYYY-MM-DD-HH-MM-<first words>.mp3.
  If Chrome blocks multiple downloads, use the download icon in the History panel instead.
- Listen check not possible: instead confirm each file's duration is plausible (~14–16 chars per second).
- Stage the files (device_stage_files) and copy to vo/<slug>_0.mp3 …

## 4. Timing
`python3 v/fa.py <slug> vo/<slug>_0.mp3 vo/<slug>_1.mp3 ...`  → v/<slug>.json + v/<slug>_vo.wav
(real forced alignment; subtitles land on the spoken words; 0.5 s natural pause between chunks; voice is never stretched).

## 5. Build the video
- Copy v/nordic.py (Europe map) or v/arizona.py (Americas map: MAPPRE=am_, MAPL0=-240) to v/<slug>.py.
- Follow PLAYBOOK.md: flat camera; a camera move every ~2 s; a breakaway scene (ranked board, spotlight,
  paper diagram, slash/yellow split, photo scene, calendar, cross-section) every 6–12 s; every visual lands on
  the word that names it (w('sN','keyword')-.15); terrain names; fills; stickers from emo/.
- Images: `python3 wm.py "<Commons file name>" <name>` (find names with WebSearch; retry later if 429).
  Note author + licence for the YouTube description.
- Snapshot check: `python3 v/<slug>.py snap 1.5,5,9,... /tmp/check.jpg` and LOOK at it. Fix overlaps with the
  caption (bottom ~30%), empty frames, text off screen.
- Add sound cues for the new script in v/sfx.py CUES (action sounds on the words, whooshes come automatically).
- Render: `bash v/render.sh <slug> && python3 v/mix.py <slug>` → <slug>_final.mp4.
- Final checks: duration matches audio; frozen frames < 5%; contact sheet of 12 frames looks right; file < 95 MB
  (else re-encode crf 23).

## 6. Post
- Commit videos/<slug>.mp4 to this repo and push; public URL:
  https://raw.githubusercontent.com/chrislikescience/reels/main/videos/<slug>.mp4
- Instagram: instagram_create_video_post(account 17841415715038624, video_url, caption, is_ai_generated=true, share_to_feed=true).
  Caption: one hook sentence + 1–3 emoji, blank line, 5 hashtags (#geography #maps + 3 topic tags).
- YouTube: youtube_upload_video(account 220282, video_url, title, description, tags, made_for_kids=false,
  privacy_status=public, category_id "27"). Title like GeoGlobeTales: question/claim + flag/emoji + " #shorts", under 100 chars.
  Description: one sentence, hashtags, then photo credits (author, licence, Wikimedia Commons).
- Send each post request once. If it errors with "identical request still processing", wait 60 s and resend once.

## 7. Record and report
- state/topics.json: move the topic to done with date, IG media id, YT id, sources.
- state/log.md: one line: date, slug, IG id, YT id, credits left.
- Commit and push.
- Message the owner (SendUserMessage if available): title, links, Fish credits left, and a reminder to turn on
  YouTube's altered-content setting in YouTube Studio.
