# Flow standard (Dec 30, 2026). Overrides older docs. Owner: "some of the transitions are awkward and don't really flow, and sometimes the script doesn't flow either."

## What was wrong (measured on the Turkey, Belgium and Austria reels)
1. Every scene had its own camera, so every scene change was a position jump hidden by a sideways "whip" smear that landed on the same map. BANNED: 'whip' + np.roll between map scenes.
2. The globe dive ignored map stretching (needs 1/cos(latitude)), so the size popped about 1.5x in one frame at ~1.3 s. The single worst jump in the reel.
3. When the view left the map image, BORDER_REFLECT mirrored it: fake coastlines were visible in the Turkey reel. A geography channel can't show that.
4. The camera arrived and stopped (11% frozen frames in Belgium).
5. Captions broke mid-phrase ("Is Turkey in" / "Europe or Asia?").
6. Scripts were fact lists: "And the capital…", "Then, in the far east…", "Then again…", "Our verdict?".

## Transitions: how to do it now
Use engine/flow (flow.py, captions.py; working example in example_austria.py).
- ONE camera track for the whole reel: `Flow(TL, KEYS, MAPS[-1][1], t_map=T1)`. KEYS = where the camera should ARRIVE, timed to the word that names the place. It flies there on a van Wijk zoom-pan path, never fully stops, and never leaves the map.
- Scenes change UNDER the moving camera: old things dissolve out, new things come in, coastlines never move.
- Globe → map: radius = `globe_R(cam)`, same centre, 0.3 s dissolve.
- If you need a different place or style, motivate it: follow something moving (a ship, a line, a character's look), zoom through an object, or match a shape. Build the map image big enough for the widest shot plus 10%.
- Continuity: whatever the viewer was looking at should still be on screen (or be what we zoom into) after the change.
- The last frame should set up the first one, so it loops.
- Check: strips of 10 frames around EVERY scene change, looked at by eye. Any double image, position jump or mirrored coast = fix before posting.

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
