# Flow standard (Dec 30, 2026). Overrides older docs. Owner: "some of the transitions are awkward and don't really flow, and sometimes the script doesn't flow either."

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
