"""One continuous camera for the whole reel. Replaces per-scene cameras + 'whip' smears.

Use:  FL = Flow(TL, scenes_module_globals, bounds=MAPS[-1][1], t_map=1.35)
      frame = FL.frame(t)
Rules it enforces: one camera track, never still, never past the map edge, scene changes happen
UNDER the moving camera (old elements dissolve out while new ones come in on the same map)."""
import math, numpy as np, cv2
from geo import my
W, H = 1080, 1920
def imy(y):  # inverse of my()
    lo, hi = -80., 80.
    for _ in range(40):
        m = (lo + hi) / 2
        if my(m) < y: lo = m
        else: hi = m
    return (lo + hi) / 2
def _vw(p0, p1, x, rho=1.3):
    """van Wijk & Nuij smooth zoom-pan. p=(X,Y,z) in map units; long hops pull back, then dive."""
    w0, w1 = W / p0[2], W / p1[2]; dx, dy = p1[0] - p0[0], p1[1] - p0[1]; u1 = math.hypot(dx, dy)
    if u1 < 1e-6 * w0:
        w = w0 * (w1 / w0) ** x; return (p0[0], p0[1], W / w)
    r2, r4 = rho ** 2, rho ** 4
    b0 = (w1 ** 2 - w0 ** 2 + r4 * u1 ** 2) / (2 * w0 * r2 * u1); b1 = (w1 ** 2 - w0 ** 2 - r4 * u1 ** 2) / (2 * w1 * r2 * u1)
    r0, r1 = math.log(-b0 + math.sqrt(b0 * b0 + 1)), math.log(-b1 + math.sqrt(b1 * b1 + 1)); s = x * (r1 - r0) / rho
    u = w0 / r2 * (math.cosh(r0) * math.tanh(rho * s + r0) - math.sinh(r0)); w = w0 * math.cosh(r0) / math.cosh(rho * s + r0)
    k = u / u1; return (p0[0] + dx * k, p0[1] + dy * k, W / w)
def _ease(x):  # softer than smoothstep: long gentle tail so the camera keeps gliding
    x = min(1., max(0., x)); return x * x * x * (x * (6 * x - 15) + 10)
class Flow:
    def __init__(s, TL, keys, bounds, t_map=0., td=.55, breathe=.018):
        """TL=[(t0, scene_fn)...]; keys=[(t,(lon,lat,z))...] = where the camera should ARRIVE, in time order."""
        s.TL, s.td, s.t_map, s.b, s.br = TL, td, t_map, bounds, breathe
        s.K = [(t, (c[0], my(c[1]), c[2])) for t, c in keys]; s.cur = None
        N = int((s.K[-1][0] + 5) * 60); raw = np.array([s._raw(i / 60) for i in range(N)])
        raw[:, 2] = np.log(raw[:, 2]); k = np.hanning(43); k /= k.sum()   # 0.7 s smoothing joins the segments: no stop-start
        s.P = np.stack([np.convolve(np.pad(raw[:, j], 21, 'edge'), k, 'valid') for j in range(3)], 1)
        s.lock = np.array(raw[int(t_map * 60)])
    def _raw(s, t):
        K = s.K
        if t <= K[0][0]: return K[0][1]
        for (a, p), (b, q) in zip(K, K[1:]):
            if t <= b: return _vw(p, q, _ease((t - a) / max(1e-6, b - a)))
        return K[-1][1]
    def cam(s, t):
        i = min(max(t, 0) * 60, len(s.P) - 1.001); j = int(i); X, Y, lz = s.P[j] * (1 - i + j) + s.P[j + 1] * (i - j)
        z = math.exp(lz + s.br * math.sin(t * .9)); X += 14 / z * math.sin(t * .61); Y += 18 / z * math.sin(t * .47 + 1)
        a0, a1, b0, b1 = s.b[:4]; y0, y1 = my(b0), my(b1)
        z = max(z, W / (a1 - a0) * 1.002, H / (y1 - y0) * 1.002)              # never wider than the map
        X = min(max(X, a0 + W / 2 / z), a1 - W / 2 / z); Y = min(max(Y, y0 + H / 2 / z), y1 - H / 2 / z)  # never past the edge
        return (X, imy(Y), z)
    def speed(s, t, dt=1 / 60):
        a, b = s.cam(t - dt), s.cam(t + dt); z = b[2]
        return ((b[0] - a[0]) * z, -(my(b[1]) - my(a[1])) * z, math.log(b[2] / a[2]))
    def blur(s, fr, t):
        """motion blur that follows the REAL camera move (pan + zoom), 180-degree shutter"""
        dx, dy, dz = s.speed(t); dx, dy, dz = dx * .5, dy * .5, dz * .5
        px = math.hypot(dx, dy) + abs(dz) * H * .5
        if px < 5: return fr
        n = min(9, 3 + int(px / 7)); acc = np.zeros(fr.shape, np.float32)
        for i in range(n):
            f = i / (n - 1) - .5; k = 1 + dz * f
            M = np.float32([[k, 0, W / 2 * (1 - k) - dx * f], [0, k, H / 2 * (1 - k) - dy * f]])
            acc += cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out = (acc / n).astype(np.uint8); return np.ascontiguousarray(out)
    def frame(s, t):
        i = max(k for k in range(len(s.TL)) if s.TL[k][0] <= t + 1e-6); t0, fn = s.TL[i][:2]
        s.cur = s.cam(t); fr = fn(t)
        if i > 0 and t - t0 < s.td and t > s.t_map + .01:
            x = _ease((t - t0) / s.td); fr = cv2.addWeighted(s.TL[i - 1][1](t), 1 - x, fr, x, 0)
        return s.blur(fr, t) if t > s.t_map else fr
def globe_R(cam):
    """globe radius (px) whose scale matches the flat map at this camera. The cos() is what the old dive was missing."""
    return cam[2] * 180 / math.pi / math.cos(math.radians(cam[1]))
