import sys, math, subprocess, numpy as np, cv2
_argv = sys.argv; sys.argv = ['x']
import aut2 as B2, aut as A, geostyle as GS
from aut2 import *
from geostyle import SatMap, fill, label, caption, TR, history
sys.argv = _argv
_s = np.load('/home/claude/reels/am_m0.npy', mmap_mode='r'); x0, x1 = 200 * 60, _s.shape[1]; y0, y1 = 0, int((my(83.5) - my(18)) * 60)
SM = SatMap([(np.ascontiguousarray(_s[y0:y1, x0:x1]), -40., 83.5, 60.)])
FL = Flow([(x[0], x[1]) for x in A.TL], KEYS, (-39.5, 61.5, 19, 82), t_map=T1); B2.FL = FL
SEG = [0., 5.0, 7.0, wt('s4', '1866') - .12, wt('s5', '1871') - .12, lt0('s7') - .05, lt0('s8') - .1]
KIND = [None, None, 'snap', 'snap', 'iris', 'pull', 'snap']; FN = [B2.sc_open, A.sc_bicker, A.sc_rise, A.sc_war, A.sc_1871, A.sc_split, A.sc_end]
MUL = [1.]
def cam_now(t): c = FL.cam(t); return (c[0], c[1], c[2] * MUL[0])
A.ckeys = lambda t, K: cam_now(t); B2.OPEN0.__globals__['ckeys'] = A.ckeys
A.render_map = lambda cam: SM.render(cam); A.render_sat = A.render_map
def region(c, cam, rings, col, a=1., lift=0., outline=None, ow=3., hatch=False):
    if ow < 2:   # crowd of tiny states: light version
        if a > .01: c.save(); c.set_fill_rule(C.FILL_RULE_EVEN_ODD); path_rings(c, cam, rings); c.set_source_rgba(*rgb(col, .5 * a)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .7 * a); c.set_line_width(1.6); c.stroke(); c.restore()
        return
    fill(c, lambda c: path_rings(c, cam, rings), {'#d1453b': '#ff2f2f', '#e0b84a': '#ffc61a', '#3d5f9e': '#2f7bff', '#f2f2f2': '#ffffff', '#8f8a82': '#b01010'}.get(col, col), a)
A.region = region
A.borders = lambda c, cam, a=.35: None
def text(c, s, x, y, size, col='#ffffff', a=1., fam=None, k=1., rot=0., **kw):
    red = col in ('#d0392b',); label(c, s, x, y, size * .86, '#ffffff', a, k, glow='#ff2a1a' if red else '#1f6bff', rot=rot)
A.text = text; B2.text = text
A.stamp = lambda c, s_, x, y, k, col='#d0392b', rot=-.05, size=90: label(c, s_, x, y, size * 1.1, '#ffffff', min(1, k * 1.5), 1 + 1.1 * (1 - k), '#ff2a1a', rot)
from captions import build
CAP = build(D['lines']); KEYW = {'german', 'schnitzel', 'germany', 'austria', 'prussia', 'war', 'seven', 'weeks', 'without', 'split', 'strongest'}
def shot(i, t):
    k = KIND[i]; MUL[0] = 1.
    if k == 'snap' and t - SEG[i] < 1.2: MUL[0] = TR.snap_z((t - SEG[i]) / TR.dur['snap'], 7.)
    fr = FN[i](t); MUL[0] = 1.
    if i == 5: fr = history(fr, 1 - eio((t - wt('s7', 'split')) / .35))
    return fr
def render(t, cap=True):
    i = max(j for j in range(len(SEG)) if SEG[j] <= t + 1e-6); k = KIND[i]; x = (t - SEG[i]) / TR.dur[k] if k else 1.
    if k and x < 1: fr = getattr(TR, k)(shot(i - 1, t) if k != 'snap' else None, shot(i, t), x)
    else: fr = shot(i, t); fr = FL.blur(fr, t) if t > T1 + .3 else fr
    fr = np.ascontiguousarray(fr); s, c = cairo_on(fr)
    if cap:
        for a, b, w in CAP:
            if a <= t < b: caption(c, w, KEYW); break
    s.flush(); return fr
if __name__ == '__main__':
    if sys.argv[1] == 'strip':
        n = int(sys.argv[3]); ts = list(map(float, sys.argv[4:])); cv2.imwrite(sys.argv[2], np.vstack([np.hstack([cv2.resize(render(x)[..., :3], (1980 // n, int(1980 / n * 16 / 9)), interpolation=cv2.INTER_AREA) for x in ts[i:i + n]]) for i in range(0, len(ts), n)]))
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        f = int(round(a * 30))
        while f / 30 < b: p.stdin.write(render(f / 30).tobytes()); f += 1
        p.stdin.close(); sys.exit(p.wait())
