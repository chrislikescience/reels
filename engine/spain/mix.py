"""voice + sound effects on the words + quiet music bed (5% of the voice)"""
import os, sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
import reel as R
w, T0 = R.w, R.T0; SR = 44100; N = int(R.END * SR) + 1; r = np.random.default_rng(1); X = np.zeros((N, 2))
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x); e = lambda d: np.arange(int(d * SR)) / SR; nz = lambda x: x / (np.abs(x).max() + 1e-9)
def put(x, t, g, p=0.):
    i = max(0, int(t * SR)); x = x[:max(0, N - i)]; X[i:i + len(x), 0] += x * g * np.sqrt(1 - p); X[i:i + len(x), 1] += x * g * np.sqrt(1 + p)
def cut(t): a = e(.34); put(nz(bp(r.standard_normal(len(a)), 500, 5200) * (a / .34) ** 3), t - .34, .42, -.3); b = e(.7); put(nz(bp(r.standard_normal(len(b)), 120, 1500) * np.exp(-b * 7)), t, .35, .2); put(np.sin(2 * np.pi * (52 * b + 5 * (1 - np.exp(-b * 16)))) * np.exp(-b * 6), t, .5)
def pop(t, f=520, g=.24, p=0.): a = e(.13); put(np.sin(2 * np.pi * (f * a + f * 2.2 * a * a)) * np.exp(-a * 32), t, g, p)
def rip(t, d=.6, g=.5): a = e(d); am = (r.random(len(a) // 260 + 2) > .35).repeat(260)[:len(a)] * .8 + .2; put(nz(bp(r.standard_normal(len(a)), 1800, 9000) * am * np.linspace(.4, 1, len(a))), t, g)
def flick(t, g=.3): rip(t, .16, g)
def thud(t, g=.6): a = e(.3); put(np.sin(2 * np.pi * (95 * a - 60 * a * a)) * np.exp(-a * 15), t, g); put(nz(bp(r.standard_normal(len(a)), 300, 3000) * np.exp(-a * 60)), t, g * .5)
def chime(t, g=.10, fs=(660, 990, 1320)): a = e(1.3); put(nz(sum(np.sin(2 * np.pi * f * a) for f in fs) * np.exp(-a * 3)), t, g)
def buzz(t, g=.16): a = e(.28); put(np.sign(np.sin(2 * np.pi * 116 * a)) * np.exp(-a * 6), t, g)
def boom(t, p): a = e(.9); put(nz(bp(r.standard_normal(len(a)), 60, 900) * np.exp(-a * 8)), t, .28, p); put(nz(bp(r.standard_normal(len(a)), 3000, 9000) * (r.random(len(a)) > .985) * np.exp(-a * 3)), t + .08, .10, p)
for k in R.CUTS: cut(k.t)
def whoosh(t, d=.6, g=.3, p=0.): a = e(d); put(nz(bp(r.standard_normal(len(a)), 500, 5000) * np.sin(np.pi * a / d) ** 2), t, g, p)
def tick(t, g=.16, f=2600): a = e(.05); put(np.sin(2 * np.pi * f * a) * np.exp(-a * 130), t, g); put(nz(bp(r.standard_normal(len(a)), 1500, 8000) * np.exp(-a * 160)), t, g * .6)
def bell(t, g=.3, f=220): a = e(2.4); put(nz(sum(m_ * np.sin(2 * np.pi * f * q * a) * np.exp(-a * d_) for q, m_, d_ in ((1, 1, 1.4), (2.0, .7, 2.2), (2.76, .5, 3), (5.4, .3, 6)))), t, g)
def clink(t, g=.14): a = e(.5); put(nz((np.sin(2 * np.pi * 3100 * a) + .7 * np.sin(2 * np.pi * 4730 * a)) * np.exp(-a * 11)), t, g)
def glass(t, g=.5): a = e(.5); put(nz(bp(r.standard_normal(len(a)), 2500, 12000) * np.exp(-a * 13) * (r.random(len(a)) > .5)), t, g); thud(t, .9)
pop(.3, 640); clink(w('s0', 'eats')); clink(w('s0', 'dinner') + .04, .18); bell(w('s0', 'ten') + .06, .16, 440); pop(w('s1', 'late') - .05, 520); glass(w('s1', 'clock')); thud(w('s1', 'wrong') + .1, .9); buzz(w('s1', 'wrong') + .05, .16)
pop(w('s2', 'uk') - .1, 480); whoosh(w('s2', 'right'), .8, .22); whoosh(w('s2', 'get'), 1.7, .22, .3); chime(w('s2', 'same', 1) + .1, .13); [tick(w('s3', 'noon') - .3 + i * .1) for i in range(5)]; bell(w('s3', 'noon') + .1, .16, 330); [tick(w('s3', 'one') - .3 + i * .1) for i in range(4)]; bell(w('s3', 'one') + .1, .2, 392); buzz(w('s3', 'one') + .4, .14)
thud(w('s4', 'who'), .7); thud(w('s4', '1940'), .8); [pop(w('s4', '1940') + .55 + .24 * i, 380 + 35 * i, .13) for i in range(9)]; [tick(w('s4', 'eleven') + i * .42, .24, 1900) for i in range(4)]; thud(w('s4', 'midnight') + .08, 1.); bell(w('s4', 'midnight') + .1, .42, 165)
pop(w('s5', 'berlin') - .1, 420, .26, .4); whoosh(w('s5', 'berlin') + .05, .5, .2); thud(w('s5', 'time'), .6); a0, a1 = w('s6', 'ended') - .1, w('s6', 'back') + .1; [tick(a0 + (a1 - a0) * (i / 34) ** .8, .10, 2100) for i in range(34)]
whoosh(w('s7', 'still'), .7, .2); pop(w('s7', 'berlin') - .1, 460); d = 1.35; a = e(d); put(nz(bp(r.standard_normal(len(a)), 500, 3500) * (a / d)), w('s7', 'over') - .3, .16); [tick(w('s7', 'over') - .3 + d * i / 16, .07, 3000) for i in range(16)]; thud(w('s7', 'miles') + .1, .7)
[tick(w('s8', 'clock') + i * .12, .12) for i in range(10)]; bell(w('s8', 'ten') + .02, .18, 440); whoosh(w('s8', 'sun'), 1.2, .18); chime(w('s8', 'quarter') + .1, .15, (523, 659, 784)); [tick(R.tK + .15 + i * .11, .11) for i in range(12)]; chime(w('s9', 'sun') - .15, .2, (523, 659, 784, 1046)); clink(R.tK + .2, .1)
pop(w('s10', 'zip') - .1, 520, .24, .4); pop(w('s10', 'portugal') - .1, 460, .24, -.4); d = w('s11', 'land') + .1 - w('s10', 'ride') + .2; a = e(d); f = 500 + 900 * np.sin(np.pi * a / d); put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * a / d) * .4, w('s10', 'ride') - .2, .13); put(nz(bp(r.standard_normal(len(a)), 700, 6500) * np.sin(np.pi * a / d) ** 1.3), w('s10', 'ride') - .2, .30); thud(w('s11', 'land') + .1, .8); thud(w('s11', 'before'), .8); chime(w('s11', 'before') + .05, .2, (523, 659, 784, 1046)); X = np.tanh(X)
v, sr = sf.read('vo.wav'); v = v if v.ndim == 1 else v.mean(1); g = np.gcd(sr, SR); v = resample_poly(v, SR // g, sr // g); v = v / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)) * .15; v = np.pad(v, (0, max(0, N - len(v))))[:N]
mu = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.environ['MUSIC'], '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:N].copy(); mu = np.pad(mu, ((0, N - len(mu)), (0, 0))); mu[-SR:] *= np.linspace(1, 0, SR)[:, None]; mu[:int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR))[:, None]; mu *= .05 * .15 / np.sqrt(np.mean(mu ** 2))
o = v[:, None] + mu + X * .26; o = np.tanh(o * 1.1); o[-400:] *= np.linspace(1, 0, 400)[:, None]; sf.write('mix.wav', o, SR)
