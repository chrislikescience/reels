# vo + music bed at 5% of voice RMS + light sfx on the beats -> bel_final.mp4
import sys, os, json, subprocess, numpy as np, soundfile as sf
os.chdir('/home/claude/reels'); src = open('audio.py').read(); exec(src[:src.index("def fin(")])
from scipy.signal import resample_poly
os.chdir('/home/claude/bel')
D = json.load(open('lines.json')); d = D['dur']; m = Mix(d); s = Mix(d)
v, sr = sf.read('vo.wav'); v = resample_poly(v, SR, sr) if sr != SR else v
v = v / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)) * .14; v = np.pad(v, (0, max(0, m.n - len(v))))[:m.n]
mu = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.environ['MUSIC'], '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
while len(mu) < m.n: mu = np.concatenate([mu, mu])
mu = mu[:m.n]; fo = int(1.5 * SR); mu[-fo:] *= np.linspace(1, 0, fo)[:, None]; mu[:int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR))[:, None]
m.b[:] += mu
L = {l['id']: l for l in D['lines']}
def wt(i, w): return next(x['t0'] for x in L[i]['words'] if x['w'].lower().strip('.,?!') .startswith(w))
cues = [(0.05, whoosh(1.2), .10), (1.2, whoosh(.6), .06), (wt('s0', 'line'), wood(500), .06), (wt('s0', 'cutting'), thud(), .07),
        (wt('s1', '1962'), thud(), .08), (wt('s1', 'flanders'), pop(600), .06), (wt('s1', 'wallonia'), pop(480), .06),
        (wt('s4', 'brussels') - .25, whoosh(.45), .09), (wt('s4', 'brussels'), pop(700), .06), (wt('s4', 'bilingual'), wood(650), .06), (wt('s4', 'french'), thud(), .07),
        (L['s6']['t0'] - .2, whoosh(.6), .06), (wt('s6', 'seventy'), coin(), .05), (wt('s6', '1920'), thud(), .08),
        (L['s8']['t0'] - .2, whoosh(.6), .06), (wt('s8', 'french'), pop(500), .06), (wt('s8', 'flanders'), pop(650), .06), (wt('s8', 'agree'), ding(88), .05)]
for t0, snd, g in cues: s.add(snd, max(0, t0), g)
vr = np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)); mr = np.sqrt(np.mean(m.b ** 2)); m.b *= (.05 * vr / mr)
out = m.b + s.b + v[:, None]; out = np.tanh(out * 1.1) / 1.05
sf.write('bel.wav', out, SR)
subprocess.run('ffmpeg -v error -y -i bel_v.mp4 -i bel.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.2:LRA=11 -ar 48000 -c:a aac -b:a 160k -shortest -movflags +faststart bel_final.mp4', shell=True, check=True)
print('ok')
