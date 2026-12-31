"""Captions as whole phrases. Splits each sentence into even chunks; never strands one word, never ends on a small word, never cuts a name or number in half."""
import functools
SMALL = set("a an the in on of to and or but is are was were so for with by at from it its this that isn't aren't as into their they his her our your my i'm it's he she we you just not no about than".split())
def _clean(w): return w.lower().strip(".,?!'\"…")
def split_sentence(ws, mx=27):
    n = len(ws); txt = lambda i, j: ' '.join(w['w'] for w in ws[i:j])
    @functools.lru_cache(None)
    def best(i):
        if i == n: return 0., ()
        out = (1e9, ())
        for j in range(i + 1, n + 1):
            s = txt(i, j); L = len(s)
            if L > mx + 6 and j > i + 1: break
            last = ws[j - 1]['w']; c = 1 + ((L - 19) / 11) ** 2 + (6 if L > mx else 0)
            if j < n:
                nx = ws[j]['w']
                if _clean(last) in SMALL: c += 5
                if last[-1] == ',': c -= 1.5
                if _clean(last)[:1].isdigit() or _clean(nx)[:1].isdigit(): c += .8
                if last[:1].isupper() and nx[:1].isupper() and last[-1] not in ',;' and j - i > 0: c += 4      # keep "World War Two" together
            if j - i == 1 and L < 9 and n > 1: c += 6
            r, rest = best(j)
            if c + r < out[0]: out = (c + r, (j,) + rest)
        return out
    cuts, i, res = best(0)[1], 0, []
    for j in cuts: res.append(ws[i:j]); i = j
    return res
def build(lines, who='N', lead=.04, hold=.3):
    seq = []
    for L in lines:
        if L['who'] != who: continue
        cur = []
        for w in L['words']:
            cur.append(w)
            if w['w'][-1] in '.?!…': seq += split_sentence(cur); cur = []
        if cur: seq += split_sentence(cur)
    out = []
    for i, p in enumerate(seq):
        e = p[-1]['t1'] + hold
        if i + 1 < len(seq): e = min(e + .25, seq[i + 1][0]['t0'] - lead) if seq[i + 1][0]['t0'] - e < .5 else e
        s = ' '.join(w['w'] for w in p).strip(' —–-').replace(' — ', ', ').replace(' – ', ', ')   # never show a loose dash
        if s: out.append((p[0]['t0'] - lead, e, s))
    return out
