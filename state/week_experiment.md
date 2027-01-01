# One-week experiment: Dec 31, 2026 to Jan 6, 2027
Owner's ask: make and post one map video every day for a week, keep improving, find what's wrong. He wants to see how well it goes.
Baseline before the week: median Instagram 1,436 views, median YouTube 1.4K views.

| Day | Topic | The one thing we're testing |
|---|---|---|
| Thu Dec 31 | samoa_skipped_day: the first and last places to reach New Year are next-door neighbours; Samoa jumped the date line by skipping Dec 30, 2011 | seasonal topic + topic-only hero visual (two-day ocean, engine/samoa), momentum cuts, emotional voice, story script |
| Fri Jan 1 | spain_wrong_timezone | hook as a claim, not a question |
| Sat Jan 2 | switzerland_languages (Switzerland returns from the Austria reel) | recurring character |
| Sun Jan 3 | drive_left_map | world map fill |
| Mon Jan 4 | holland_vs_netherlands: why the Netherlands isn't Holland | identity correction, like Finland |
| Tue Jan 5 | three_kings: why Spain's kids get their presents tonight (Jan 5/6) | seasonal + identity |
| Wed Jan 6 | best format of the week again, new topic | repeat the winner |
Swap a topic if yesterday's numbers point somewhere better. Verify every fact with 2 sources first.

## Daily log (fill in every run)
For each day: views at ~20 h on both platforms, average watch time, skip rate, comments; what was wrong with yesterday's video (watch it again, be harsh, name one script, one transition and one visual problem); the ONE thing changed today because of it.

## Dec 31 changes from the top-20 study
- Samoa: GeoGlobeTales already did "first and last to celebrate New Year" (14.7M and 16.2M, the second includes Samoa and American Samoa 25 hours apart). Subject proven, but don't retell theirs. OUR story is the DELETED FRIDAY: open on "an entire country skipped a Friday", then why (trade with Australia and New Zealand), then the date line jumping, then what happened to people that day (only verified facts). Keep the owner-approved test visuals (globe dive, two-colour ocean, calendar). No Kiribati, no "celebrate twice".
- holland_vs_netherlands: they have it at 9.7M. Only do it with a clearly different angle; otherwise move it down.
- Best sequel idea of our own: Finland isn't Scandinavian (25K) -> another "not what you think it is" identity question.
- Log for every video: length, big moves per 10 s, average watch time, views after 24 h and 72 h.
- Dec 31, 1:13 AM: owner said "start tomorrow". The full Samoa reel is built in engine/samoa_full (README there). Today's run: finish THAT one (real voice, check, render, post). Don't start a new design.

## Day 1, Thu Dec 31: samoa (the deleted Friday)
Numbers on the last video (Belgium, posted Dec 29, ~44 h): Instagram 1,442 views, 17.0 s average watch, 28.8% skip, 1 share, 2 saves, 2 comments. YouTube 4,492 views (watch % not reported yet). Context: Finland 25,484 IG / 43.9 s avg; Russia Christmas 16,120 IG / 37.4 s; Austria 11,640 YT. No video went out Dec 30.
Belgium, watched again as a contact sheet, harshly:
- Script: a fact list. "And the capital...", "in the far east...", "Our verdict?" Nothing causes the next line, so people leave at 17 s.
- Transition: a sideways 'whip' smear at ~27 s landing back on the same map (now banned).
- Visual: parchment map, and the camera sits almost frozen on the same Belgium for ~6 s (2-8 s); the German-speaker count reads 73,000 before ticking to 78,000.
THE ONE CHANGE TODAY: a story chain (every line linked by but / so / because, the ending answers the hook) instead of a fact list. script_check now OK: 8 turns in 23 sentences, ending ties back to 2011.
Today's video: 58.9 s, satellite globe dive opener, calendar rip, date line, Samoa vs Sydney week board, 1892 sepia rewind, July 4 x2, paid back. Voice: Fish S2.1 Pro "explainer", loudness normalisation off, two-word emotion tags at every but/so. Fish credits 5,028 -> 3,713.
Fixes made in checks: year counter now lands on 2011 when "in 2011" is spoken (was showing 2006); "And..." sentence starts removed.
Known weak spot to watch: the week board holds for ~10 s (26-36 s) with only small motion. If retention dips there on the graph, shorten boards to <= 6 s next time.
Length: 187 words / 59 s, over the task's 65-95 word target. Kept because the owner said Dec 31 to finish this exact reel; tomorrow goes back to 65-95 words.
- Dec 31, 4 PM check: captions no longer show loose dashes (captions.py strips them). videos/samoa.mp4 replaced for the 6 PM Instagram post; the YouTube copy (BdLYeP31Zts, uploaded earlier) still has four captions with a dash, not worth a re-upload.
- Dec 31, 4:50 PM: owner wants graphics IN the video, not as separate pages. The week board was rebuilt inside the Samoa reel (reel.py Wk): Sydney/tomorrow turquoise left, Samoa/today navy right like the map, only the row being spoken stays bright, two rows tear off as LOST. Instagram gets this version; the YouTube copy (uploaded earlier, one upload a day) keeps the old board.
- Posted: YouTube BdLYeP31Zts (public 18:00 ET), Instagram 18485387035136020 (18:00 ET). Check views at ~20 h in tomorrow's run.

## Day 2, Fri Jan 1: spain (dinner at 10 PM / the clock is wrong)
MADE Dec 31 and SCHEDULED for 6 PM ET. The Jan 1 daily run must NOT make or post a second video. It should only: log Samoa's numbers and a harsh review of Samoa here, then prepare the Jan 2 topic (facts and script).
59.2 s, voice Fish Drama 3 "explainer". Source in engine/spain, texts in state/spain_yt.txt and state/spain_caption_ig.txt.
THE ONE CHANGE: one object carries the whole story. A dinner plate that is also Spain's clock appears in the hook, cracks on "clock", and is repaired by the sun near the end. No generated images at all; every graphic is vector.
Checks: 0.2% still frames, movement 6.2, -14.7 LUFS. Fixed before release: empty 1940 map (clocks now pop in one by one), clock vs sun scene was nearly still, ghost plate on the first cut.

POSTED Jan 1, 6 PM ET: YT NVWxCOY4m9A, IG 18081207308787392 (https://www.instagram.com/reel/Dhq7rlsqfzV/). Samoa after 24 hours: YT 1,726 views, IG 1,789 views, 19 likes, 0 comments (numbers may lag a few hours).
