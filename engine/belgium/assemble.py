# build vo.wav + lines.json from narration clips (n_<id>.*) and kokoro dialogue (k_<id>.wav), with pocketsphinx word alignment
import json, re, subprocess, sys, glob, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/reels/v')
from wordsync import say_num
from pocketsphinx import Decoder
S = json.load(open('script.json')); SR = 24000
def dec(f, sr=SR):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).copy()
def trim(a):
    fr = int(.02 * SR); e = np.sqrt(np.convolve(a ** 2, np.ones(fr) / fr, 'same')); thr = max(.006, np.percentile(e, 95) * .06)
    idx = np.where(e > thr)[0]; return a[max(0, idx[0] - int(.04 * SR)): idx[-1] + int(.12 * SR)]
def toks(w):
    out = []
    for num, p in re.findall(r"(\d+)|([a-z']+)", w.lower().replace('’', "'")):
        if num: out += say_num(int(num)).replace('-', ' ').split()
        elif p.strip("'"): out.append(p.strip("'"))
    return out
G2P = dict(zip('abcdefghijklmnopqrstuvwxyz', 'AE B K D EH F G HH IH JH K L M N AA P K R S T AH V W K_S Y Z'.split()))
EXTRA = {'wallonia': 'W AH L OW N IY AH', 'flanders': 'F L AE N D ER Z', 'brussels': 'B R AH S AH L Z', 'bilingual': 'B AY L IH NG G W AH L'}
def align(a, text):
    caps = text.split(); seq = [(k, tk) for k, w in enumerate(caps) for tk in toks(w)]
    d = Decoder(samprate=16000, loglevel='ERROR', beam=1e-100, wbeam=1e-80, pbeam=1e-100)
    for wd, ph in EXTRA.items():
        if d.lookup_word(wd) is None: d.add_word(wd, ph, True)
    for _, tk in seq:
        if d.lookup_word(tk) is None: d.add_word(tk, ' '.join(G2P[c].replace('_', ' ') for c in tk if c in G2P), True)
    a16 = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '16000', '-f', 's16le', '-'], input=a.tobytes(), capture_output=True, check=True).stdout
    d.set_align_text(' '.join(tk for _, tk in seq)); d.start_utt(); d.process_raw(a16, full_utt=True); d.end_utt()
    segs = [(s.start_frame / 100., (s.end_frame + 1) / 100.) for s in d.seg() if s.word not in ('<s>', '</s>', '<sil>', '[NOISE]')]
    if len(segs) != len(seq):
        print('align fallback', text, len(segs), len(seq)); n = len(caps); dur = len(a) / SR
        return [(w, i * dur / n, (i + 1) * dur / n) for i, w in enumerate(caps)]
    ct = {}
    for (k, _), (s0, s1) in zip(seq, segs): ct.setdefault(k, [s0, s1]); ct[k][1] = s1
    return [(w, *ct.get(k, ct.get(k - 1, [0, 0]))) for k, w in enumerate(caps)]
out = [np.zeros(int(.1 * SR), np.float32)]; t = .1; lines = []
for i, s in enumerate(S):
    if s['who'] == 'N':
        f = sorted(glob.glob(f"n_{s['id']}.*"))[0]; a = trim(dec(f)); a = a / max(1e-6, np.abs(a).max()) * .9
        ws = [dict(w=w, t0=round(t + a0, 3), t1=round(t + a1, 3)) for w, a0, a1 in align(a, s['text'])]
    else:
        a = trim(dec(f"k_{s['id']}.wav")); a = a / max(1e-6, np.abs(a).max()) * .85; ws = []
    lines.append(dict(id=s['id'], who=s['who'], text=s['text'], t0=round(t, 3), t1=round(t + len(a) / SR, 3), words=ws))
    nxt = S[i + 1]['who'] if i + 1 < len(S) else 'N'
    gap = .22 if (s['who'] != 'N' or nxt != 'N') else .42
    out += [a, np.zeros(int(gap * SR), np.float32)]; t += len(a) / SR + gap
y = np.concatenate(out); sf.write('vo.wav', y, SR); json.dump(dict(dur=len(y) / SR + .6, lines=lines), open('lines.json', 'w'), indent=0)
print('dur', round(len(y) / SR, 2))
for L in lines: print(L['id'], L['who'], L['t0'], L['t1'])
