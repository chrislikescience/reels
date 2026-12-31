# Flow standard (Dec 30, 2026). Overrides older docs. Owner: "some of the transitions are awkward and don't really flow, and sometimes the script doesn't flow either."

# READ FIRST (owner, Dec 30, 11:35 PM). Beats every other rule here, and the daily task text where they differ.
"The transitions, cinematography and camera movement aren't on par with geoglobe. The camera is always moving. There isn't 1 visual that the channel uses. Each video it comes up with a new one for the topic."

## 0. Topic and script gate (GeoGlobeTales top-20 study, Dec 31: research/GEOGLOBE_TOP20_STUDY.md). Beats older length and character rules.
Their flops are produced as well as their hits. The question decides. Before making anything, all must be yes:
1. Is it the hidden reason behind something viewers ALREADY know, use or have seen? (No record lists, statistics or small-state history.)
2. Can the puzzle be SEEN on the map within 1.5 s?
3. Is it one mechanism, each step causing the next?
4. Is there at least one picture that isn't a map and explains it (cutaway, machine, calendar, radar, comparison)? And one size comparison to something familiar if size matters?
5. Does it end on the most surprising fact? BANNED: "Agree?", "Our verdict?", asking for comments in the narration.
Characters only when a person does something; at most a third of the scenes. Length test this week: 55-70 s if the story has the steps, otherwise shorter. Never pad. At least 2 big camera moves per 10 s.

## 0b. Motion-graphics rules (owner, Dec 31). For every graphic inside a video
- The graphic comes from the line being explained at that moment. Ask "what is this sentence showing?" and draw exactly that, never a generic board.
- ZERO emojis, emoticons or text symbols in the visuals, including as icons. Draw every icon as a vector shape.
- Real vector drawing (cairo in the engine, SVG for mock-ups): crisp shapes, lines, grids, charts. No walls of text.
- Few words, big, bold, high contrast. One idea per graphic, one accent colour, lots of empty space, light depth (gradient, soft shadow, clean border).
- Reels stay 9:16; a graphic made on its own is 16:9 unless the owner says vertical.
- Build graphics straight into the reel (9:16, timed to the words). No separate artifact pages unless asked. When showing the owner: the video first, then a short note.
- Example: engine/graphics/week_overlap.html (replaces the 10-second week board: links, two breaks, one slide, done).

## 1. Invent the visual for THIS topic, every time
There is no house template. Before any code, write the HERO VISUAL: one image that could only belong to this topic and that explains the idea with the sound off. Then make 3-5 different visual ideas around it.
What they did (6 videos, every frame looked at):
- Most snow: snow piles up ON countries with eyes; a globe wears a glowing Arctic ring; thermometer + drop = snow equation; a ruler measures it; one pull-back goes from a flag-bearer to a snow wall taller than a pagoda; wind crosses a warm red sea, becomes droplets, hits mountains, becomes snowflakes.
- Time zones: the continent in clock-coloured stripes, meridian lines dropping from space, a huge clock whose date wheel turns, clocks swarming the map.
- Nauru: a lone island in black, stamps, planes jammed on a runway, a bird building the island, a passport.
- Remote island: search-and-rescue dive into empty ocean, a film strip, a family web glowing between surnames.
- Dingo fence: magnifying glass, treadmill, blueprint, one fence reused as a ruler for London to New York.
- El Nino: a giant desk fan blowing the ocean.
Ours, for Samoa: the ocean itself painted in two days, a glowing date line that jumps over the island, a calendar that rips out Friday. (engine/samoa, video sent to the owner)
Test: if the same shot would work for another topic, it isn't the hero visual. Write 5 ideas, throw away the first 2 (they're the obvious ones). Never reuse last week's hero visual. Characters and props can be anything the topic needs; mini people only if a person matters.
Let one object carry through: the thing on screen TURNS INTO the next thing (wind to droplets to snow) instead of being replaced.

## 2. Camera: it never rests, and every move has a reason (engine/flow/cine.py)
- Between cuts: always push, pull, orbit, tilt or follow, plus small handheld drift (`drift`). Alternate directions: push, then pull, then follow. Zero frozen frames.
- Use depth: `Ground` tilts the map 15-40 degrees with a horizon, then settles flatter. Objects stand up on it with a shadow. Globes spin while they grow.
- Follow the action: if an arrow flies from Europe to Japan, the camera flies with it.
- One long pull-back to reveal scale is worth more than three cuts.
- Cut = two halves (`Cut`): the old shot ACCELERATES into the cut for the last 0.2-0.25 s, the new one arrives still moving the SAME way and brakes for about 0.6 s. Push into the subject that leads to the next idea (the island, the label, the page), never into empty map.
- Shot length 1.5-4 s; something new lands on a key word every 1-2 s; wide, close, wide, close. Never two shots in a row at the same size and angle.
- `worldmap.build()` makes map ground anywhere on Earth (the detailed satellite files stop at 8 S and only cover 240 W to 62 E).

- SHARPNESS (owner: "why did the water lose quality?"): never stretch map ground more than 1.5x. Compare the shot's zoom (px per degree) with the source: world15 = 15, big satellite files = 60. Closer than that, build a local patch at the shot's own resolution (`localmap.build` + `Ground.set_patch`: real coastline, drawn relief, reef, water). Check a full-size frame, not a thumbnail.
- WATER CONSISTENCY (owner: "make sure the quality in the water is consistent"): one ocean for the whole video. `cine.Water` adds the same ripples at every zoom, and `localmap.build(world=...)` takes its sea colour from the wide map. Raise `GR.water.amt` while the sea is painted over (about x1.6-1.85). Before rendering, run a copy of `engine/samoa/watercheck.py` on 8-10 moments: ripple contrast should stay within about 4-5.5% in every shot, and the shots should look like the same sea side by side.
- SUBJECT SIZE (owner: "why do the islands look small compared to everything else?"): the thing being talked about fills 50-85% of the width in its own shot. Signs, pins and labels stay smaller than the place they mark. If two places are far apart, go close on one, fly to the other, then pull back.
- The owner LIKES the spin-and-dive into the globe. Keep it as the opener, sharp all the way in, and vary where it spins from.

## 3. Voice: more emotion (owner asked Dec 30)
Fish S2.1 Pro obeys directions in square brackets. Measured: gentle single-word tags changed nothing; strong two-word tags + punctuation + Loudness Normalization OFF raised the pitch from 125 to 158 Hz and sped it up.
- One direction per sentence, two words: [playful, amused] [baffled, high pitch] [hushed, suspenseful] [urgent, fast] [astonished, laughing] [low, deadpan]. Change the feeling at every but/so. [long pause] before a punchline.
- Write the emotion into the text: "...", "?!", one word in CAPS per sentence at most.
- Tags count toward the 500-character box and the credits, and must be removed before captions and alignment.
- Voice: "explainer" unless state/voice.txt names another one the owner picked.

## What was wrong (measured on the Turkey, Belgium and Austria reels)
1. Every scene had its own camera, so every scene change was a position jump hidden by a sideways "whip" smear that landed on the same map. BANNED: 'whip' + np.roll between map scenes.
2. The globe dive ignored map stretching (needs 1/cos(latitude)), so the size popped about 1.5x in one frame at ~1.3 s. The single worst jump in the reel.
3. When the view left the map image, BORDER_REFLECT mirrored it: fake coastlines were visible in the Turkey reel. A geography channel can't show that.
4. The camera arrived and stopped (11% frozen frames in Belgium).
5. Captions broke mid-phrase ("Is Turkey in" / "Europe or Asia?").
6. Scripts were fact lists: "And the capital…", "Then, in the far east…", "Then again…", "Our verdict?".

## LOOK AND TRANSITIONS (owner, Dec 30 11 PM: "use the same visuals and transitions" as geoglobe_tales, "keep the ai mini people if needed")
We use the same TECHNIQUES. We never copy their footage, artwork, characters, logo, wording or scripts: every map, prop and line is ours.
Studied frame by frame: El Nino (44.1M), Dingo Fence (9.4M), Most Snow (1M in 4 days). Toolkit: engine/flow/geostyle.py. Working example: engine/flow/example_austria_satellite.py.

### Look
- One SATELLITE map is home for the whole video (SatMap). The parchment map is retired as the default; a tan, drained map or `history()` is only for the long-ago / grim part, then colour comes back.
- Countries and areas = `fill()`: see-through saturated colour with terrain visible underneath, soft glow, thin bright edge. No solid paper cut-outs, no thick dark outlines.
- Heat, wind, sea, influence = soft glowing blobs and thin moving white lines on the map.
- Labels = `label()`: bold white rounded sans with a coloured glow. Not serif. Hand-written word + arrow for naming a thing.
- Captions = `caption()`: small, white, whole phrases (captions.build), the 1-2 key words and all numbers in yellow, at about 73% height.
- Leave the map for one idea at a time: blue blueprint grid with a cut-out object (size, speed, comparison), a photo, a small planet in space with a face for a joke. 3-8 seconds, then back.
- Small objects do the work: props landing on the map, animals or ships in groups, sun/cloud icons, numbers that tick up, a magnifying glass.
- Mini people stay, only when a person is actually speaking or doing something. No more than half the scenes.

### Transitions (seconds measured from their reels)
| Move | How | Length | Use it when |
|---|---|---|---|
| Snap zoom out (their main one) | new shot starts buried in blurred terrain and shoots back, 80% done in 0.25 s, then keeps drifting | 0.7 | arriving at a new place or time |
| Pull / rush | old shot collapses with zoom blur, new subject arrives oversized and settles | 0.55 | into a joke, a face, a dark chapter |
| Black iris sweep | soft black ball crosses right to left, new shot behind it, only 1-2 fully black frames | 0.4 | starting over, "but first" |
| Push | new shot shoves the old one out to the left with motion blur | 0.5 | jump to another century |
| White divider | thin white line slides in and can STOP halfway as a split screen | 0.55 | comparing two places or distances |
| Reveal | the new world bursts out of the subject with a torn edge | 0.6 | map to blueprint board |
| Through the lens | magnifying glass grows until its view fills the screen | 0.6 | zooming into a tiny place |
| Map spin | whole map rotates 180 degrees | 0.8 | opening joke |
Rules: never the same transition twice in a row; the snap lands on the first word of the new sentence; the camera always drifts between them (Flow); a whoosh on every one; no slow cross-dissolves; no 'whip' smear; no mirrored edges. A new thing appears every 2-2.5 s.
Opening: they start INSIDE the terrain and snap back to show the hook object within 0.8 s. Our globe dive must be done by 1.2 s and the first odd thing visible by 1.5 s.
Technical: globe-to-map radius = `globe_R(cam)`. Strips of 10 frames around every scene change, checked by eye.

## Script: how to write it now
A reel is ONE question and a chain of answers. Each line must be caused by the line before it. Read it with "therefore" or "but" between lines; if only "and then" fits, cut or reorder.
1. Hook: a question or claim the viewer thinks they can already answer.
2. The obvious answer. 3. BUT the thing that breaks it. 4. SO what that causes (the strange consequence). 5. BUT the second twist, bigger than the first. 6. Answer the hook in one short line people will want to argue with.
- One idea only. A fact that doesn't change the answer goes in the caption, not the script (Belgium's 78,000 German speakers belonged there).
- Characters answer the narrator or each other and push the story forward. They never just decorate.
- 65-95 narrated words, 30-45 s. Say it the way you'd tell a friend. Mix short punches with longer lines.
- Run `python3 tools/script_check.py script.json`; it must print OK. Then read it aloud in your head once more: passing the tool isn't the same as being good.

Before (Turkey): "...People here commute from Asia to Europe every morning. / But the capital, Ankara? Asia. / Then again, Turkey plays football in Europe, and has since 1962. / Our verdict? Asian by map, European by football. Agree?"
After: "Is Turkey in Europe or Asia? Look at a map and it's easy. Asia. / GRE: Told you. / But zoom in on this corner. That's Europe, and it holds half of Istanbul. / So every morning, people wake up in Asia and go to work in Europe. / TUR: Best of both. / GRE: Pick one! / But Turkey already did. Ninety-seven percent of its land is in Asia, and its football team plays in Europe. / So is Turkey in Europe or Asia? Depends who's losing."

## What our numbers say (Dec 30)
| Reel | Instagram | YouTube |
|---|---|---|
| Finland isn't Scandinavian | 25,454 | 4.8K |
| Austria vs Germany | 3,000 | 11K |
| Russia's Christmas | 16,029 | 1.4K |
| Belgium | 1,442 | 4K |
| Turkey | 170 | 2.2K |
| Diomede | 1,433 | 1.1K |
| Arizona | 1,344 + 1,439 | 1.3K |
| Detroit | 1,343 | 267 |
| Michigan | 403 | 131 |
European identity questions and calendar/seasonal topics win. US border trivia loses on both platforms. Finland (43.9 s average watch) and Christmas (37.4 s) were stories; the short fact lists held people 13-21 s.
