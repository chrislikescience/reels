# wordsync.py VID  -> rewrites word timings in v/VID.json from the narration audio (v/VID_vo.wav)
# Method: per sentence, anchor punctuation to real pauses, then place words by syllable count
# on voiced time only, and snap each boundary to the nearest energy dip (gap between syllables).
import sys, json, re, numpy as np, soundfile as sf

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()

def say_num(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ('' if n % 10 == 0 else ' ' + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + say_num(n % 100))
    if 1100 <= n < 2000 or (2010 <= n < 2100):  # years
        return say_num(n // 100) + ' ' + ('hundred' if n % 100 == 0 else say_num(n % 100))
    return say_num(n // 1000) + ' thousand' + ('' if n % 1000 == 0 else ' ' + say_num(n % 1000))

def syl_word(w):
    w = w.lower()
    if not w: return 0
    if len(w) <= 3: return 1
    w = re.sub(r'(?:[^laeiouy]es|ed|[^laeiouy]e)$', '', w)
    w = re.sub(r'^y', '', w)
    n = len(re.findall(r'[aeiouy]{1,2}', w))
    return max(1, n)

def syllables(tok):
    t = tok.lower().replace('’', "'")
    total = 0
    for part in re.findall(r"[a-zåäöæø']+|\d+(?:\.\d+)?|[¼½¾%]", t):
        if part[0].isdigit():
            if '.' in part:
                a, b = part.split('.')
                total += syllables(a) + 1 + sum(syllables(ONES[int(c)]) for c in b)
            else:
                total += sum(syl_word(x) for x in say_num(int(part)).split())
            if re.search(r'\d(st|nd|rd|th)\b', t): pass
        elif part in '¼½¾': total += 2
        elif part == '%': total += 2
        else: total += syl_word(part.replace("'", ''))
    return max(1, total)

def run(vid):
    d = json.load(open(f'v/{vid}.json'))
    a, SR = sf.read(f'v/{vid}_vo.wav', dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    H = int(.01 * SR); W = int(.03 * SR)
    pad = np.concatenate([np.zeros(W), a, np.zeros(W)])
    env = np.sqrt(np.convolve(pad ** 2, np.ones(W) / W, 'same')[W:-W][::H] + 1e-12)
    k = np.exp(-.5 * (np.arange(-4, 5) / 2.) ** 2); k /= k.sum()
    sm = np.convolve(env, k, 'same')
    fr = lambda t: int(round(t * 100))
    report = []
    for L in d['lines']:
        ws = L['text'].split()
        i0, i1 = fr(L['t0']), fr(L['t1']) + 1
        e = sm[i0:i1]
        if len(e) < 3: continue
        thr = max(np.percentile(e, 90) * .10, 1e-4)
        on = e > thr
        # internal pauses >= 60 ms
        gaps = []; i = 0
        while i < len(on):
            if not on[i]:
                j = i
                while j < len(on) and not on[j]: j += 1
                if j - i >= 6 and i > 0 and j < len(on): gaps.append((i, j))
                i = j
            else: i += 1
        syl = np.array([syllables(w) for w in ws], float)
        # voiced-time axis
        vcum = np.concatenate([[0], np.cumsum(on)]).astype(float); VT = vcum[-1]
        def at_voiced(v):  # voiced amount -> frame index
            return int(np.searchsorted(vcum, v, side='left'))
        cs = np.concatenate([[0], np.cumsum(syl)]); S = cs[-1]
        bounds = [0.0] * (len(ws) + 1)
        exp_frames = [at_voiced(VT * cs[b] / S) for b in range(len(ws) + 1)]
        # anchor punctuation boundaries (after words ending , ; : — . ? !) to the nearest real gap, ordered
        punct = [b for b in range(1, len(ws)) if re.search(r'[,;:.?!—–…"]$', ws[b - 1])]
        used = -1; anchor = {}
        for b in punct:
            best = None
            for gi, (g0, g1) in enumerate(gaps):
                if gi <= used: continue
                dist = abs((g0 + g1) / 2 - exp_frames[b])
                if dist <= 70 and (best is None or dist < best[0]): best = (dist, gi)
            if best: used = best[1]; anchor[b] = gaps[best[1]]
        # split into segments between anchors; place words within each segment by syllables on voiced time
        keys = [0] + sorted(anchor) + [len(ws)]
        starts = {0: 0}; ends = {len(ws): len(e) - 1}
        for b, (g0, g1) in anchor.items(): ends[b] = g0; starts[b] = g1
        for a_, b_ in zip(keys[:-1], keys[1:]):
            f0, f1 = starts[a_], ends[b_]
            seg_on = on[f0:f1 + 1]; sv = np.concatenate([[0], np.cumsum(seg_on)]).astype(float); svt = max(sv[-1], 1)
            ss = np.concatenate([[0], np.cumsum(syl[a_:b_])]); sS = ss[-1]
            for m in range(b_ - a_ + 1):
                if m == 0: bounds[a_] = f0; continue
                if m == b_ - a_: break
                guess = f0 + int(np.searchsorted(sv, svt * ss[m] / sS, side='left'))
                # snap to the deepest energy dip within ±9 frames (word onsets sit at dips)
                lo, hi = max(f0 + 1, guess - 9), min(f1 - 1, guess + 9)
                if hi > lo:
                    win = e[lo:hi + 1]
                    # prefer dips close to the guess
                    score = win / (win.max() + 1e-9) + .02 * np.abs(np.arange(lo, hi + 1) - guess)
                    guess = lo + int(np.argmin(score))
                bounds[a_ + m] = guess
        bounds[len(ws)] = len(e) - 1
        # monotonic
        for m in range(1, len(bounds)): bounds[m] = max(bounds[m], bounds[m - 1] + 3)
        t = lambda f: L['t0'] + f / 100.
        nw = []
        for m, w in enumerate(ws):
            s0 = t(bounds[m]); s1 = t(bounds[m + 1])
            if m + 1 in anchor: s1 = t(anchor[m + 1][0])
            nw.append(dict(w=w, t0=round(s0 - .04, 3), t1=round(s1, 3)))  # highlight 40 ms early, like human editors
        nw[0]['t0'] = round(L['t0'] - .04, 3); nw[-1]['t1'] = round(L['t1'], 3)
        L['words'] = nw
        report.append((L['id'], len(punct), len(anchor), int(S)))
    json.dump(d, open(f'v/{vid}.json', 'w'), indent=0)
    print(vid, 'sentences', len(report), 'punct anchored', sum(r[2] for r in report), '/', sum(r[1] for r in report))

if __name__ == '__main__':
    for v in sys.argv[1:]: run(v)
