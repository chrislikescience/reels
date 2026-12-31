"""python3 tools/script_check.py script.json  -> fails (exit 1) when the script is a list of facts instead of a story."""
import json, re, sys
S = json.load(open(sys.argv[1])); N = [l for l in S if l['who'] == 'N']; err, warn = [], []
sents = [(l['id'], s.strip()) for l in N for s in re.split(r'(?<=[.?!])\s+', l['text']) if s.strip()]
LIST = re.compile(r'^(and|also|then|plus|another|next|then again|and then|meanwhile|in addition)\b', re.I)
TURN = re.compile(r'\b(but|so|because|except|until|instead|which means|that\'s why|even though|turns out|still)\b', re.I)
for i, s in sents:
    if LIST.match(s): err.append(f'{i}: starts like a list ("{s[:40]}…"). Link it with but / so / because, or cut it.')
    n = len(s.split())
    if n > 19: err.append(f'{i}: {n} words in one breath. Split it.')
    if len(re.findall(r'\d[\d,.]*|\b(?:hundred|thousand|million|percent)\b', s)) > 2: err.append(f'{i}: too many numbers in one sentence.')
turns = sum(bool(TURN.search(s)) for _, s in sents)
if turns < max(3, len(sents) // 3): err.append(f'only {turns} but/so/because links in {len(sents)} sentences: facts sit side by side instead of causing each other.')
L = [len(s.split()) for _, s in sents]
if L and max(L) - min(L) < 6: warn.append('every sentence is about the same length: mix a 3-word punch with longer lines.')
STOP = set('is are was the a an in of to and or but it its that this why what how does do from with for on at so they their you your most people our'.split())
W = lambda s: {re.sub(r"[^a-z0-9]", '', w.lower()) for w in s.split()} - STOP - {''}
hook, last = W(N[0]['text']), W(' '.join(s for _, s in sents[-2:]))
if not hook & last: err.append('the ending never comes back to the opening question.')
if re.search(r'our verdict', sents[-1][1] + ' ' + (sents[-2][1] if len(sents) > 1 else ''), re.I): err.append('"Our verdict?" is banned: end by answering the hook in a way people can argue with.')
for a, b in zip(S, S[1:]):
    if b['who'] != 'N' and a['who'] == 'N' and not (W(a['text']) & W(b['text'])) and len(b['text'].split()) > 5: warn.append(f'{b["id"]}: check the joke actually answers the line before it.')
print('\n'.join(['FAIL ' + e for e in err] + ['warn ' + w for w in warn]) or 'OK'); print(f'{sum(L)} narrated words, {len(sents)} sentences, {turns} turns'); sys.exit(bool(err))
