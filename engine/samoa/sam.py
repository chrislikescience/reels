import sys, math, json, random, subprocess, numpy as np, cv2, cairocffi as C
from cine import *; from geostyle import fill, label, caption, _font
from flow import Flow
sys.path.insert(0, '.')
GR = Ground(np.load('pac.npy'), -235., 40., 60.); GR.set_patch(np.load('loc.npy'), -174.6, -9.6, 560.)

_w = np.asarray(np.load('/home/claude/reels/world15.npy')); _e = cv2.resize(cv2.imread('/home/claude/aut/world_eq.jpg'), (5400, 2700), interpolation=cv2.INTER_CUBIC).astype(np.float32); _g = cv2.cvtColor(_w, cv2.COLOR_BGR2GRAY).astype(np.float32); _e *= (1 + np.clip((_g - cv2.GaussianBlur(_g, (0, 0), 9)) / 38, -.5, .8))[..., None]; EQ = cv2.cvtColor(np.clip(_e, 0, 255).astype(np.uint8), cv2.COLOR_BGR2BGRA); EQH, EQW = EQ.shape[:2]; YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
RG = {k: [np.array(r) for r in v] for k, v in json.load(open('rings.json')).items()}
SAM, ASM_ = (-172.1, -13.75), (-170.72, -14.3); GOLD, BLUE, RED = '#ffb51f', '#2f86ff', '#ff3b30'
L0 = [(-180, 40), (-180, 3), (-163, 3), (-162.5, 5), (-156, 5), (-151.5, -6), (-151.5, -10.5), (-157, -10.5), (-163, -6), (-172.6, -7), (-173.3, -10), (-173.3, -13), (-173.2, -15.2), (-172.9, -15.7), (-172.8, -30), (-172.8, -45), (-180, -51), (-180, -54.5)]
L1 = list(L0); L1[9:14] = [(-168.6, -7), (-170.2, -10), (-171.2, -13), (-171.2, -15.0), (-172.6, -15.7)]
def line(u): a, b = np.array(L0, float), np.array(L1, float); return a + (b - a) * u
def dense(p, n=14): return np.vstack([np.linspace(a, b, n, endpoint=False) for a, b in zip(p, p[1:])] + [p[-1:]])
def path(c, q):
    c.move_to(*q[0])
    for r in q[1:]: c.line_to(*r)
def days(c, xy, u, t, a=1.):
    """the hero idea: the ocean itself is painted in two days"""
    q = xy(dense(line(u)))
    for left, col, al in ((True, (.10, .86, .84), .36), (False, (.02, .03, .17), .66)):
        path(c, q); far = -9000 if left else 12000; c.line_to(far, q[-1][1] + 9000); c.line_to(far, q[0][1] - 9000); c.close_path(); c.set_source_rgba(*col, al * a); c.fill()
    c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND); path(c, q); cp = c.copy_path(); c.new_path()
    for w, al, col in ((70, .10, (1, .8, .4)), (38, .18, (1, .85, .5)), (18, .4, (1, .93, .7)), (7, 1., (1, 1, 1))): c.append_path(cp); c.set_source_rgba(*col, al * a); c.set_line_width(w); c.stroke()
    c.append_path(cp); c.set_dash([26, 90], -t * 420); c.set_source_rgba(1, .78, .2, a); c.set_line_width(12); c.stroke(); c.set_dash([])
def isle(c, xy, code, col, a=1., st=.55): fill(c, lambda c: [(path(c, xy(r)), c.close_path()) for r in RG[code]], col, a, strength=st)
def pop(t, t0, d=.42): x = cl((t - t0) / d) - 1; return 0. if t < t0 else 1 + 2.9 * x ** 3 + 1.9 * x ** 2
def rr(c, x, y, w, h, r): c.new_sub_path(); [c.arc(px, py, r, a, a + math.pi / 2) for px, py, a in ((x + w - r, y + r, -math.pi / 2), (x + w - r, y + h - r, 0), (x + r, y + h - r, math.pi / 2), (x + r, y + r, math.pi))]; c.close_path()
def page(c, top, big, k, col=RED, rot=0., sh=1., a=1., sub=None):
    """calendar page, 400 x 470 units, centred"""
    c.save(); c.rotate(rot); c.scale(k, k)
    for d, al in ((34, .10), (20, .14), (9, .2)): rr(c, -200 - d * .3, -235 + d * .6, 400 + d * .6, 470 + d * .5, 34); c.set_source_rgba(0, 0, 0, al * sh * a); c.fill()
    rr(c, -200, -235, 400, 470, 28); g = C.LinearGradient(0, -235, 0, 235); g.add_color_stop_rgba(0, 1, 1, 1, a); g.add_color_stop_rgba(1, .88, .89, .93, a); c.set_source(g); c.fill()
    c.save(); rr(c, -200, -235, 400, 470, 28); c.clip(); c.rectangle(-200, -235, 400, 122); c.set_source_rgba(*rgb(col, a)); c.fill(); c.rectangle(-200, -113, 400, 7); c.set_source_rgba(0, 0, 0, .16 * a); c.fill(); c.restore()
    for x in (-105, 105): c.arc(x, -235, 15, 0, 6.3); c.set_source_rgba(.13, .14, .2, a); c.fill(); rr(c, x - 7, -272, 14, 56, 7); c.set_source_rgba(.75, .77, .82, a); c.fill()
    for s, y, z, f in ((top, -172, 70, '#ffffff'), (big, 38, 235, '#1b1f2e'), (sub, 178, 46, '#8a90a0')):
        if s: _font(c, z); e = c.text_extents(s); c.move_to(-e[2] / 2 - e[0], y - e[3] / 2 - e[1]); c.set_source_rgba(*rgb(f, a)); c.show_text(s)
    c.restore()
def pin(c, x, y, k, t, ph, top, big, col, s=.42):
    if k <= .01: return
    yb = y - 250 * k + 9 * math.sin(t * 2.6 + ph); c.save(); c.translate(x, y); c.scale(1, .35); c.arc(0, 0, 34 * k, 0, 6.3); c.set_source_rgba(0, 0, 0, .45); c.fill(); c.restore()
    c.move_to(x, y); c.line_to(x, yb + 90 * k); c.set_line_width(7); c.set_source_rgba(1, 1, 1, .95); c.stroke(); c.save(); c.translate(x, yb); page(c, top, big, s * k, col, .05 * math.sin(t * 1.9 + ph)); c.restore()
def globe(lon0, lat0, R, cx=W / 2, cy=H * .47):
    x = (XX - cx) / R; y = -(YY - cy) / R; r2 = x * x + y * y; z = np.sqrt(np.clip(1 - r2, 0, 1)); la = math.radians(lat0)
    lat = np.arcsin(np.clip(y * math.cos(la) + z * math.sin(la), -1, 1)); lon = np.degrees(math.radians(lon0) + np.arctan2(x, z * math.cos(la) - y * math.sin(la)))
    g = cv2.remap(EQ, (((lon + 180) % 360) / 360 * EQW).astype(np.float32), ((90 - np.degrees(lat)) / 180 * EQH).astype(np.float32), cv2.INTER_LINEAR)
    sun = np.clip(x * -.55 + y * .45 + z * .75, 0, 1); rim = np.clip(1 - z, 0, 1) ** 3; g = g.astype(np.float32); g[..., :3] = g[..., :3] * (.18 + 1.05 * sun[..., None]) + rim[..., None] * np.array([190, 120, 50]) * (.3 + sun[..., None])
    rr_ = np.sqrt(r2); bg = np.zeros((H, W, 4), np.float32); v = YY / H; bg[..., 0] = 46 + 26 * v; bg[..., 1] = 44 - 26 * v; bg[..., 2] = 10; gl = np.exp(-np.clip(rr_ - 1, 0, 9) * 9)[..., None]; bg[..., :3] += gl * np.array([170, 105, 40]) + ST
    e = np.clip((1 - rr_) * R / 1.6, 0, 1)[..., None]; o = g * e + bg * (1 - e); o[..., 3] = 255; return np.ascontiguousarray(np.clip(o, 0, 255).astype(np.uint8))
_r = np.random.default_rng(2); ST = np.zeros((H, W, 1), np.float32)
for _ in range(330): ST[_r.integers(H), _r.integers(W)] = _r.uniform(90, 255)
ST = cv2.GaussianBlur(ST, (0, 0), 1.1)[..., None] * 3
def gxy(lon, lat, lon0, lat0, R, cx=W / 2, cy=H * .47): a, b, d = map(math.radians, (lat, lon - lon0, lat0)); return cx + math.cos(a) * math.sin(b) * R, cy - (math.cos(d) * math.sin(a) - math.sin(d) * math.cos(a) * math.cos(b)) * R, math.sin(d) * math.sin(a) + math.cos(d) * math.cos(a) * math.cos(b)
def track(K, t):
    if t <= K[0][0]: return K[0][1]
    for (a, p), (b, q) in zip(K, K[1:]):
        if t <= b: x = io((t - a) / (b - a)); return tuple(p[i] + (q[i] - p[i]) * x if i != 2 else math.exp(math.log(p[2]) + math.log(q[2] / p[2]) * x) for i in range(len(p)))
    return K[-1][1]
def drift(t, z): return 26 / z * noise1(t, 1), 22 / z * noise1(t, 4), 1 + .02 * noise1(t, 7), 1.5 * noise1(t * .8, 9)
def ground(t, K, draw):
    lon, lat, z, pit, rol = track(K, t); dx, dy, dz, dr = drift(t, z); cam = (lon + dx, lat + dy, z * dz); return GR.render(cam, draw, pit, rol + dr), cam, pit, rol + dr
def A(t):  # globe spins half the planet and lands on the Pacific
    u = out5(t / 1.75) * .96 + .04 * t / 1.75; lo, la, R = -38 - 134 * u, 34 - 46 * u, 300 + 175 * u + 60 * t; fr = globe(lo, la, R); c = surf(fr)
    for (lon, lat), col, d in ((SAM, GOLD, .72), (ASM_, BLUE, .86)):
        x, y, v = gxy(lon + (.0 if col == GOLD else 6), lat - (0 if col == GOLD else 3), lo, la, R); k = pop(t, d)
        if v > .1 and k > 0:
            for j in range(2): p = (t * 1.5 + j * .5) % 1; c.arc(x, y, 12 + 60 * p, 0, 6.3); c.set_source_rgba(*rgb(col, (1 - p) * k)); c.set_line_width(5); c.stroke()
            c.arc(x, y, 13 * k, 0, 6.3); c.set_source_rgba(*rgb(col)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(4); c.stroke()
    c.get_target().flush(); return fr
KB = [(1.75, (-172.15, -13.95, 560, 46, -8)), (2.55, (-172.0, -13.8, 690, 40, -3)), (3.2, (-170.95, -14.3, 860, 36, 5)), (3.95, (-171.68, -13.98, 415, 26, 3)), (5.6, (-171.64, -14.0, 452, 18, -3))]
def B(t):
    kd = io((t - 3.35) / .7); GR.water.amt = .062 * (1 + .85 * kd)
    def d(c, xy):
        if kd: days(c, xy, 1, t, kd)
        isle(c, xy, 'WSM', GOLD, kd, .30); isle(c, xy, 'ASM', BLUE, kd, .5)
        if 2.5 < t < 3.75:
            p, q = xy([(-171.44, -14.03), (-170.84, -14.33)]); u = io((t - 2.5) / .55); a = 1 - io((t - 3.4) / .3); c.move_to(*p); c.line_to(*(p + (q - p) * u)); c.set_dash([30, 22]); c.set_line_width(11); c.set_source_rgba(*rgb('#ffd83d', a)); c.stroke(); c.set_dash([])
    fr, cam, pi, ro = ground(t, KB, d); c = surf(fr); xs, ys, _ = GR.proj(cam, *SAM, pi, ro); xa, ya, _ = GR.proj(cam, *ASM_, pi, ro)
    label(c, 'SAMOA', xs, ys + 40 + .30 * cam[2], 62, a=cl((t - 1.95) * 5), k=pop(t, 1.95), glow='#ff8a00'); label(c, 'AMERICAN SAMOA', min(xa, W - 215), ya + 50 + .13 * cam[2], 40, a=cl((t - 2.85) * 5), k=pop(t, 2.85))
    if 2.8 < t < 3.75: xm, ym, _ = GR.proj(cam, -171.12, -14.1, pi, ro); label(c, 'under 100 miles', min(W - 230, max(230, xm)), ym - 120, 50, '#ffd83d', a=1 - io((t - 3.4) / .3), k=pop(t, 2.8), glow='#000000')
    pin(c, *GR.proj(cam, -172.42, -13.62, pi, ro)[:2], pop(t, 3.75), t, 0, 'JAN', '1', GOLD, .40); pin(c, xa, ya, pop(t, 4.2), t, 2, 'DEC', '31', BLUE, .33); c.get_target().flush(); return fr
KC = [(5.45, (-172.0, -14.0, 260, 24, 4)), (6.4, (-172.4, -12.6, 62, 32, -4)), (8.7, (-172.0, -13.6, 120, 16, 4))]
TJ = 7.55
def Cc(t):
    GR.water.amt = .062 * 1.6
    x = (t - TJ) / .55; u = 0 if x < 0 else min(1.1, pop(t, TJ, .6))
    def d(c, xy): days(c, xy, u, t); isle(c, xy, 'WSM', GOLD if u > .5 else BLUE, 1, .8); isle(c, xy, 'ASM', BLUE, 1, .8)
    fr, cam, pi, ro = ground(t, KC, d); c = surf(fr); xs, ys, _ = GR.proj(cam, *SAM, pi, ro); a = cl((t - 5.7) * 4)
    x1, y1, _ = GR.proj(cam, -178.2 if t < 7.3 else -176.6, -16.6, pi, ro); x2, y2, _ = GR.proj(cam, -167.6, -16.6, pi, ro); label(c, 'TOMORROW', max(225, x1), min(y1, H * .66), 58, a=a, k=pop(t, 5.75), glow='#ff8a00', rot=-.05); label(c, 'TODAY', min(W - 170, x2), min(y2, H * .66), 58, a=a, k=pop(t, 5.95), rot=.05)
    j = 0 if x < 0 or x > 1.2 else math.sin(math.pi * min(1, x)) ; p = (t * 1.7) % 1; c.arc(xs, ys, 26 + 60 * p, 0, 6.3); c.set_source_rgba(1, 1, 1, 1 - p); c.set_line_width(5); c.stroke()
    label(c, 'SAMOA', xs, ys - 92 - 60 * j, 54, a=a, k=1 + .35 * j, glow='#ff8a00' if u > .5 else '#1f6bff'); c.get_target().flush(); return fr
BGP = None
def Dd(t):  # the calendar loses a page
    global BGP
    if BGP is None:
        g = np.zeros((H + 400, W + 400, 4), np.uint8); yy = np.linspace(0, 1, H + 400)[:, None]; g[..., 0] = 150 - 70 * yy; g[..., 1] = 66 - 34 * yy; g[..., 2] = 14; g[..., 3] = 255
        for s, a in ((58, 16), (290, 34)): g[::s, :, :3] = np.minimum(255, g[::s, :, :3].astype(int) + a); g[:, ::s, :3] = np.minimum(255, g[:, ::s, :3].astype(int) + a)
        BGP = np.ascontiguousarray(g)
    q = t - 8.7; k = 1.0 + .055 * q; ro = .035 * noise1(t, 3) + (-.05 + .03 * q); ox, oy = 200 + 60 * noise1(t * .8, 2) - 40 * q, 200 + 45 * noise1(t * .8, 6); M = np.float32([[math.cos(ro) * k, -math.sin(ro) * k, W / 2], [math.sin(ro) * k, math.cos(ro) * k, H / 2]]); M[:, 2] -= M[:, :2] @ np.array([W / 2 + ox, H / 2 + oy])
    fr = np.ascontiguousarray(cv2.warpAffine(BGP, M, (W, H), borderMode=cv2.BORDER_REFLECT)); c = surf(fr); c.translate(W / 2, H * .45); c.rotate(ro * .7); c.scale(1.62 * k, 1.62 * k)
    t1, t2 = 9.45, 10.55; g_ = C.RadialGradient(0, 0, 60, 0, 0, 430); g_.add_color_stop_rgba(0, 1, .9, .6, .35); g_.add_color_stop_rgba(1, 1, .9, .6, 0); c.set_source(g_); c.paint()
    page(c, 'DEC', '31', 1, sub='SATURDAY')
    if t < t2 + .75:   # Friday: shakes, glows red, rips and flies at the lens
        s = 0 if t < t2 - .5 else cl((t - t2 + .5) / .5); x = cl((t - t2) / .62); e = x ** 1.7; c.save(); c.translate(5 * s * math.sin(t * 61) * (x == 0) + 300 * e, 4 * s * math.cos(t * 53) * (x == 0) - 60 * math.sin(x * math.pi) + 470 * e * e); page(c, 'DEC', '30', 1 + 1.9 * e, '#ff1a10' if s else RED, .06 * s * math.sin(t * 47) * (x == 0) + 1.5 * e, sub='FRIDAY', a=1 - cl((x - .75) * 4)); c.restore()
        if s and x < .4: c.save(); c.rotate(-.17); label(c, 'DELETED', 0, 40, 92, '#ff3b30', k=2.1 - 1.1 * out5(s), a=s * (1 - x * 2.5), glow='#ffffff'); c.restore()
    if t < t1 + .65:   # Thursday flips up and over
        x = cl((t - t1) / .55); e = io(x); c.save(); c.translate(0, -235); c.scale(1, max(.02, math.cos(e * 1.5))); c.translate(0, 235 - 160 * e); page(c, 'DEC', '29', 1 + .12 * e, a=1 - cl((x - .85) * 7), sub='THURSDAY'); c.restore()
    if t > t2: x = (t - t2) / .8; [(c.save(), c.translate(rx * 330 * out5(x) * 1.2, -230 + ry * 90 + 620 * x * x * abs(rx) + 80 * x), c.rotate(rx * 9 * x), c.rectangle(-9, -5, 18, 10), c.set_source_rgba(1, 1, 1, cl(1.4 - x)), c.fill(), c.restore()) for rx, ry in PAR]
    c.get_target().flush(); return fr
_q = random.Random(5); PAR = [(_q.uniform(-1, 1), _q.uniform(-1, 1)) for _ in range(46)]
KE = [(11.9, (-172.0, -14.1, 330, 46, 7)), (13.5, (-171.7, -13.85, 400, 34, -3)), (15.6, (-171.62, -13.9, 452, 27, -5))]
FW = [(12.35 + i * .27 + _q.uniform(-.05, .05), _q.uniform(-210, 230), _q.uniform(250, 560), _q.choice([GOLD, '#ff4f7b', '#7dffb0', '#8fd3ff', '#ffffff'])) for i in range(11)]
def E(t):
    GR.water.amt = .062 * 1.85
    def d(c, xy):
        days(c, xy, 1, t); c.rectangle(0, 0, CW, CH); c.set_source_rgba(.01, .01, .07, .42); c.fill(); isle(c, xy, 'WSM', GOLD, 1, .36); isle(c, xy, 'ASM', BLUE, 1, .5)
        fl = sum(max(0, 1 - (t - f0 - .28) / .5) for f0, *_ in FW if t > f0 + .28); p = xy([SAM])[0]; g = C.RadialGradient(p[0], p[1], 0, p[0], p[1], 620); g.add_color_stop_rgba(0, 1, .75, .35, min(.6, .4 * fl)); g.add_color_stop_rgba(1, 1, .75, .35, 0); c.set_source(g); c.paint()
    fr, cam, pi, ro = ground(t, KE, d); c = surf(fr); xs, ys, _ = GR.proj(cam, *SAM, pi, ro); xa, ya, _ = GR.proj(cam, *ASM_, pi, ro); c.set_operator(C.OPERATOR_ADD); c.set_line_cap(C.LINE_CAP_ROUND)
    for i, (f0, dx, hh, col) in enumerate(FW):
        q = t - f0
        if 0 < q < .28: u = q / .28; c.move_to(xs + dx * u, ys - hh * u); c.line_to(xs + dx * max(0, u - .2), ys - hh * max(0, u - .2)); c.set_line_width(5); c.set_source_rgba(1, .9, .7, .9); c.stroke()
        elif .28 <= q < 1.4:
            u = (q - .28) / 1.12; r = 270 * out5(u * .8); rn = random.Random(i)
            for j in range(34):
                an = j * 6.283 / 34 + rn.random() * .15; m = r * (.55 + .45 * (j % 2)) ; x, y = xs + dx + math.cos(an) * m, ys - hh + math.sin(an) * m + 95 * u * u; c.move_to(x, y); c.line_to(x - math.cos(an) * 44 * (1 - u), y - math.sin(an) * 44 * (1 - u)); c.set_line_width(11 * (1 - u) + 2); c.set_source_rgba(*rgb(col, (1 - u) ** 1.3)); c.stroke()
    c.set_operator(C.OPERATOR_OVER); label(c, 'HAPPY NEW YEAR!', max(300, xs - 40), ys + 190, 50, a=cl((t - 12.6) * 5), k=pop(t, 12.6), glow='#ff8a00')
    pin(c, xa, ya, pop(t, 13.5), t, 2, 'DEC', '31', BLUE, .34); s = max(0, 86400 - (t - 13.7) * 5200); label(c, '%02d:%02d:%02d' % (s // 3600 if s < 86400 else 24, s % 3600 // 60 if s < 86400 else 0, s % 60 if s < 86400 else 0), min(xa, W - 200), ya + 125, 60, '#ffd83d', a=cl((t - 13.7) * 5), k=pop(t, 13.7)); c.get_target().flush(); return fr
SC = [(0, A), (1.75, B), (5.45, Cc), (8.7, Dd), (11.95, E)]; END = 15.6
CUTS = [Cut(1.75, 'in', y=H * .47), Cut(5.45, 'out'), Cut(8.7, 'in', y=H * .5), Cut(11.95, 'out')]
CAP = [(.15, 1.7, 'Look at these two islands.'), (1.95, 3.45, "They're basically neighbors."), (3.6, 5.35, "But one is already in tomorrow."), (5.6, 7.4, 'Until 2011, they shared a day.'), (7.45, 8.6, 'Then Samoa jumped the line!'), (8.85, 10.35, 'So they went to bed on Thursday,'), (10.5, 11.85, 'and woke up on Saturday.'), (12.1, 13.5, 'Tonight, one island celebrates.'), (13.6, 15.6, 'The other waits a whole day.')]
KEYW = set('two tomorrow samoa jumped thursday saturday celebrates day neighbors friday whole'.split()) - {'two'}
def render(t, cap=True):
    fr = [f for a, f in SC if a <= t + 1e-6][-1](t)
    for k in CUTS: fr = k.apply(fr, t)
    if t > END - .22: fr = Cut(END, 'in', a=.22, x=W * .62, y=H * .52).apply(fr, t)
    fr = np.ascontiguousarray(fr); c = surf(fr)
    for a, b, s in CAP:
        if a <= t < b: caption(c, s, KEYW, y=H * .76, size=50); break
    c.get_target().flush(); return fr
if __name__ == '__main__':
    if sys.argv[1] == 'strip':
        n = int(sys.argv[3]); ts = list(map(float, sys.argv[4:])); cv2.imwrite(sys.argv[2], np.vstack([np.hstack([cv2.resize(render(x)[..., :3], (1980 // n, int(1980 / n * 16 / 9)), interpolation=cv2.INTER_AREA) for x in ts[i:i + n]]) for i in range(0, len(ts), n)]))
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE); f = int(round(a * 30))
        while f / 30 < b - 1e-6: p.stdin.write(render(f / 30).tobytes()); f += 1
        p.stdin.close(); sys.exit(p.wait())
