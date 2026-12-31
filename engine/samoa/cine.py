"""Cinematography kit. A camera that never rests, cuts that carry momentum, and a ground plane that can tilt."""
import cv2, math, numpy as np, cairocffi as C
from geo import my, myv
from geostyle import W, H, cl, io, out5, in3, rgb, zoomblur
CW, CH, F = 2140, 4200, 2400.
def surf(a): return C.Context(C.ImageSurface.create_for_data(memoryview(a).cast('B'), C.FORMAT_ARGB32, a.shape[1], a.shape[0], a.shape[1] * 4))
def noise1(t, s): return math.sin(t * 1.3 + s) * .5 + math.sin(t * .71 + s * 2.1) * .35 + math.sin(t * 2.3 + s * .7) * .15
class Water:
    """one ocean for every shot: relief octaves pinned to the world that fade in and out with zoom, so grain size and contrast on screen never change"""
    def __init__(s, n=1024, seed=8):
        r = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]; f = np.hypot(fx * 1.9 + fy * .35, fy); s.T = []   # long swells, not leather grain
        for k in range(3):
            q = np.fft.ifft2(np.fft.fft2(r.normal(0, 1, (n, n))) * np.exp(-(np.log((f + 1e-9) / .022) / .62) ** 2) / (f + .01)).real; g = np.roll(q, 1, 0) - np.roll(q, -1, 0) + .8 * (np.roll(q, 1, 1) - np.roll(q, -1, 1)); g = g / g.std(); s.T.append(np.tile((np.clip(g * 26 + 128, 0, 255)).astype(np.uint8), (2, 2)))
        s.n = n
    amt = .062   # raise it while the sea is painted over, so ripples look equally strong
    def add(s, o, cam):
        amt = s.amt
        lon, lat, z = cam; e = math.log2(z / 20.); k0 = math.floor(e); fr = e - k0; acc = None
        for k, wgt in ((k0, math.cos(fr * math.pi / 2)), (k0 + 1, math.sin(fr * math.pi / 2))):
            p = 20. * 2 ** k; j = z / p; X, Y = (lon * p) % s.n, (-my(lat) * p) % s.n; iw, ih = CW / j, CH / j; T = s.T[k % 3]
            M = np.float32([[1 / j, 0, X - iw / 2], [0, 1 / j, Y - ih / 2]]); t = cv2.warpAffine(T, M, (CW, CH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP).astype(np.float32); t = (t - 128) * (wgt / 26); acc = t if acc is None else acc + t
        f = o.astype(np.float32); m = np.clip((f[..., 0] - f[..., 1] - 2) / 9, 0, 1); f *= (1 + amt * acc * m)[..., None]; return np.clip(f, 0, 255).astype(np.uint8)
class Ground:
    """satellite plane in 3D: cam = (lon, lat, zoom px/deg), pitch and roll in degrees. draw(c, xy) paints ON the ground; proj() gives screen spots for things that stand up."""
    def __init__(s, img, lon0, lat_top, ppd): s.P = [(img, ppd)]; s.l0, s.yt = lon0, my(lat_top); s.sky = None; s.patch = None; s.water = Water()
    def __init_pyr(s):
        while s.P[-1][0].shape[1] > 1400: a, p = s.P[-1]; s.P.append((cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), p / 2))
    def flat(s, cam):
        if len(s.P) == 1: s.__init_pyr()
        lon, lat, z = cam; a, p = s.P[0]
        for b, q in s.P:
            if q >= z * .85: a, p = b, q
        k = z / p; cx, cy = (lon - s.l0) * p, (s.yt - my(lat)) * p
        X0, Y0 = int(max(0, cx - CW / 2 / k - 3)), int(max(0, cy - CH / 2 / k - 3)); X1, Y1 = int(min(a.shape[1], cx + CW / 2 / k + 4)), int(min(a.shape[0], cy + CH / 2 / k + 4))
        o = cv2.warpAffine(a[Y0:Y1, X0:X1], np.float32([[k, 0, CW / 2 - (cx - X0) * k], [0, k, CH / 2 - (cy - Y0) * k]]), (CW, CH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if k > 1.2: o = cv2.GaussianBlur(o, (0, 0), min(9, k * 1.1))
        if s.patch is not None and z > 112:   # sharp local ground, feathered into the world map
            L, l0, lt, q0 = s.patch; m, q = L[0], q0
            for i, b in enumerate(L):
                if q0 / 2 ** i >= z * .8: m, q = b, q0 / 2 ** i
            j = z / q; pq = cv2.warpAffine(m, np.float32([[j, 0, CW / 2 - (lon - l0) * z], [0, j, CH / 2 - (my(lt) - my(lat)) * z]]), (CW, CH), flags=cv2.INTER_CUBIC if j > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); al = cv2.cvtColor(pq[..., 3], cv2.COLOR_GRAY2BGR); al = cv2.convertScaleAbs(al, alpha=cl((z - 112) / 90))
            o = cv2.add(cv2.multiply(o, 255 - al, scale=1 / 255), cv2.multiply(pq[..., :3], al, scale=1 / 255))
        return cv2.cvtColor(s.water.add(o, cam), cv2.COLOR_BGR2BGRA)
    def set_patch(s, a, lon0, lat_top, ppd):
        L = [np.ascontiguousarray(a)]
        while L[-1].shape[1] > 420: L.append(cv2.resize(L[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
        s.patch = (L, lon0, lat_top, ppd)
    @staticmethod
    def homo(pitch, roll):
        th, r = math.radians(pitch), math.radians(roll); c_, s_ = math.cos(th), math.sin(th)
        T0 = np.array([[1, 0, -CW / 2], [0, 1, -CH / 2], [0, 0, 1.]]); R = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1.]])
        P = np.array([[F, 0, 0], [0, F * c_, 0], [0, -s_, F]]); T1 = np.array([[1, 0, W / 2], [0, 1, H / 2], [0, 0, 1.]]); return T1 @ P @ R @ T0
    def xy(s, cam, pts): p = np.asarray(pts, float); return np.stack([CW / 2 + (p[:, 0] - cam[0]) * cam[2], CH / 2 + (my(cam[1]) - myv(p[:, 1])) * cam[2]], 1)
    def proj(s, cam, lon, lat, pitch=0., roll=0.):
        q = s.homo(pitch, roll) @ np.array([*s.xy(cam, [(lon, lat)])[0], 1.]); return q[0] / q[2], q[1] / q[2], F / (q[2] * 1.)
    def render(s, cam, draw=None, pitch=0., roll=0.):
        a = np.ascontiguousarray(s.flat(cam))
        if draw: c = surf(a); draw(c, lambda pts: s.xy(cam, pts)); c.get_target().flush()
        o = cv2.warpPerspective(a, s.homo(pitch, roll), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        if pitch > 1:
            if s.sky is None: s.sky = np.zeros((H, W, 4), np.uint8); g = np.linspace(0, 1, H)[:, None]; s.sky[..., 0] = 70 + 90 * g; s.sky[..., 1] = 30 + 70 * g; s.sky[..., 2] = 12 + 30 * g; s.sky[..., 3] = 255
            m = o[..., 3:4] > 0; m = cv2.GaussianBlur(cv2.erode(o[..., 3], np.ones((9, 9), np.uint8)), (0, 0), 6).astype(np.float32)[..., None] / 255
            hz = np.clip((np.arange(H)[:, None, None] - H * .02) / (H * .30), 0, 1).astype(np.float32); hz = 1 - (1 - hz) * .75 * min(1, pitch / 30)
            o = (o * (m * hz) + s.sky * (1 - m * hz)).astype(np.uint8); o[..., 3] = 255
        return np.ascontiguousarray(o)
def scale(fr, k, x=W / 2, y=H / 2, border=cv2.BORDER_REFLECT): return fr if abs(k - 1) < 1e-3 else np.ascontiguousarray(cv2.warpAffine(fr, np.float32([[k, 0, x * (1 - k)], [0, k, y * (1 - k)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=border))
class Cut:
    """momentum cut. kind 'in': A rushes toward the viewer and B keeps coming forward. 'out': A falls away and B keeps falling into place. 'left/right': same with a pan.
    a = seconds BEFORE the cut that A accelerates, b = seconds AFTER that B decelerates. Focus (x, y) = the thing we fly through."""
    def __init__(s, t, kind, a=.24, b=.62, x=W / 2, y=H * .46): s.t, s.kind, s.a, s.b, s.x, s.y = t, kind, a, b, x, y
    def apply(s, fr, t):
        if s.t - s.a < t < s.t: u = ((t - s.t + s.a) / s.a) ** 2.6; side = 0
        elif s.t <= t < s.t + s.b: u = (1 - (t - s.t) / s.b) ** 4.2; side = 1
        else: return fr
        if s.kind in ('in', 'out'):
            k = math.exp(({'in': 1.25, 'out': -.75}[s.kind] if side == 0 else {'in': -.8, 'out': 1.2}[s.kind]) * u); return zoomblur(scale(fr, k, s.x if side == 0 else W / 2, s.y if side == 0 else H / 2), .42 * u)
        d = (-1 if s.kind == 'left' else 1) * W * .85 * u * (1 if side == 0 else -1); o = cv2.warpAffine(fr, np.float32([[1, 0, d], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT); n = int(170 * u) | 1; return np.ascontiguousarray(cv2.blur(o, (n, 1)) if n > 3 else o)
