"""Satellite look + hard, fast transitions (techniques studied from the owner's reference channel, Dec 30 2026).
All artwork, maps and code here are our own; only the editing techniques are shared.

SatMap(sources)          world satellite, any zoom, never mirrored at the edge
fill()                   see-through colour over real terrain + inner glow + thin bright edge
label() / caption()      glowing headline words / small white captions with yellow key words
TR.snap/iris/pull/push/divider/reveal/spin   transitions; each takes frame functions and progress 0..1"""
import cv2, math, numpy as np, cairocffi as C
from geo import my, myv
W, H = 1080, 1920
def cl(x): return 0. if x < 0 else 1. if x > 1 else x
def out5(x): return 1 - (1 - cl(x)) ** 5
def in3(x): return cl(x) ** 3
def io(x): x = cl(x); return x * x * (3 - 2 * x)
def rgb(h, a=1.): h = h.lstrip('#'); return (int(h[:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
class SatMap:
    """src = [(array HxWx3 BGR in Mercator, lon0, lat_top, ppd)...] finest first"""
    def __init__(s, src):
        s.L = []
        for a, l0, lt, p in src:
            lv = [(a, p)]
            while lv[-1][0].shape[1] > 1500: lv.append((cv2.resize(np.ascontiguousarray(lv[-1][0]) if lv[-1][0].size < 9e8 else np.ascontiguousarray(lv[-1][0][::1]), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), lv[-1][1] / 2))
            s.L.append((lv, l0, my(lt)))
    def render(s, cam):
        lon, lat, z = cam; best = None
        for lv, l0, yt in s.L:
            a0, p0 = lv[0]; h, w = a0.shape[:2]
            x0, x1 = lon - W / 2 / z, lon + W / 2 / z; y0, y1 = my(lat) + H / 2 / z, my(lat) - H / 2 / z
            if x0 >= l0 - .02 and x1 <= l0 + w / p0 + .02 and y0 <= yt + .02 and y1 >= yt - h / p0 - .02: best = (lv, l0, yt); break
            best = best or (lv, l0, yt)
        lv, l0, yt = best; a, p = lv[0]
        for b, q in lv:
            if q >= z * .9: a, p = b, q
        k = z / p; cx, cy = (lon - l0) * p, (yt - my(lat)) * p; hw, hh = W / 2 / k + 3, H / 2 / k + 3
        X0, Y0 = int(max(0, cx - hw)), int(max(0, cy - hh)); X1, Y1 = int(min(a.shape[1], cx + hw + 1)), int(min(a.shape[0], cy + hh + 1))
        M = np.float32([[k, 0, W / 2 - (cx - X0) * k], [0, k, H / 2 - (cy - Y0) * k]])
        o = cv2.warpAffine(np.ascontiguousarray(a[Y0:Y1, X0:X1]), M, (W, H), flags=cv2.INTER_CUBIC if k > 1.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if k > 1.3: o = cv2.addWeighted(o, 1.5, cv2.GaussianBlur(o, (0, 0), k * .9), -.5, 0)
        return cv2.cvtColor(o, cv2.COLOR_BGR2BGRA)
def fill(c, paths, col, a=1., edge='#ffffff', glow=1., strength=.5):
    """paths(c) must add the closed shapes in screen px"""
    if a <= .01: return
    c.save(); c.set_fill_rule(C.FILL_RULE_EVEN_ODD); c.set_line_join(C.LINE_JOIN_ROUND); r, g, b, _ = rgb(col)
    for w, al in ((34, .07), (22, .10), (12, .16)):
        c.new_path(); paths(c); c.set_source_rgba(r, g, b, al * a * glow); c.set_line_width(w); c.stroke()
    c.new_path(); paths(c); c.set_source_rgba(r, g, b, strength * a); c.fill_preserve(); c.clip()
    for w, al in ((40, .10), (20, .16), (9, .22)):
        c.new_path(); paths(c); c.set_source_rgba(r, g, b, al * a); c.set_line_width(w); c.stroke()
    c.restore(); c.save(); c.new_path(); paths(c); c.set_source_rgba(*rgb(edge, .85 * a)); c.set_line_width(2.6); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke(); c.restore()
def _font(c, size, it=False): c.select_font_face('Montserrat', C.FONT_SLANT_ITALIC if it else C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); c.set_font_size(size)
def label(c, s, x, y, size, col='#ffffff', a=1., k=1., glow='#1f6bff', rot=0.):
    if a <= .01 or k <= .01: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); _font(c, size); e = c.text_extents(s); px, py = -e[2] / 2 - e[0], -e[3] / 2 - e[1]; c.set_line_join(C.LINE_JOIN_ROUND)
    if glow:
        for w, al in ((46, .07), (30, .11), (17, .18), (8, .3)): c.move_to(px, py); c.text_path(s); c.set_source_rgba(*rgb(glow, al * a)); c.set_line_width(w); c.stroke()
    c.move_to(px + 2, py + 5); c.text_path(s); c.set_source_rgba(0, 0, 0, .5 * a); c.fill(); c.move_to(px, py); c.text_path(s); c.set_source_rgba(*rgb(col, a)); c.fill(); c.restore()
def caption(c, s, keys=(), y=H * .73, size=46, a=1.):
    _font(c, size); ws = s.split(' '); sp = size * .3; wd = [c.text_extents(w)[4] for w in ws]; x = W / 2 - (sum(wd) + sp * (len(ws) - 1)) / 2
    for w, d in zip(ws, wd):
        hot = w.lower().strip(".,?!'") in keys or w[:1].isdigit()
        for dx, dy, al in ((0, 3, .55), (0, 0, 0)):
            c.move_to(x + dx, y + dy); c.text_path(w)
            if al: c.set_source_rgba(0, 0, 0, al * a); c.set_line_width(7); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
            else: c.set_source_rgba(*rgb('#ffd83d' if hot else '#ffffff', a)); c.fill()
        x += d + sp
def zoomblur(fr, amt, n=0):
    if amt < .012: return fr
    n = n or min(28, 6 + int(amt * 75)); sm = cv2.resize(fr, (W // 2, H // 2), interpolation=cv2.INTER_AREA) if amt > .1 else None
    if sm is not None:
        w, h = W // 2, H // 2; acc = np.zeros(sm.shape, np.float32)
        for i in range(n): k = 1 + amt * i / (n - 1); acc += cv2.warpAffine(sm, np.float32([[k, 0, w / 2 * (1 - k)], [0, k, h / 2 * (1 - k)]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
        return np.ascontiguousarray(cv2.resize((acc / n).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR))
    acc = np.zeros(fr.shape, np.float32)
    for i in range(n): k = 1 + amt * i / (n - 1); acc += cv2.warpAffine(fr, np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H / 2 * (1 - k)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return np.ascontiguousarray((acc / n).astype(np.uint8))
def shiftblur(fr, px):
    k = int(abs(px)) | 1; return fr if k < 5 else cv2.blur(fr, (k, 1))
class TR:
    """Call with x = progress 0..1. `A`/`B` are finished frames, `camB` moves are done by the caller through snap_z()."""
    dur = dict(snap=.75, iris=.42, pull=.55, push=.5, divider=.55, reveal=.6, spin=.8)
    @staticmethod
    def snap_z(x, start=6.):
        """multiply the camera zoom by this: new shot starts buried in the terrain and shoots back in ~0.25 s, then settles"""
        return math.exp(math.log(start) * (1 - out5(x)))
    @staticmethod
    def snap(A, B, x): return zoomblur(B, .32 * (1 - cl(x)) ** 6)
    @staticmethod
    def iris(A, B, x):
        """soft black ball sweeps right-to-left across the frame and leaves the new shot behind it"""
        cx = W * (1.62 - 2.6 * cl(x)); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt((xx - cx) ** 2 + ((yy - H * .5) * .82) ** 2); R = W * .70
        ball = np.clip((R + 110 - d) / 220, 0, 1); ball = ball * ball * (3 - 2 * ball); new = (xx > cx)[..., None]
        return np.ascontiguousarray((np.where(new, B, A) * (1 - ball[..., None])).astype(np.uint8) | np.array([0, 0, 0, 255], np.uint8))
    @staticmethod
    def pull(A, B, x):
        """old shot collapses away with zoom blur, new subject rushes in oversized and settles"""
        if x < .42:
            u = in3(x / .42); k = 1 - .38 * u; f = cv2.warpAffine(A, np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H / 2 * (1 - k)]]), (W, H), borderMode=cv2.BORDER_REPLICATE); return zoomblur(f, .5 * u)
        u = out5((x - .42) / .58); k = 1 + 1.1 * (1 - u); f = cv2.warpAffine(B, np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H / 2 * (1 - k)]]), (W, H), borderMode=cv2.BORDER_REPLICATE); return zoomblur(f, .25 * (1 - u))
    @staticmethod
    def push(A, B, x):
        """new shot shoves the old one out to the left"""
        u = 1 - (1 - x) ** 4 if x > .35 else (1 - .65 ** 4) * in3(x / .35); s = int(W * u); v = 150 * math.sin(math.pi * cl(x * 1.15)); o = np.empty_like(A)
        if s < W: o[:, :W - s] = A[:, s:]
        if s > 0: o[:, W - s:] = B[:, :s]
        return np.ascontiguousarray(shiftblur(o, v))
    @staticmethod
    def divider(A, B, x, stop=1.):
        """clean white line slides across; stop=.5 holds as a split-screen comparison"""
        s = int(W * stop * out5(x)); o = A.copy()
        if s: o[:, W - s:] = B[:, W - s:]
        if 0 < s < W: o[:, max(0, W - s - 4):W - s + 4] = 255
        return o
    _n = None
    @classmethod
    def reveal(c, A, B, x):
        """new world bursts out of the subject with a torn, cloud-like edge"""
        if c._n is None:
            r = np.random.default_rng(4); n = sum(cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H // q, W // q)).astype(np.float32), (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC) * a for q, a in ((24, 1.), (10, .55), (4, .3))); c._n = n / np.abs(n).max()
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); c._d = np.hypot(xx - W / 2, yy - H * .46)
        m = np.clip((H * .72 * io(x) - c._d + c._n * 330 * (1 - .3 * x)) / 26, 0, 1)[..., None] if x > 0 else 0.
        return np.ascontiguousarray((A * (1 - m) + B * m).astype(np.uint8))
def history(fr, a=1.):
    """dark, drained map with a spotlight for the grim / long-ago part"""
    global _V
    try: _V
    except NameError: yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); _V = np.clip(1.3 - ((xx - W / 2) / (W * .72)) ** 2 - ((yy - H * .47) / (H * .42)) ** 2, .22, 1.12)[..., None]
    g = cv2.cvtColor(cv2.cvtColor(fr[..., :3], cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); o = (g * .82 + fr[..., :3] * .18) * _V * np.array([.80, .84, .90], np.float32)
    fr = fr.copy(); fr[..., :3] = np.clip(fr[..., :3] * (1 - a) + o * a, 0, 255).astype(np.uint8); return fr
