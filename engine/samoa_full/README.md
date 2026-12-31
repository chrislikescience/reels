# Samoa: the deleted Friday (full reel, about 60 s). Status: visuals done, needs the real voice, then render.
Every scene is keyed to spoken words in lines.json, so a new voice re-times everything.
1. Ground: `python3 -c "from worldmap import build;import numpy as np;np.save('pac.npy',build(-228,-110,-60,44,ppd=45))"` then `python3 local.py` (makes loc.npy).
2. Voice: Fish "explainer" in the owner's CHROME (main account). Script = script.json. Try model "Fish Audio Drama 3" (most expressive, gives two takes per generation), directions in [brackets] as in FLOW_STANDARD section 3. 500 characters per box.
   Do NOT use the Fish login in Claude's built-in browser: it is a different account.
3. Join the clips into vo.wav, write t0/t1 per line into lines.json, run align2.py (needs /home/claude/reels/v/wordsync.py).
4. LOOK at strips from every scene before rendering (`python3 reel.py strip out.jpg 9 t1 t2 ...`), then `bash build.sh` (MUSIC path inside; adjust folder paths). Check: no overlapping labels, voice/visual sync, big moves >= 2 per 10 s.
tempvo.py is a stand-in voice for timing only. NEVER post a video with it.
Facts checked Dec 31: skipped Fri Dec 30 2011; trade with Australia/New Zealand; two lost working days a week; moved to the American side in 1892 at traders' request and lived July 4 twice; 119 years. Sources: Smithsonian, NBC News, NPR, Fox News (AP).
