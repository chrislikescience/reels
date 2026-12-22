# fa.py VID clip1 clip2 ... -> v/VID_vo.wav + v/VID.json using real forced alignment (pocketsphinx)
# Voice audio is never sped up or stretched: clips are only trimmed at the edges and joined with a natural pause.
import sys, json, re, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, 'v')
from vo import sentences
from wordsync import say_num
from pocketsphinx import Decoder
vid = sys.argv[1]; files = sys.argv[2:]; SR = 48000; GAP = .5
EXTRA = {'åland': 'OW L AA N D', 'faroe': 'F EH R OW', 'distantly': 'D IH S T AH N T L IY', 'speedrun': 'S P IY D R AH N', 'pelee': 'P IY L IY'}
L = sentences(vid)

def tokens(word):
    """caption word -> dictionary words actually spoken"""
    x = word.lower().replace('’', "'")
    out = []
    for num, suf, p in re.findall(r"(\d+)(st|nd|rd|th|s)?|([a-zåäö']+)", x):
        if num:
            ws = say_num(int(num)).replace('-', ' ').split()
            if suf in ('st', 'nd', 'rd', 'th'):
                last = ws[-1]; ORD = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth', 'twelve': 'twelfth'}
                ws[-1] = ORD.get(last, (last[:-1] + 'ieth') if last.endswith('y') else last + 'th')
            elif suf == 's': ws[-1] += 's'
            out += ws
        else:
            p = p.strip("'")
            if p: out.append(p if p in EXTRA else p.replace('å', 'a'))
    return out

def load(f):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()

out = [np.zeros(int(.15 * SR), np.float32)]; t = .15
for ci, f in enumerate(files):
    a = load(f)
    fr = int(.02 * SR); e = np.sqrt(np.convolve(a ** 2, np.ones(fr) / fr, 'same')); thr = max(.006, np.percentile(e, 95) * .06)
    idx = np.where(e > thr)[0]; a = a[max(0, idx[0] - int(.04 * SR)): idx[-1] + int(.3 * SR)]
    S = [s for s in L if s['chunk'] == ci]
    caps = [(si, w) for si, s in enumerate(S) for w in s['text'].split()]
    seq = []  # (caption index, dict word)
    for k, (si, w) in enumerate(caps):
        for tk in tokens(w): seq.append((k, tk))
    dec = Decoder(samprate=16000, loglevel='ERROR', beam=1e-100, wbeam=1e-80, pbeam=1e-100)
    for wd, ph in EXTRA.items(): dec.add_word(wd, ph, True)
    G2P = {'a':'AE','b':'B','c':'K','d':'D','e':'EH','f':'F','g':'G','h':'HH','i':'IH','j':'JH','k':'K','l':'L','m':'M','n':'N','o':'AA','p':'P','q':'K','r':'R','s':'S','t':'T','u':'AH','v':'V','w':'W','x':'K S','y':'Y','z':'Z'}
    for _, tk in seq:  # crude fallback so an unknown name never breaks alignment
        if dec.lookup_word(tk) is None:
            ph = ' '.join(G2P[ch] for ch in tk if ch in G2P) or 'AH'; dec.add_word(tk, ph, True); print('added OOV', tk, ph)
    a16 = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '16000', '-f', 's16le', '-'], input=a.tobytes(), capture_output=True, check=True).stdout
    dec.set_align_text(' '.join(tk for _, tk in seq))
    dec.start_utt(); dec.process_raw(a16, full_utt=True); dec.end_utt()
    segs = [(s.word.split('(')[0], s.start_frame / 100., (s.end_frame + 1) / 100.) for s in dec.seg() if s.word not in ('<s>', '</s>', '<sil>', '[NOISE]')]
    if len(segs) != len(seq):
        print('WARN align count', vid, ci, len(segs), len(seq)); print([s.word for s in dec.seg()]); print([tk for _,tk in seq]); raise SystemExit(1)
    ct = {}
    for (k, tk), (sw, s0, s1) in zip(seq, segs):
        ct.setdefault(k, [s0, s1]); ct[k][1] = s1
    k = 0
    for si, s in enumerate(S):
        ws = []
        for w in s['text'].split():
            if k not in ct: ct[k] = [ct[k-1][1], ct[k-1][1]] if k else [0, 0]
            s0, s1 = ct[k]; ws.append(dict(w=w, t0=round(t + s0, 3), t1=round(t + s1, 3))); k += 1
        s.update(t0=ws[0]['t0'], t1=ws[-1]['t1'], words=ws)
    out += [a, np.zeros(int(GAP * SR), np.float32)]; t += len(a) / SR + GAP
y = np.concatenate(out); sf.write(f'v/{vid}_vo.wav', y, SR)
json.dump(dict(dur=len(y) / SR + .8, lines=L), open(f'v/{vid}.json', 'w'), indent=0)
print(vid, round(len(y) / SR, 2))
for s in L: print(s['id'], s['t0'], s['t1'], ' '.join(f"{w['w']}@{w['t0']:.2f}" for w in s['words'][:6]))
