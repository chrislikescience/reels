# 2.5D motion engine for map-story shorts. 1080x1920, BGRA frames, cairo overlays.
import cv2, numpy as np, cairocffi as C, json, math, random, os, sys
sys.path.insert(0, '/home/claude/mi')
from geo import my, myv
W, H, FPS = 1080, 1920, 30
ROOT = '/home/claude/tur'
D = json.load(open(f'{ROOT}/lines.json')); END = D['dur']
def wt(sid, word, k=0):
    L = next(l for l in D['lines'] if l['id'] == sid)
    h = [w for w in L['words'] if w['w'].lower().strip(".,?!'\"") == word.lower()]
    if not h: h = [w for w in L['words'] if w['w'].lower().startswith(word.lower())]
    return h[k]['t0']
def lt0(sid): return next(l for l in D['lines'] if l['id'] == sid)['t0']
def lt1(sid): return next(l for l in D['lines'] if l['id'] == sid)['t1']
# ---------- easing
def cl(x, a=0., b=1.): return max(a, min(b, x))
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ei(x): x = cl(x); return x ** 3
def back(x, s=1.7): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def lerp(a, b, x): return a + (b - a) * x
def keys(t, K, ease=eio):
    """K = [(t, value_or_tuple), ...] eased between keys"""
    if t <= K[0][0]: return K[0][1]
    for (t0, v0), (t1, v1) in zip(K, K[1:]):
        if t <= t1:
            x = ease((t - t0) / max(1e-6, t1 - t0))
            if isinstance(v0, tuple): return tuple(lerp(a, b, x) for a, b in zip(v0, v1))
            return lerp(v0, v1, x)
    return K[-1][1]
def win(t, a, b, i=.25, o=.25): return eio((t - a) / i) * (1 - eio((t - (b - o)) / o))
# ---------- colours / fonts
def rgb(h, a=1.): h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
SERIF, SANS = 'Playfair Display', 'Roboto'
# ---------- map
MAPS = []
def load_map():
    for fn, box_ in (('map_ist', (28.70, 29.40, 40.78, 41.38, 3000.)), ('map_close', (27.6, 30.6, 39.6, 42.6, 1000.)), ('map_wide', (19., 47., 33., 46.5, 130.))):
        im = cv2.cvtColor(cv2.imread(f'{ROOT}/{fn}.png'), cv2.COLOR_BGR2BGRA); pyr = [im]
        for i in range(3): pyr.append(cv2.pyrDown(pyr[-1]))
        MAPS.append((pyr, box_))
def S(cam, lon, lat):
    clon, clat, z = cam
    return W / 2 + (lon - clon) * z, H / 2 + (my(clat) - my(lat)) * z
def Sv(cam, pts):
    clon, clat, z = cam; p = np.asarray(pts, float)
    return np.stack([W / 2 + (p[:, 0] - clon) * z, H / 2 + (my(clat) - myv(p[:, 1])) * z], 1)
def render_map(cam):
    clon, clat, z = cam
    l0, l1 = clon - W / 2 / z, clon + W / 2 / z; y0v, y1v = my(clat) + H / 2 / z, my(clat) - H / 2 / z
    pick = MAPS[-1]
    for pyr, (a0, a1, b0, b1, ppd) in MAPS:
        if z > ppd * .35 and l0 >= a0 and l1 <= a1 and y0v <= my(b1) and y1v >= my(b0): pick = (pyr, (a0, a1, b0, b1, ppd)); break
    pyr, (a0, a1, b0, b1, ppd) = pick; Y0_ = my(b1)
    s = z / ppd; lv = 0
    while s < .55 and lv < 3: s *= 2; lv += 1
    M = np.float32([[s, 0, W / 2 - (clon - a0) * z], [0, s, H / 2 - (Y0_ - my(clat)) * z]])
    return cv2.warpAffine(pyr[lv], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
# ---------- sprites
_SP = {}
def sprite(name):
    if name not in _SP:
        fn = f'{ROOT}/cut/{name}.png'
        a = cv2.imread(fn, cv2.IMREAD_UNCHANGED) if os.path.exists(fn) else None
        if a is None:
            a = np.zeros((400, 200, 4), np.uint8); cv2.rectangle(a, (5, 5), (195, 395), (60, 60, 200, 255), 6); cv2.putText(a, name[:8], (10, 200), 0, 1.1, (60, 60, 200, 255), 3)
        al = a[..., 3:4].astype(np.float32) / 255; pm = (a[..., :3] * al).astype(np.uint8)
        b = np.ascontiguousarray(np.dstack([pm, a[..., 3]]))
        s = C.ImageSurface.create_for_data(memoryview(b).cast('B'), C.FORMAT_ARGB32, b.shape[1], b.shape[0], b.shape[1] * 4)
        _SP[name] = (s, b, b.shape[1], b.shape[0])
    return _SP[name]
def contact_shadow(c, x, y, w, a=.35, sq=.18):
    c.save(); c.translate(x, y); c.scale(w / 2, w / 2 * sq)
    g = C.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.arc(0, 0, 1, 0, 6.3); c.fill(); c.restore()
def draw_sprite(c, name, x, y, h, a=1., flip=False, rot=0., sx=1., sy=1., anchor=(.5, 1.), shadow=True, bob=0., t=0., ph=0.):
    """draw sprite with its anchor (default bottom-centre) at x,y, height h px"""
    if a <= 0.01 or h <= 1: return
    s, _, iw, ih = sprite(name); k = h / ih
    yb = -abs(math.sin(t * 6 + ph)) * bob * h * .06
    if shadow: contact_shadow(c, x, y + 2, iw * k * .8 * sx, .35 * a)
    c.save(); c.translate(x, y + yb); c.rotate(rot); c.scale(k * sx * (-1 if flip else 1), k * sy)
    c.translate(-iw * anchor[0], -ih * anchor[1]); p = C.SurfacePattern(s); p.set_filter(C.FILTER_GOOD); c.set_source(p); c.paint_with_alpha(a); c.restore()
def pop(t, t0, d=.35): return back((t - t0) / d) if t >= t0 else 0.
# ---------- shapes on map
def path_rings(c, cam, rings):
    for r in rings:
        p = Sv(cam, r); c.move_to(*p[0])
        for q in p[1:]: c.line_to(*q)
        c.close_path()
def region(c, cam, rings, col, a=1., lift=0., outline='#3a2a1a', ow=3., hatch=False):
    if a <= .01: return
    off = 4 + 14 * lift
    c.save(); c.set_fill_rule(C.FILL_RULE_EVEN_ODD)
    for k, (dx, al) in enumerate(((off, .10), (off * .7, .10), (off * .4, .12))):
        c.save(); c.translate(dx * .3, dx); path_rings(c, cam, rings); c.set_source_rgba(0, 0, 0, al * a); c.fill(); c.restore()
    c.translate(0, -off * .5); path_rings(c, cam, rings)
    r_, g_, b_, _ = rgb(col); c.set_source_rgba(r_, g_, b_, a * (.82 if cam[2] < 400 else .58)); c.fill_preserve()
    if hatch:
        c.save(); c.clip_preserve(); c.set_source_rgba(0, 0, 0, .22 * a); c.set_line_width(4)
        for x in range(-H, W + H, 26): c.move_to(x, 0); c.line_to(x + H, H)
        c.stroke(); c.restore(); path_rings(c, cam, rings)
    c.set_source_rgba(*rgb(outline, .9 * a)); c.set_line_width(ow); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
    c.restore()
# ---------- text
def font(c, fam, size, bold=True, italic=False):
    c.select_font_face(fam, C.FONT_SLANT_ITALIC if italic else C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD if bold else C.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def ext(c, s): e = c.text_extents(s); return e[0], e[1], e[2], e[3], e[4]
def text(c, s, x, y, size, col='#ffffff', a=1., fam=SANS, bold=True, italic=False, stroke=None, sw=0, shadow=.5, k=1., rot=0., spacing=0):
    if a <= .01: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); font(c, fam, size, bold, italic)
    if spacing: s2 = s
    xb, yb, tw, th, xa = ext(c, s); px, py = -tw / 2 - xb, -th / 2 - yb
    if shadow:
        for d, al in ((6, .25), (3, .35)):
            c.move_to(px + d * .4, py + d); c.text_path(s); c.set_source_rgba(0, 0, 0, al * a * shadow); c.fill()
    if stroke:
        c.move_to(px, py); c.text_path(s); c.set_source_rgba(*rgb(stroke, a)); c.set_line_width(sw); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
    c.move_to(px, py); c.text_path(s); c.set_source_rgba(*rgb(col, a)); c.fill(); c.restore()
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def bubble(c, s, x, y, k, size=46, tail=(-.3, 1), think=False, col='#ffffff', tcol='#1d1d1d'):
    """speech bubble whose tail tip is at x,y; k=scale 0..1"""
    if k <= .01: return
    font(c, SANS, size); xb, yb, tw, th, xa = ext(c, s)
    bw, bh = tw + size * 1.3, size * 2.0
    c.save(); c.translate(x, y); c.scale(k, k)
    bx, by = -bw * (.5 + tail[0] * .6), -bh - size * 1.1
    # shadow
    c.save(); c.translate(4, 7); rrect(c, bx, by, bw, bh, bh / 2.2); c.set_source_rgba(0, 0, 0, .22); c.fill(); c.restore()
    rrect(c, bx, by, bw, bh, bh / 2.2); c.set_source_rgba(*rgb(col)); c.fill_preserve()
    c.set_source_rgba(*rgb('#2b2b2b')); c.set_line_width(4); c.stroke()
    if think:
        for i, (dx, dy, r) in enumerate(((0, -12, 9), (8, -38, 14))): c.arc(dx, dy - 10, r, 0, 6.3); c.set_source_rgba(*rgb(col)); c.fill_preserve(); c.set_source_rgba(*rgb('#2b2b2b')); c.stroke()
    else:
        tx = bx + bw * (.5 + tail[0] * .6) - bw * .5 + bw * .5
        c.move_to(-18 + 0, by + bh - 2); c.line_to(0, 0); c.line_to(18, by + bh - 2); c.set_source_rgba(*rgb(col)); c.fill_preserve()
        c.set_source_rgba(*rgb('#2b2b2b')); c.set_line_width(4); c.stroke()
        c.rectangle(-16, by + bh - 7, 32, 6); c.set_source_rgba(*rgb(col)); c.fill()
    c.move_to(bx + bw / 2 - tw / 2 - xb, by + bh / 2 - th / 2 - yb); c.set_source_rgba(*rgb(tcol)); c.text_path(s); c.fill()
    c.restore()
def nametag(c, s, x, y, k, size=40):
    if k <= .01: return
    font(c, SERIF, size); xb, yb, tw, th, xa = ext(c, s); bw, bh = tw + 60, size * 1.6
    c.save(); c.translate(x, y); c.scale(k, k); c.rotate(-.03)
    c.save(); c.translate(5, 8); rrect(c, -bw / 2, -bh / 2, bw, bh, 8); c.set_source_rgba(0, 0, 0, .3); c.fill(); c.restore()
    g = C.LinearGradient(0, -bh / 2, 0, bh / 2); g.add_color_stop_rgba(0, *rgb('#f4e4bc')[:3], 1); g.add_color_stop_rgba(1, *rgb('#d9c08a')[:3], 1)
    rrect(c, -bw / 2, -bh / 2, bw, bh, 8); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*rgb('#6b4a22')); c.set_line_width(4); c.stroke()
    c.move_to(-tw / 2 - xb, -th / 2 - yb); c.text_path(s); c.set_source_rgba(*rgb('#3b2410')); c.fill(); c.restore()
# ---------- particles
def snow(c, t, n=160, a=1., seed=1, speed=1.):
    r = random.Random(seed)
    for i in range(n):
        x0, ph, sz, sp = r.uniform(0, W), r.uniform(0, 100), r.uniform(3, 11), r.uniform(.6, 1.4) * speed
        y = ((ph * 37 + t * 220 * sp) % (H + 40)) - 20; x = x0 + math.sin(t * 1.3 + ph) * 25
        c.arc(x, y, sz, 0, 6.3); c.set_source_rgba(1, 1, 1, a * (.5 + .5 * (sz / 11))); c.fill()
def smoke(c, x, y, t, t0, n=7, scale=1., seed=2):
    if t < t0: return
    r = random.Random(seed); age = t - t0
    for i in range(n):
        d = r.uniform(0, .25); a = age - d
        if a < 0: continue
        rr = (18 + a * 90) * scale * r.uniform(.7, 1.2); al = max(0, .55 - a * .35)
        px = x + r.uniform(-30, 30) * scale + a * r.uniform(-20, 20); py = y - a * 120 * scale * r.uniform(.6, 1.2)
        g = C.RadialGradient(px, py, 0, px, py, rr); g.add_color_stop_rgba(0, .92, .92, .9, al); g.add_color_stop_rgba(1, .92, .92, .9, 0)
        c.set_source(g); c.arc(px, py, rr, 0, 6.3); c.fill()
def flash(c, x, y, t, t0, size=60):
    a = 1 - (t - t0) / .15
    if 0 < a <= 1:
        g = C.RadialGradient(x, y, 0, x, y, size); g.add_color_stop_rgba(0, 1, .95, .7, a); g.add_color_stop_rgba(1, 1, .6, .1, 0)
        c.set_source(g); c.arc(x, y, size, 0, 6.3); c.fill()
def sparkle(c, x, y, s, a):
    if a <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s); c.move_to(0, -1); c.curve_to(.12, -.12, .12, -.12, 1, 0); c.curve_to(.12, .12, .12, .12, 0, 1)
    c.curve_to(-.12, .12, -.12, .12, -1, 0); c.curve_to(-.12, -.12, -.12, -.12, 0, -1); c.set_source_rgba(1, 1, .9, a); c.fill(); c.restore()
def coins(c, t, t0, n=40, seed=4, a=1.):
    if t < t0: return
    r = random.Random(seed)
    for i in range(n):
        d = r.uniform(0, 1.2); age = t - t0 - d
        if age < 0: continue
        x = r.uniform(80, W - 80); y = -60 + age * 900 + 400 * age * age
        if y > H + 60: continue
        sp = math.cos(age * 9 + i); c.save(); c.translate(x, y); c.scale(max(.15, abs(sp)), 1)
        c.arc(0, 0, 26, 0, 6.3); c.set_source_rgba(*rgb('#f2c14e', a)); c.fill_preserve(); c.set_source_rgba(*rgb('#9a6a12', a)); c.set_line_width(4); c.stroke(); c.restore()
def dashed_line(c, pts, prog, col='#c0392b', w=7, dash=(22, 14), a=1., glow=False):
    """draw polyline (screen px) revealed up to prog 0..1"""
    if prog <= 0 or a <= 0: return
    seg = np.hypot(*np.diff(pts, axis=0).T); tot = seg.sum(); lim = tot * cl(prog); acc = 0
    c.move_to(*pts[0])
    for (p, q), s_ in zip(zip(pts, pts[1:]), seg):
        if acc + s_ >= lim: f = (lim - acc) / max(s_, 1e-6); c.line_to(p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f); break
        c.line_to(*q); acc += s_
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_dash(dash) if dash else c.set_dash([])
    if glow:
        cp = c.copy_path(); c.set_source_rgba(*rgb(col, .35 * a)); c.set_line_width(w * 3); c.stroke(); c.append_path(cp)
    c.set_source_rgba(*rgb(col, a)); c.set_line_width(w); c.stroke(); c.set_dash([])
def arrow(c, x0, y0, x1, y1, col='#ffffff', w=12, a=1.):
    if a <= 0: return
    ang = math.atan2(y1 - y0, x1 - x0); c.set_source_rgba(0, 0, 0, .3 * a); c.set_line_width(w + 6); c.set_line_cap(C.LINE_CAP_ROUND)
    for dx in (4,):
        c.move_to(x0 + dx, y0 + dx); c.line_to(x1 + dx, y1 + dx); c.stroke()
    c.set_source_rgba(*rgb(col, a)); c.set_line_width(w); c.move_to(x0, y0); c.line_to(x1 - math.cos(ang) * w, y1 - math.sin(ang) * w); c.stroke()
    L_ = w * 3; c.move_to(x1, y1); c.line_to(x1 - L_ * math.cos(ang - .5), y1 - L_ * math.sin(ang - .5)); c.line_to(x1 - L_ * math.cos(ang + .5), y1 - L_ * math.sin(ang + .5)); c.close_path(); c.fill()
# ---------- background plates (cutaways)
_BG = {}
def bgplate(name):
    if name not in _BG:
        im = cv2.imread(f'{ROOT}/art/{name}.jpg') if os.path.exists(f'{ROOT}/art/{name}.jpg') else cv2.imread(f'{ROOT}/art/{name}.png')
        if im is None:
            im = np.zeros((1536, 864, 3), np.uint8); im[:] = (90, 110, 130); cv2.putText(im, 'BG: ' + name, (60, 700), 0, 2, (255, 255, 255), 4)
        h, w = im.shape[:2]; k = max(W / w, H / h) * 1.25  # headroom for camera moves
        im = cv2.resize(im, (int(w * k), int(h * k)), interpolation=cv2.INTER_LANCZOS4)
        _BG[name] = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)
    return _BG[name]
def render_plate(name, zoom=1., cx=.5, cy=.5, blur=0):
    im = bgplate(name); h, w = im.shape[:2]; base = max(W / w, H / h); s = base * zoom
    M = np.float32([[s, 0, W / 2 - cx * w * s], [0, s, H / 2 - cy * h * s]])
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if blur: out = cv2.GaussianBlur(out, (0, 0), blur)
    return out
# ---------- frame helpers
def cairo_on(fr):
    s = C.ImageSurface.create_for_data(memoryview(fr).cast('B'), C.FORMAT_ARGB32, W, H, W * 4); return s, C.Context(s)
def grade(fr, warm=0., vign=.35, contrast=1.04):
    f = fr[..., :3].astype(np.float32)
    f = (f - 128) * contrast + 128
    if warm: f[..., 2] *= 1 + warm; f[..., 0] *= 1 - warm * .7
    if vign:
        global _VG
        try: _VG
        except NameError:
            yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W * .72)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
            _VG = np.clip(d, 0, 1.4)[..., None] ** 2.2
        f *= 1 - vign * _VG
    fr[..., :3] = np.clip(f, 0, 255).astype(np.uint8); return fr
def mblur(fr, dx, dy=0):
    k = int(abs(dx) + abs(dy)) // 2 * 2 + 1
    if k < 3: return fr
    if abs(dx) >= abs(dy): return cv2.blur(fr, (k, 1))
    return cv2.blur(fr, (1, k))
