# Visual production standard (from GeoGlobeTales analysis, Dec 23 2026)

Analysed end to end, frame by frame (every 1.5–2.25 s, transitions every 0.15 s, full-resolution crops):
Louisiana Purchase (19M, 101 s), Chile (36M, 81 s), Meat names (9.5M, 63 s), Nauru (2.5M, 86 s), Great Plains Shelterbelt (36M, 94 s), and our Finland reel for comparison.

## 1. What the reference actually does

### Composition
- Vertical frame treated as a stage: subject in the middle third, captions in the lower third, nothing important in the top 12% or bottom 15%.
- The map is the floor of the world: characters and props stand ON countries (Jefferson and Napoleon stand on France; soldiers march on Haiti), with contact shadows.
- Foreground layers in cutaways: grass and rocks sharp in front, characters mid-ground, painted background soft (depth of field).
- Scale is used for meaning: a country is lifted and laid over another continent (Chile over Europe, London→Baghdad) with dimension lines.

### Detail
- Characters: chibi "peg-doll" figures (no legs, round heads, dot eyes, line mouths, eyebrows for emotion) with highly detailed period costumes: buttons, ruffled jabots, epaulettes, medals, cockades, breastplates, morion helmets, muskets, capes. Thin black outlines, soft painted shading, cast shadow on the ground. Arms are separate black "noodle" lines that gesture.
- Props are painted, not flat icons: sailing galleons, an easel with a framed map plus boxes and scrolls underneath, money stacks, passports that open, a guano boulder, a chili pepper, a real hand.
- Maps: three surfaces. (a) Parchment map with paper grain, hillshade relief and a teal sea; serif place names; (b) satellite with relief, sometimes tilted into 3D perspective with snow-capped mountains; (c) dark "spotlight" satellite (vignette to near-black) to isolate a small place.
- Countries are flat colour fills (red Britain, blue France, teal USA, orange Spain) raised above the map with a darker outline and shadow; hatch fills for disputed or historical areas.
- Effects: glowing river lines with moving cargo, dashed flight arcs, pulsing red location dots, yellow hand-drawn circles, white arrows, dust walls, flying feathers, money sprites, motion blur on fast moves.

### Animation
- Camera never stops. Slow push-ins (about 1.0→1.25× over a beat) on scenes; fast eased flights between places on the map; crash zooms toward a place, then settle.
- Objects enter with purpose: ships sail along routes, flags get planted, countries slide in like puzzle pieces, colour spreads across territory as borders change, people march then fall over.
- Characters idle-bob, turn, gesture with line arms, show surprise (jaw drop, wide eyes); speech and thought bubbles.

### Visual storytelling
- Every sentence has a picture that would make sense with the sound off: "money-making machine" = cash pile on Haiti; "too far to defend" = Britain's stretched arm reaching across the Atlantic; "for sale" = real-estate sign planted on Louisiana that flips to SOLD.
- Jokes are visual: the chicken with googly eyes, Bolivia as a sad blob asking "where's my ocean", "diplomacy happened" with smirking emojis.

### Scene variety and pacing
- A new visual event every 1.5–3 s; very few hard cuts (Louisiana: 12 detected in 101 s). Change comes from camera moves and things appearing.
- 3–5 different environments per video: parchment map, satellite, dark satellite, plus 2–3 illustrated cutaway scenes (office, beach landing, plantation, medieval hall) of 4–14 s each, every 15–25 s.
- Opening: something already moving at 0.0 s (ship sailing, a map unrolling in 3D). The loop at the end returns to the opening idea.

### Colour grade
- Maps: muted parchment beige + desaturated teal sea; country colours saturated against it.
- Cutaways: warm golden-hour light, soft clouds, gentle vignette. Night/dark satellite for drama.
- Text is small and plain: white captions with soft shadow at about 4.5% frame height; serif for years and place names ("1802", "15TH CENTURY"); occasional big yellow outlined label ("Pacific Ocean").

### Editing and transitions
- Crash zoom into a place → horizontal motion-blur whip → new scene settling with a push-in (Nauru, 6.2–8.2 s).
- Rewind effect with ◀◀ arrows and blur for "let's start from the beginning".
- Zoom into paper texture → new map style. Map rotates as a 3D card at the open.
- Split screens: diagonal wipe comparison; three-panel photo strip.
- Titles and years fly toward the camera and past it.

### Why it looks produced, not like a slideshow
- Layers with real depth (shadows, DOF, parallax), constant intentional motion, consistent art direction (same character style, same map palette), and dozens of bespoke props per video. Nothing sits still with only text changing.

## 2. Standard every video must meet
- 35–50 visual beats per 60–90 s (a new thing every ~2 s). No beat is "just text".
- At least 3 map surfaces and 2 illustrated cutaway scenes; no composition used twice in a row.
- 4–8 characters in a consistent chibi style with costume detail; 10–25 painted props.
- Every scene: background layer + mid layer + subject + foreground or effect layer; contact shadows; a camera move; a grade.
- Transitions chosen from: crash zoom + whip, paper zoom, rewind, diagonal split, fly-through title, match cut on a shape. Never a plain jump cut between unrelated stills.
- Open on motion at 0.0 s showing the strange thing; end on a visual that loops back.
- Captions small, white, lower third; serif for dates and places.

## 3. How we'll build it (pipeline)
1. Script → storyboard table: for every beat, what's on screen, assets needed, positions, camera move, animation, effects, transition. Reviewed before any asset is made.
2. Art: generate characters, props and cutaway backgrounds with Nano Banana (your Blender add-on's generate_image), each from one approved style sheet so they match. Characters and props on a plain background, cut out automatically (rembg) with clean alpha edges.
3. Maps: parchment surface (generated paper texture + our relief/coastline data), satellite with hillshade, dark spotlight variant; country fills from Natural Earth with raised edge, outline, drop shadow, hatch option; serif labels (Google Fonts: e.g. Cinzel/Playfair).
4. Motion engine (Python + OpenCV + cairo, 1080×1920, 30 fps): layered 2.5D scenes with parallax camera, eased moves, motion blur on fast moves, depth of field, contact shadows, character idle bob/turn/pop-in with squash, noodle arms, speech/thought bubbles, route lines and glowing rivers, crowds, particles (dust, money, feathers), stamps, measurement lines, magnifier, split screens, transitions listed above, colour grade + vignette + light grain.
5. QC per scene: render the scene's key frames next to the closest reference frame; check the checklist (layers, detail, motion, does it say the line with the sound off). Redo before moving on.
6. Full render, sound mix, then send to you. Nothing is posted until you approve it.

## 4. Owner rules (Dec 25, 2026) — override anything above
- Generated images are ONLY for humanoid characters (and small props), cut out and placed ON our own map / setting. Never a full-screen generated scene, never a generated image covering the whole frame.
- Open on the globe: satellite Earth view diving in from space (reference: GeoGlobeTales "Why Denmark Owns Greenland", oTTBp0g4eXw — satellite Europe → Denmark highlight → line to Greenland). Parchment map after that is fine; the globe look doesn't have to last the whole video.
- Countries/regions can become characters: draw a face (eyes, brows, mouth) on the country shape itself, in the engine.
- Character dialogue: short spoken lines from characters ("Let's call it Greenland. Why? Marketing.") in a second voice — the gag beats are what GeoGlobeTales scripts have and ours don't.
- Voice: the Fish "explainer" voice (only if Fish credits cover the script; otherwise stop and tell the owner).

## 5. Comments — what got them (our data, Dec 15–25)
- Finland (13 IG + 4 YT): identity pushback and additions from people in the region ("I'm Swedish myself", "Another plot twist: Swedish is official"), a question (flag), neighbour jokes ("Danish sounds like drowning"), objections ("Iceland should be included").
- Arizona: opinion on a hot topic ("Daylight saving is stupid").
- Christmas: corrections/alternatives (Armenian Jan 6, German Epiphany gifts), plus "Bs".
- Michigan, Detroit, Diomede: none.
Levers: topics where a large group has an identity stake + a claim they'll want to correct or extend; neighbour rivalry jokes between country characters; end on a debatable verdict instead of a closed fact; pin a question comment; reply to every comment within hours (Finland replies drew follow-ups).
