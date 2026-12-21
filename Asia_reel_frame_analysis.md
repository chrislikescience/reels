# Frame-change analysis — geoglobe_tales "The Difference Between Asia's Regions" (DfDWy7oy9ND)

Method: frames sampled at 10 per second (F001 = 0.0 s, Fn = (n−1)/10 s), 980 frames total. For every consecutive pair I measured the mean pixel difference, brightness and a 3×3 region breakdown. Visual descriptions come from contact sheets at 0.5 s and 0.1 s spacing. The table covers F001–F240 (0–24 s) in detail. The style rules use the whole clip.

| frames | change type | description | duration | confidence |
|---|---|---|---|---|
| F001–F006 | MOTION + TEXT ANIM | Camera pushes in on a satellite map of Asia. The title "A s i a" (white, bold, centre, middle third) spreads letter by letter. Brightness drops ~30% as the map darkens | 6 | MEDIUM |
| F006–F016 | MOTION | The push-in eases to a near stop (change falls steadily) | 10 | HIGH |
| F016–F018 | GRAPHIC ANIM | A solid white region shape flashes over Asia (brightness +25%) and resolves into region outlines | 2 | HIGH |
| F018–F029 | GRAPHIC ANIM | A white cloud bank rises from the bottom edge to ~15% of frame height while the map drifts slowly | 11 | MEDIUM |
| F030–F034 | TRANSITION | The cloud/zoom whoosh builds and peaks in a near-white flash at F035 (brightness 89 → 153) | 5 | HIGH |
| F035 | HARD CUT | Cut to a tight view of the Middle East, filled solid orange. The label "Middle East" (white, heavy, centre) starts at ~300% size, cropped off frame ("dle") | 1 | HIGH |
| F035–F040 | TEXT ANIM + MOTION | "Middle East" scales down to fit (~300% → 100%) while the camera zooms out | 5 | HIGH |
| F040–F049 | MOTION | Ease-out to a stop | 9 | HIGH |
| F050 | NONE | Freeze | 1 | HIGH |
| F051–F053 | MOTION | A small anticipation push-in | 3 | MEDIUM |
| F054 | HARD CUT | Cut to Central Asia filled red with a large "?" and the label "Central Asia". Caption: "and part of Central Asia" (bottom third, white with a yellow active word) | 1 | HIGH |
| F055–F063 | MOTION | Slow push-in easing out | 9 | HIGH |
| F064–F066 | NONE | Freeze | 3 | HIGH |
| F067–F074 | MOTION | Push-in building speed (anticipation). Caption: "and what the difference is" | 8 | MEDIUM |
| F075 | HARD CUT | Cut to South Asia filled green with the label "South Asia". Caption: "between South" | 1 | HIGH |
| F076–F081 | MOTION | Ease-out | 6 | HIGH |
| F082–F085 | TRANSITION | A slanted white divider enters from the right and sweeps ~40% of the frame width, revealing a second panel with East Asia filled yellow. Caption word: "East" | 4 | HIGH |
| F086–F088 | NONE | Freeze (two-panel split holds) | 3 | HIGH |
| F089–F093 | TRANSITION | A second slanted divider sweeps across the lower third, revealing a third panel with Southeast Asia. Caption: "and Southeast Asia" | 5 | HIGH |
| F094–F100 | NONE | Freeze (three-panel split holds) | 7 | HIGH |
| F101–F107 | TRANSITION | Zoom-out through a cloud layer. Brightness rises 63 → 92. Caption: "let's zoom out" | 7 | HIGH |
| F108–F116 | MOTION | The clouds clear and the zoom-out eases out | 9 | MEDIUM |
| F117–F119 | HARD CUT / fast TRANSITION | Switch to a blueprint board (navy grid) with continent cut-outs. Caption: "is the largest continent" | 2 | MEDIUM |
| F120–F170 | GRAPHIC ANIM + MOTION | Ranked rows "1. Asia 44.6M km²" … "7. Australia" pop in one after another (yellow name, white number, cut-out on the right). The board camera keeps slowly zooming and panning; the change never drops to zero | 50 | MEDIUM |
| F171–F173 | HARD CUT | Cut back to the map. The counter "5 billion people" appears at the top (white, "5" yellow and large), with white person icons spreading over Asia | 2 | HIGH |
| F174–F190 | GRAPHIC ANIM | Person icons settle while the map drifts slowly (low but non-zero change) | 17 | MEDIUM |
| F191–F203 | TRANSITION | A large camera move peaks at F198 (brightness 78 → 91), heading into a regional view with green fills | 13 | LOW |
| F204–F240 | MOTION + GRAPHIC ANIM | A continuous drift as sub-regions fill green one after another (F228, F233) | 37 | MEDIUM |

## STYLE RULES (whole clip, 980 frames)
1. **A new motion every ~2 s** (about 5 per 10 s; ~50 across 98 s). Each one peaks within 1–3 frames, then decays over 8–15 frames: fast in, long ease-out. The exact easing curve is [INFERRED].
2. **The frame is almost never still.** About 93% of frame pairs show measurable change. True freezes last 1–7 frames and almost always sit right before a hard cut or a split-panel move.
3. **Hard cuts are single-frame replacements**, often with a brightness jump: a white flash or a switch to a new saturated colour fill.
4. **A newly named region appears already filled** in a saturated colour (orange, red, green, yellow) with its label. There's no fade.
5. **Lists of places get one split panel per name.** A slanted white divider sweeps ~40% of the width in 3–4 frames on each name, and the panels stay on screen as a comparison.
6. **Transitions act out the words.** "zoom out" = a literal zoom-out through clouds; "largest continent" = a ranked board; "5 billion people" = a counter plus spreading icons.
7. **Big title text enters oversized** (~300%, cropped) right after a flash, then scales down into place over ~5 frames.
8. **Board segments last 4–6 s.** Items enter one at a time ~0.6–0.8 s apart [INFERRED from change pulses], and the camera never stops slowly moving.
9. **Captions:** bottom third, centred, white, bold, one short phrase at a time, with the active word in yellow.
10. **Before a cut there's often a short push-in (3–8 frames)**, then the cut lands.

## GAPS
- Audio: whether cuts land on music beats or sound effects [INFERRED likely, not observable].
- Exact easing curves, font family and exact colour hex values.
- The true frame rate (I sampled at 10 per second, so changes faster than 0.1 s may be missed).
- Exact caption wording for most frames (the small sample size made many unreadable).
- For low-level changes, whether the camera moved or objects moved inside a still frame.
- Whether some "hard cuts" are actually transitions under 0.1 s.
