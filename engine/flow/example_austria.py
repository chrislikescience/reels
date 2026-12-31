import sys, math, subprocess, numpy as np, cv2
import aut as A
from aut import *
from flow import Flow, globe_R, _ease
T1 = 1.35
KEYS = [(T1, (12.8, 49.0, 60.)), (3.4, (12.9, 49.9, 93.)), (6.9, (12.6, 49.7, 101.)), (wt('s3', 'strongest') + .3, (15.4, 49.0, 63.)), (13.0, (15.8, 50.3, 59.)),
        (wt('s4', 'war') + .3, (15.4, 50.4, 88.)), (17.7, (15.5, 50.4, 96.)), (wt('s5', 'united') - .1, (13.4, 50.1, 62.)), (23.3, (14.0, 49.6, 67.)),
        (wt('s7', 'forced'), (12.7, 49.5, 84.)), (28.2, (12.8, 49.4, 92.)), (lt0('s10') + .4, (11.4, 48.4, 100.)), (END, (10.9, 48.1, 105.))]
FL = Flow([(x[0], x[1]) for x in A.TL], KEYS, MAPS[-1][1], t_map=T1)
A.ckeys = lambda t, K: FL.cam(t)
def sc_open(t):
    cj = FL.cam(T1)
    if t < T1 + .3:
        x = _ease(t / (T1 + .3)) * .8 + .2 * t / (T1 + .3); cc = FL.cam(max(t, T1))
        lon0, lat0 = lerp(-10, cc[0], eo(t / T1)), lerp(30, cc[1], eo(t / T1)); Rp = math.exp(lerp(math.log(900), math.log(globe_R(cc)), min(1, ei(t / T1) * .55 + .45 * eio(t / T1))))
        fr = render_globe(lon0, lat0, Rp); s, c = cairo_on(fr); gx, gy = globe_xy(*C_AUT, lon0, lat0, Rp); pr = (t * 1.6) % 1; a = 1 - eio((t - T1) / .3)
        c.arc(gx, gy, 10 + 40 * pr, 0, 6.3); c.set_source_rgba(1, .3, .25, (1 - pr) * a); c.set_line_width(6); c.stroke()
        text(c, 'AUSTRIA', gx, gy - 60, 56, '#ffffff', eo((t + .15) / .3) * a, fam=SERIF, shadow=.9); fr = finish(fr, vign=.2)
        if t < T1: return fr
        return cv2.addWeighted(fr, 1 - eio((t - T1) / .3), OPEN0(t), eio((t - T1) / .3), 0)
    return OPEN0(t)
OPEN0 = A.sc_open; FL.TL[0] = (0., sc_open)
from captions import build
CAP = build(D['lines'])
def render(t):
    fr = FL.frame(t); s, c = cairo_on(fr)
    for a, b, x in CAP:
        if a <= t < b: text(c, x, W / 2, H * .79, 54, '#ffffff', 1, fam=SANS, shadow=1.); break
    s.flush(); return fr
if __name__ == '__main__':
    if sys.argv[1] == 'strip':
        ts = list(map(float, sys.argv[3:])); cv2.imwrite(sys.argv[2], np.vstack([np.hstack([cv2.resize(render(x)[..., :3], (200, 356), interpolation=cv2.INTER_AREA) for x in ts[i:i + 10]]) for i in range(0, len(ts), 10)]))
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        f = int(round(a * 30))
        while f / 30 < b: p.stdin.write(render(f / 30).tobytes()); f += 1
        p.stdin.close(); sys.exit(p.wait())
