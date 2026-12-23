# 2D illustrated renderer for the ants reel (cairo). Same VO/captions as before.
import cairocffi as cairo, numpy as np, cv2, json, math, random, subprocess, sys
W, H = 1080, 1920; FPS = 30
D = json.load(open('/home/claude/ants/lines.json')); END = D['dur']; N = int(round(END * FPS)) + 1
def wt(sid, word, k=0):
    for L in D['lines']:
        if L['id'] == sid:
            h = [w for w in L['words'] if w['w'].lower().strip(".,?!'") == word.lower()]
            return h[k]['t0']
    raise KeyError(sid + word)
def lerp(a, b, x): return a + (b - a) * x
def cl(x): return max(0., min(1., x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def hx(h, a=1.):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
rnd = random.Random(7)

# ---------------- primitives
def ell(c, x, y, rx, ry, rot=0.):
    rx = max(rx, .01); ry = max(ry, .01)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
def rgrad(x, y, r, stops, fx=None, fy=None):
    g = cairo.RadialGradient(fx if fx is not None else x, fy if fy is not None else y, 0, x, y, r)
    for o, col in stops: g.add_color_stop_rgba(o, *col)
    return g
def lgrad(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgba(o, *col)
    return g
def glow(c, x, y, r, col, a=.5):
    c.set_source(rgrad(x, y, r, [(0, hx(col, a)), (1, hx(col, 0))])); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
def shadow(c, x, y, rx, ry, a=.35):
    rx = max(rx, .01); ry = max(ry, .01)
    c.save(); c.translate(x, y); c.scale(rx, ry); c.set_source(rgrad(0, 0, 1, [(0, (0, 0, 0, a)), (1, (0, 0, 0, 0))])); c.arc(0, 0, 1, 0, 6.3); c.fill(); c.restore()
def seg(c, pts, w, col):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgba(*col); c.set_line_width(w); c.stroke()

RUST = ['#f08a4b', '#c4461d', '#7a2410', '#3d1206']
def body_fill(c, cx_, cy_, r, pal=RUST, hl=(-.35, -.45)):
    return rgrad(cx_ + r * hl[0] * .3, cy_ + r * hl[1] * .3, r * 1.15,
                 [(0, hx(pal[0])), (.45, hx(pal[1])), (.85, hx(pal[2])), (1, hx(pal[3]))], cx_ + r * hl[0], cy_ + r * hl[1])

# ---------------- ant, side view (faces +x). length ~340 units at s=1. origin: ground under thorax
def ant_side(c, x, y, s=1., t=0., walk=0., face=1, gaster=1., gpal=None, xray=False, crop=0., head_dip=0., legs=True, alpha=1., drop=None):
    c.save(); c.translate(x, y); c.scale(s * face, s)
    LW = (0.75, 0.9, 1)
    def leg(i, near):
        hipx = [22, 2, -18][i]; hip = (hipx, -62)
        ph = t * walk * 9 + i * 2.1 + (0 if near else math.pi)
        sw = math.sin(ph) * 26 * (1 if walk else 0); lift = max(0, math.cos(ph)) * 14 * (1 if walk else 0)
        foot = ([95, 15, -95][i] + sw, -lift)
        knee = ((hip[0] + foot[0]) / 2 + [30, 10, -30][i], -118 + lift * .3)
        if xray:
            seg(c, [hip, knee, foot], 5, (0.75, 0.92, 1, .9 * alpha))
        else:
            col = hx('#5a1c0b' if near else '#3a1207', alpha)
            seg(c, [hip, knee], 13 if near else 11, col); seg(c, [knee, foot], 9 if near else 8, col)
            seg(c, [foot, (foot[0] + 14, foot[1])], 6, col)
    if legs and not xray:
        for i in range(3): leg(i, False)
    g = gaster
    # parts: gaster, petiole, thorax, head
    parts = [('g', -135, -80 - 8 * (g - 1), 78 * g, 58 * g, -.12), ('p', -55, -72, 15, 19, 0),
             ('t', 5, -88, 56, 30, -.15), ('h', 92, -112 + head_dip, 46, 40, .25)]
    if xray:
        c.set_line_width(5)
        for k, px, py, rx, ry, rot in parts:
            ell(c, px, py, rx, ry, rot); c.set_source_rgba(.55, .85, 1, .12 * alpha); c.fill_preserve()
            c.set_source_rgba(.5, .85, 1, .25 * alpha); c.set_line_width(14); c.stroke_preserve()
            c.set_source_rgba(.88, .97, 1, .95 * alpha); c.set_line_width(4.5); c.stroke()
        # gut line
        seg(c, [(118, -100 + head_dip), (60, -95), (5, -88), (-55, -72), (-100, -82)], 4, (.7, .9, 1, .8 * alpha))
        if crop > 0:
            cx_, cy_ = -112, -84 - 8 * (g - 1); r = 34 * (.4 + .6 * crop) * g
            glow(c, cx_, cy_, r * 2.2, '#ffcf3a', .45 * crop)
            c.set_source(rgrad(cx_ - r * .3, cy_ - r * .3, r * 1.1, [(0, hx('#fff3a0', alpha)), (.6, hx('#ffc21f', alpha)), (1, hx('#e08a00', alpha))]))
            ell(c, cx_, cy_, r * 1.25, r, 0); c.fill()
        for i in range(3): leg(i, True)
        ah = (120, -138 + head_dip)
        for sgn in (0, 1):
            seg(c, [ah, (150 + sgn * 8, -205), (205 + sgn * 6, -175 + math.sin(t * 3 + sgn) * 6)], 4, (.85, .96, 1, .9 * alpha))
        c.restore(); return
    # solid
    for k, px, py, rx, ry, rot in parts:
        pal = gpal if (k == 'g' and gpal) else RUST
        r = max(rx, ry)
        if k == 'g' and gpal:  # glowing honeypot gaster
            glow(c, px, py, r * 1.9, gpal[1], .55)
        c.set_source(body_fill(c, px, py, r, pal)); ell(c, px, py, rx, ry, rot); c.fill()
        if k == 'g':
            c.save(); ell(c, px, py, rx, ry, rot); c.clip()
            for j in range(3):  # segment bands
                bx = px + rx * (.55 - j * .42)
                c.set_source_rgba(*(hx('#5a1a08', .55) if not gpal else hx('#b8560a', .65)))
                c.set_line_width(6 if not gpal else 9 * g ** .3)
                c.move_to(bx, py - ry); c.curve_to(bx - 18 * g, py - ry * .3, bx - 18 * g, py + ry * .3, bx, py + ry); c.stroke()
            c.restore()
        if k == 't':
            c.set_source(body_fill(c, 45, -100, 30)); ell(c, 42, -100, 30, 24, -.3); c.fill()
        # rim highlight
        c.set_source_rgba(1, .85, .7, .35); c.set_line_width(3); c.save(); c.translate(px, py); c.rotate(rot); c.scale(rx, ry)
        c.arc(0, 0, .86, math.pi * 1.1, math.pi * 1.55); c.restore(); c.stroke()
    # head details
    hxp, hyp = 92, -112 + head_dip
    c.set_source_rgba(.04, .02, .02, 1); ell(c, hxp + 14, hyp - 8, 13, 12); c.fill()
    c.set_source_rgba(1, 1, 1, .9); ell(c, hxp + 10, hyp - 13, 4, 4); c.fill()
    c.set_source(lgrad(hxp + 30, hyp + 10, hxp + 70, hyp + 30, [(0, hx('#6a200c')), (1, hx('#2a0a04'))]))
    c.move_to(hxp + 32, hyp + 14); c.curve_to(hxp + 60, hyp + 12, hxp + 76, hyp + 26, hxp + 70, hyp + 40)
    c.curve_to(hxp + 60, hyp + 30, hxp + 48, hyp + 28, hxp + 30, hyp + 28); c.close_path(); c.fill()
    for sgn in (0, 1):
        sw = math.sin(t * 2.6 + sgn * 1.7) * 7
        col = hx('#4a1608' if sgn else '#2e0c04')
        seg(c, [(hxp + 26, hyp - 30), (hxp + 46 + sgn * 6, hyp - 92), (hxp + 108 + sgn * 6, hyp - 64 + sw)], 7, col)
        seg(c, [(hxp + 108 + sgn * 6, hyp - 64 + sw), (hxp + 116 + sgn * 6, hyp - 60 + sw)], 9, col)
    if legs:
        for i in range(3): leg(i, True)
    if drop is not None:
        dx, dy, dr = drop; glow(c, dx, dy, dr * 2.5, '#ffc21f', .5)
        c.set_source(rgrad(dx - dr * .3, dy - dr * .3, dr, [(0, hx('#fff1a0')), (1, hx('#f0a000'))])); c.arc(dx, dy, dr, 0, 6.3); c.fill()
    c.restore()

def ant_front(c, x, y, s=1., t=0.):
    c.save(); c.translate(x, y); c.scale(s, s)
    for sx in (-1, 1):  # legs
        for i, (hx_, kx, fx) in enumerate(((60, 230, 250), (50, 250, 300), (40, 190, 210))):
            col = hx('#3a1207' if i != 1 else '#4a1608')
            seg(c, [(sx * hx_, 120), (sx * kx, 40 + i * 30), (sx * fx, 330)], 16, col)
    c.set_source(body_fill(c, 0, 150, 120)); ell(c, 0, 150, 110, 95); c.fill()
    # head
    c.set_source(body_fill(c, 0, -60, 190, hl=(-.3, -.6))); ell(c, 0, -60, 175, 160); c.fill()
    c.set_source_rgba(.3, .08, .02, .5); c.set_line_width(5)
    c.move_to(0, -215); c.curve_to(-10, -120, -10, -40, 0, 40); c.stroke()
    for sx in (-1, 1):
        c.move_to(sx * 40, -200); c.curve_to(sx * 70, -120, sx * 90, -60, sx * 80, 20); c.stroke()
    for sx in (-1, 1):
        c.set_source_rgba(.03, .02, .02, 1); ell(c, sx * 150, -70, 40, 50); c.fill()
        c.set_source_rgba(1, 1, 1, .85); ell(c, sx * 150 - 12, -90, 11, 14); c.fill()
        sw = math.sin(t * 2.4 + sx) * 10
        seg(c, [(sx * 60, -200), (sx * 120, -420), (sx * 175 + sw, -470)], 16, hx('#4a1608'))
        seg(c, [(sx * 175 + sw, -470), (sx * 185 + sw, -500)], 20, hx('#3a1006'))
        # mandibles
        c.set_source(lgrad(0, 60, 0, 160, [(0, hx('#5a1a08')), (1, hx('#220804'))]))
        c.move_to(sx * 25, 70); c.curve_to(sx * 110, 80, sx * 120, 130, sx * 60, 170); c.curve_to(sx * 70, 130, sx * 50, 110, sx * 10, 110)
        c.close_path(); c.fill()
    c.set_source_rgba(1, .85, .7, .3); c.set_line_width(5); ell(c, -40, -150, 90, 50, -.4); c.stroke()
    c.restore()

def sugar_cube(c, x, y, s=1., sparkle=0., melt=0.):
    a = 60 * s * (1 - .55 * melt)
    c.save(); c.translate(x, y)
    shadow(c, 0, 0, a * 1.4, a * .3)
    top = [(-a, -a * 1.5), (0, -a * 1.9), (a, -a * 1.5), (0, -a * 1.1)]
    left = [(-a, -a * 1.5), (0, -a * 1.1), (0, 0), (-a, -a * .4)]
    right = [(0, -a * 1.1), (a, -a * 1.5), (a, -a * .4), (0, 0)]
    for poly, col in ((left, (.86, .9, .96, .95)), (right, (.74, .8, .88, .95)), (top, (.98, .99, 1, .97))):
        c.move_to(*poly[0]); [c.line_to(*p) for p in poly[1:]]; c.close_path(); c.set_source_rgba(*col); c.fill_preserve()
        c.set_source_rgba(1, 1, 1, .9); c.set_line_width(2.5); c.stroke()
    if sparkle > 0:
        sx_, sy_ = -a * .4, -a * 1.7; r = 55 * sparkle
        glow(c, sx_, sy_, r * 1.4, '#ffffff', .7)
        c.set_source_rgba(1, 1, 1, sparkle)
        for ang in (0, math.pi / 2):
            c.save(); c.translate(sx_, sy_); c.rotate(ang); c.move_to(-r, 0); c.curve_to(-6, -6, -6, -6, 0, -r); c.curve_to(6, -6, 6, -6, r, 0)
            c.curve_to(6, 6, 6, 6, 0, r); c.curve_to(-6, 6, -6, 6, -r, 0); c.fill(); c.restore()
    c.restore()

def syrup(c, x, y, r, a=1.):
    if r <= 1: return
    c.set_source(rgrad(x - r * .3, y - r * .1, r, [(0, hx('#ffe9a0', a)), (.5, hx('#f2b42a', a)), (1, hx('#c47a06', a))]))
    ell(c, x, y, r, r * .28); c.fill()
    c.set_source_rgba(1, 1, 1, .6 * a); ell(c, x - r * .35, y - r * .08, r * .25, r * .05); c.fill()

def larva(c, x, y, s=1., wig=0.):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(math.sin(wig) * .06)
    shadow(c, 0, 8, 80, 14, .4)
    for k in range(7):
        ang = math.pi * (-.1 + k * .2); r = 44 - k * 3.5
        px, py = math.cos(ang) * 70, -45 - math.sin(ang) * 22
        c.set_source(rgrad(px - 10, py - 12, r * 1.2, [(0, hx('#ffffff')), (.6, hx('#f2ead6')), (1, hx('#c9bb98'))])); c.arc(px, py, r, 0, 6.3); c.fill()
    c.restore()

def grape(c, x, y, r):
    if r < 1: return
    glow(c, x, y, r * 1.5, '#a050c0', .3)
    c.set_source(rgrad(x - r * .35, y - r * .4, r * 1.1, [(0, hx('#d9a2ef')), (.35, hx('#7d3a9c')), (1, hx('#2e0f40'))], )); c.arc(x, y, r, 0, 6.3); c.fill()
    c.set_source_rgba(1, 1, 1, .45); ell(c, x - r * .38, y - r * .45, r * .22, r * .12, -.6); c.fill()
    seg(c, [(x, y - r), (x + 10, y - r - 40)], 10, hx('#5a7a2a'))

def meat(c, x, y, s=1.):
    if s < .01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source(rgrad(-10, -30, 70, [(0, hx('#f7a35c')), (.6, hx('#b5521c')), (1, hx('#5a2208'))]))
    c.move_to(-60, 0); c.curve_to(-70, -50, -20, -70, 30, -55); c.curve_to(70, -45, 70, -5, 40, 0); c.close_path(); c.fill()
    seg(c, [(30, -40), (90, -90), (120, -60)], 10, hx('#6a2a0c'))  # bug leg sticking out
    c.restore()

# ---------------- backgrounds (big images, world coords)
def surf(w, h): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
def to_np(s): s.flush(); return np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_width(), 4).copy()
def bokeh_layer(c, w, h, top, cols, n, seed=1):
    r = random.Random(seed)
    for i in range(n):
        x, y, rr = r.uniform(0, w), r.uniform(0, top), r.uniform(40, 150); col = cols[i % len(cols)]
        c.set_source(rgrad(x, y, rr, [(0, hx(col, .35)), (.8, hx(col, .25)), (1, hx(col, 0))])); c.arc(x, y, rr, 0, 6.3); c.fill()
def soil_speckle(c, x0, y0, w, h, n, seed=2, cols=('#a07850', '#5a3a20', '#c8a070', '#3a2412')):
    r = random.Random(seed)
    for i in range(n):
        c.set_source_rgba(*hx(cols[i % len(cols)], r.uniform(.3, .8))); c.arc(r.uniform(x0, x0 + w), r.uniform(y0, y0 + h), r.uniform(1.5, 4.5), 0, 6.3); c.fill()
def twigs(c, x0, y0, w, h, n, seed=3):
    r = random.Random(seed)
    for i in range(n):
        x, y = r.uniform(x0, x0 + w), r.uniform(y0, y0 + h); L = r.uniform(60, 260); a = r.uniform(-.25, .25)
        seg(c, [(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], r.uniform(2, 5), hx(r.choice(['#c99a5a', '#8a6236', '#e0b878']), r.uniform(.4, .8)))

BGS = {}
def build_surface():
    w, h = 3000, 3400; s, c = surf(w, h); GY = 2050
    c.set_source(lgrad(0, 0, 0, GY, [(0, hx('#2c3a1c')), (.6, hx('#5a6a30')), (1, hx('#8a7a48'))])); c.paint()
    bokeh_layer(c, w, h, GY, ['#c8d870', '#f0e0a0', '#90b050', '#ffe9b0'], 70)
    c.set_source(lgrad(0, GY - 40, 0, h, [(0, hx('#7a5a36')), (.2, hx('#5e4228')), (1, hx('#2e1e10'))])); c.rectangle(0, GY - 40, w, h); c.fill()
    soil_speckle(c, 0, GY - 40, w, h - GY, 9000); twigs(c, 0, GY + 20, w, h - GY, 220)
    arr = to_np(s); top = arr[:GY - 60].copy(); arr[:GY - 60] = cv2.GaussianBlur(top, (0, 0), 6)
    return arr, GY
def build_blueprint():
    w, h = 3000, 3400; s, c = surf(w, h)
    c.set_source(rgrad(w / 2, h * .45, w * .75, [(0, hx('#0f3d78')), (1, hx('#04142e'))])); c.paint()
    c.set_line_width(1.5)
    for x in range(0, w, 60): c.move_to(x, 0); c.line_to(x, h)
    for y in range(0, h, 60): c.move_to(0, y); c.line_to(w, y)
    c.set_source_rgba(.5, .75, 1, .12); c.stroke()
    return to_np(s), 0
def build_under():
    w, h = 4200, 4200; s, c = surf(w, h)
    c.set_source(lgrad(0, 0, 0, h, [(0, hx('#4a3020')), (1, hx('#22140a'))])); c.paint()
    soil_speckle(c, 0, 0, w, h, 16000, seed=5)
    r = random.Random(9)
    for i in range(140):
        x, y, rr = r.uniform(0, w), r.uniform(0, h), r.uniform(8, 26)
        c.set_source(rgrad(x - rr * .3, y - rr * .3, rr, [(0, hx('#c8b8a0', .9)), (1, hx('#6a5a48', .9))])); ell(c, x, y, rr, rr * .7, r.uniform(0, 3)); c.fill()
    for i in range(40):  # roots
        x = r.uniform(0, w); seg(c, [(x, 0), (x + r.uniform(-60, 60), r.uniform(150, 600)), (x + r.uniform(-120, 120), r.uniform(600, 900))], r.uniform(2, 5), hx('#d8c0a0', .35))
    # tunnel band (y 1500..1800) + chambers
    def chamber(cx_, cy_, rx, ry):
        c.save(); c.translate(cx_, cy_); c.scale(rx, ry)
        c.set_source(rgrad(0, 0, 1, [(0, hx('#c8935a')), (.7, hx('#8a5a32')), (1, hx('#3a2412'))])); c.arc(0, 0, 1, 0, 6.3); c.fill(); c.restore()
    c.set_source(lgrad(0, 1490, 0, 1810, [(0, hx('#3a2412')), (.18, hx('#8a5a32')), (.55, hx('#c8935a')), (.85, hx('#8a5a32')), (1, hx('#3a2412'))]))
    c.move_to(0, 1500)
    for x in range(0, w + 60, 60): c.line_to(x, 1500 + 14 * math.sin(x * .004))
    for x in range(w, -60, -60): c.line_to(x, 1800 + 12 * math.sin(x * .005 + 1))
    c.close_path(); c.fill()
    chamber(3350, 2700, 650, 300)   # brood chamber
    soil_speckle(c, 0, 1500, w, 330, 2500, seed=6, cols=('#e0b880', '#9a6a40'))
    return to_np(s), 0
def build_honey():
    w, h = 3400, 3400; s, c = surf(w, h)
    c.set_source(lgrad(0, 0, 0, h, [(0, hx('#3a2414')), (1, hx('#1a0f08'))])); c.paint()
    soil_speckle(c, 0, 0, w, h, 12000, seed=8)
    c.save(); c.translate(w / 2, 2000); c.scale(1550, 900)
    c.set_source(rgrad(0, -.2, 1, [(0, hx('#b07040')), (.6, hx('#6a4022')), (1, hx('#2a180c'))])); c.arc(0, 0, 1, 0, 6.3); c.fill(); c.restore()
    soil_speckle(c, 200, 1200, 3000, 1600, 5000, seed=9, cols=('#e0a870', '#7a4a28'))
    for i in range(60): seg(c, [(rnd.uniform(300, 3100), 1150), (rnd.uniform(300, 3100), rnd.uniform(1150, 1500))], 3, hx('#d8b088', .25))
    return to_np(s), 0
def build_lab():
    w, h = 3000, 3400; s, c = surf(w, h)
    c.set_source(rgrad(w / 2, h / 2, w * .8, [(0, hx('#eef2f6')), (1, hx('#c9d2dc'))])); c.paint()
    c.set_line_width(2)
    for x in range(0, w, 70): c.move_to(x, 0); c.line_to(x, h)
    for y in range(0, h, 70): c.move_to(0, y); c.line_to(w, y)
    c.set_source_rgba(.4, .5, .65, .15); c.stroke()
    return to_np(s), 0
def build_dry():
    w, h = 3000, 3400; s, c = surf(w, h); GY = 2050
    c.set_source(lgrad(0, 0, 0, GY, [(0, hx('#f6c46a')), (1, hx('#fbe8b8'))])); c.paint()
    glow(c, 2100, 900, 700, '#fff6d0', .9); c.set_source_rgba(1, .98, .85, 1); c.arc(2100, 900, 150, 0, 6.3); c.fill()
    c.set_source(lgrad(0, GY, 0, h, [(0, hx('#d8a868')), (1, hx('#8a6034'))])); c.rectangle(0, GY, w, h); c.fill()
    r = random.Random(4)
    for i in range(160):
        x, y = r.uniform(0, w), r.uniform(GY + 20, h); pts = [(x, y)]
        for k in range(4): x += r.uniform(-90, 90); y += r.uniform(-20, 40); pts.append((x, y))
        seg(c, pts, r.uniform(2, 4), hx('#6a4420', .6))
    soil_speckle(c, 0, GY, w, h - GY, 4000, seed=11, cols=('#f0d0a0', '#9a7040'))
    return to_np(s), GY

# ---------------- camera
def cam_matrix(cx_, cy_, z): return np.float32([[z, 0, W / 2 - cx_ * z], [0, z, H / 2 - cy_ * z]])
def bg_frame(name, cam):
    arr = BGS[name][0]; M = cam_matrix(*cam)
    return cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

# ---------------- scenes: each returns (bgname, cam, draw(c,lt,t))
SH = []
def shot(t0, bg, cam0, cam1, draw):
    SH.append((t0, bg, cam0, cam1, draw))
T = lambda s, w, k=0: wt(s, w, k)

GY = 2050  # surface ground line in surface/dry worlds
MOUND = (1500, GY + 60)
def draw_mound(c, pile=0., grains=None):
    mx, my = MOUND
    c.set_source(lgrad(mx, my - 420, mx, my + 40, [(0, hx('#b08458')), (1, hx('#5a3a20'))]))
    c.move_to(mx - 760, my + 40); c.curve_to(mx - 450, my - 420, mx + 450, my - 420, mx + 760, my + 40); c.close_path(); c.fill()
    r = random.Random(12)
    for i in range(500):
        u = r.uniform(-1, 1); yy = my + 30 - (1 - u * u) * 300 * r.uniform(0, 1)
        c.set_source_rgba(*hx(r.choice(['#d8b080', '#6a4426', '#3a2412']), .7)); c.arc(mx + u * 700, yy, r.uniform(2, 6), 0, 6.3); c.fill()
    c.set_source_rgba(.08, .04, .02, 1); ell(c, mx, my - 300, 60, 22); c.fill()
    if pile > 0:
        pw = 520 * pile; ph = 300 * pile
        c.set_source(lgrad(mx - pw, my - 300 - ph, mx + pw, my - 250, [(0, hx('#ffffff')), (.6, hx('#e6edf5')), (1, hx('#b8c6d6'))]))
        c.move_to(mx - pw, my - 230); c.curve_to(mx - pw * .5, my - 300 - ph * 1.1, mx + pw * .5, my - 300 - ph * 1.1, mx + pw, my - 230)
        c.curve_to(mx + pw * .3, my - 190, mx - pw * .3, my - 190, mx - pw, my - 230); c.fill()
        r2 = random.Random(3)
        for i in range(int(160 * pile)):
            u = r2.uniform(-1, 1); yy = my - 230 - (1 - u * u) * ph * r2.uniform(0, 1.05)
            c.set_source_rgba(1, 1, 1, .9); c.rectangle(mx + u * pw * .95, yy, 7, 7); c.fill()
    if grains:
        for gx, gy, a in grains:
            c.set_source_rgba(1, 1, 1, a); c.save(); c.translate(gx, gy); c.rotate(gx * .1); c.rectangle(-6, -6, 12, 12); c.fill(); c.restore()

def bag(c, x, y, ang):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.set_source(lgrad(-150, 0, 150, 0, [(0, hx('#e8e2d0')), (.5, hx('#fbf8ee')), (1, hx('#cfc6ae'))]))
    c.move_to(-150, -230); c.line_to(150, -230); c.line_to(170, 230); c.line_to(-170, 230); c.close_path(); c.fill()
    c.set_source_rgba(*hx('#2f6fd0')); c.rectangle(-110, -40, 220, 120); c.fill()
    c.set_source_rgba(1, 1, 1, 1); c.select_font_face('DejaVu Sans', 0, 1); c.set_font_size(60); c.move_to(-95, 40); c.show_text('SUGAR')
    c.restore()

t_dump = T('s1', 'dump')
def grains_at(t):
    out = []
    r = random.Random(1)
    for i in range(140):
        t0 = t_dump + .5 + i * .012; L = t - t0
        if 0 <= L < .7:
            x = 1580 + r.uniform(-40, 40) + L * r.uniform(-200, 200); y = GY - 620 + L * L * 1600
            out.append((x, min(y, GY - 280), 1 - L / .7 * .3))
        else: r.uniform(0, 1); r.uniform(0, 1)
    return out
def pile_at(t): return eo((t - t_dump - .7) / 2.0)

# --- hook (front ant + cube)
def d_hook(c, lt, t):
    shadow(c, 1500, GY + 260, 330, 45, .45)
    ant_front(c, 1500, GY - 70, 1.0, t)
    sugar_cube(c, 1500, GY + 300, 1.7, sparkle=ease((t - T('s0', 'one')) / .3) * (1 if t < 3 else 0) + (ease((t - T('s19', 'drink')) / .3) if t > 58 else 0))
def d_hook_end(c, lt, t):
    draw_mound(c, 1.0); d_hook(c, lt, t)
shot(0, 'surface', (1500, GY - 120, 1.0), (1500, GY - 40, 1.12), lambda c, lt, t: (d_hook(c, lt, t)))
# --- bag dump
def d_dump(c, lt, t):
    draw_mound(c, pile_at(t), grains_at(t))
    ang = lerp(0, -2.2, ease((t - t_dump + .2) / .7)); bx = lerp(1900, 1700, ease((t - t_dump + .2) / .7)); by = lerp(GY - 1100, GY - 820, ease((t - t_dump + .2) / .7))
    bag(c, bx, by, ang)
    for i in range(6):
        ax = 500 + i * 380; ant_side(c, ax + lt * 60 * (1 if i % 2 else -1), GY + 160 + (i % 3) * 30, .35, t, walk=1, face=1 if i % 2 else -1)
shot(T('s1', 'dump') - .15, 'surface', (1500, GY - 520, .62), (1500, GY - 480, .7), d_dump)
# --- crystal + ant (not swallowed)
def d_cry(c, lt, t):
    draw_mound(c, 1.0)
    sugar_cube(c, 1250, GY + 290, .9, sparkle=ease((t - T('s1', 'crystal')) / .3) * .8)
    ant_side(c, 860, GY + 300, .9, t, walk=0, face=1, head_dip=10 * math.sin(t * 5))
shot(T('s1', 'not'), 'surface', (1050, GY + 170, 1.5), (1070, GY + 180, 1.65), d_cry)
# --- xray ant
XA = (1500, 1950)
def d_x(c, lt, t, crop=0.):
    shadow(c, XA[0] - 20, XA[1] + 10, 330, 30, .3)
    # liquid drops entering mouth during s2 'drink'
    ant_side(c, XA[0], XA[1], 1.9, t, xray=True, crop=crop)
def crop_at(t):
    v = ease((t - T('s6', 'second')) / .6)
    if T('s7', 'shared') < t < T('s7', 'shared') + .6: v *= 1 + .2 * math.sin((t - T('s7', 'shared')) / .6 * math.pi)
    return v
def d_x1(c, lt, t):
    d_x(c, lt, t, crop_at(t))
    td = T('s2', 'drink')
    for i in range(5):
        L = t - td - i * .2
        if 0 <= L < .9:
            x = lerp(XA[0] + 420, XA[0] + 230, L / .9) * 1; y = XA[1] - 190 * 1.0 + 0
            mx = XA[0] + 1.9 * 125; my = XA[1] - 1.9 * 100
            px = lerp(mx + 160, mx, L / .9); c.set_source_rgba(1, .8, .2, 1); c.arc(px, my, 12, 0, 6.3); c.fill()
shot(T('s2', 'because'), 'blueprint', (1460, 1820, 1.0), (1480, 1810, 1.1), d_x1)
def d_filter(c, lt, t):
    d_x(c, lt, t)
    mx, my = XA[0] + 1.9 * 128, XA[1] - 1.9 * 98
    a = ease((t - T('s3', 'filter')) / .3)
    if a > 0:
        glow(c, mx, my, 70, '#9fe8ff', .5 * a)
        c.save(); c.translate(mx, my); c.set_source_rgba(1, 1, 1, a); c.set_line_width(3)
        ell(c, 0, 0, 22, 40); c.stroke()
        for k in range(-3, 4): c.move_to(-20, k * 10); c.line_to(20, k * 10)
        for k in range(-2, 3): c.move_to(k * 8, -38); c.line_to(k * 8, 38)
        c.stroke(); c.restore()
    tc = T('s3', 'catches'); L = t - tc + .6
    if L < 0: bx, by = mx + 260, my
    elif L < .6: bx, by = lerp(mx + 260, mx + 30, L / .6), my
    else: q = (L - .6); bx, by = mx + 30 + q * 380, my - 260 * q + 500 * q * q
    sugar_cube(c, bx, by + 30, .45)
shot(T('s3', 'a'), 'blueprint', (XA[0] + 230, XA[1] - 190, 1.6), (XA[0] + 240, XA[1] - 190, 1.8), d_filter)
# --- licking
def d_lick(c, lt, t):
    tw = T('s4', 'wet'); m = ease((t - tw + .2) / 1.6)
    syrup(c, 1630, GY + 305, 160 * m)
    sugar_cube(c, 1700, GY + 300, 1.0, melt=m)
    ant_side(c, 1300, GY + 300, 1.15, t, face=1, head_dip=14 + 14 * math.sin(t * 9) * (1 if t > tw - .3 else 0))
shot(T('s4', 'so'), 'surface', (1500, GY + 170, 1.4), (1530, GY + 180, 1.55), d_lick)
shot(T('s5', 'then'), 'blueprint', (1480, 1800, .95), (1470, 1800, 1.05), lambda c, lt, t: d_x(c, lt, t, crop_at(t)))
shot(T('s6', 'that'), 'blueprint', (XA[0] - 200, XA[1] - 160, 1.15), (XA[0] - 220, XA[1] - 160, 1.3), lambda c, lt, t: d_x(c, lt, t, crop_at(t)))
shot(T('s7', 'it\'s'), 'blueprint', (XA[0] - 215, XA[1] - 160, 1.55), (XA[0] - 215, XA[1] - 160, 1.7), lambda c, lt, t: d_x(c, lt, t, crop_at(t)))
# --- tunnel: home + passing
TY = 1650 + 140
def d_tunnel(c, lt, t):
    tb = T('s8', 'back'); ex = lerp(900, 1500, ease((t - tb + .2) / 1.0))
    ts = T('s8', 'spits')
    sisters = [1830, 2230, 2630, 3030, 3430]
    for i, sx in enumerate(sisters): ant_side(c, sx, TY, .9, t, face=-1 if i % 2 == 0 else 1, gpal=None)
    ant_side(c, ex, TY, .9, t, walk=1 if t < tb + .8 else 0, face=1)
    # drop passes along
    seq = [ex + 190] + [s + (-170 if i % 2 == 0 else 170) for i, s in enumerate(sisters)]
    for i in range(len(seq) - 1):
        L = (t - ts - i * .5) / .45
        if 0 <= L < 1:
            x = lerp(seq[i], seq[i + 1] if i == 0 else sisters[i] + 170 * (1 if i % 2 == 0 else -1) * -1, L)
            x = lerp(seq[i], seq[i] + 140, L)
            glow(c, x, TY - 100, 45, '#ffc21f', .7); c.set_source_rgba(1, .85, .3, 1); c.arc(x, TY - 100, 14, 0, 6.3); c.fill()
    for i, sx in enumerate(sisters):  # glowing bellies after receiving
        if t > ts + i * .5 + .45:
            glow(c, sx + (135 if i % 2 == 0 else -135) * .9, TY - 75, 90, '#ffb020', .35)
shot(T('s8', 'back'), 'under', (1350, TY - 90, 1.6), (1650, TY - 90, 1.7), d_tunnel)
shot(T('s8', 'pass') - .3, 'under', (2000, TY - 90, 1.3), (3000, TY - 90, 1.3), d_tunnel)
def d_fuel(c, lt, t):
    ant_side(c, 1300 + lt * 700, TY, 1.0, t, walk=2.2, face=1)
    for k in range(5): seg(c, [(1300 + lt * 700 - 300 - k * 40, TY - 60 - k * 25), (1300 + lt * 700 - 520 - k * 40, TY - 60 - k * 25)], 6, (1, .85, .5, .5))
    glow(c, 1300 + lt * 700 - 120, TY - 80, 120, '#ffc21f', .45)
shot(T('s9', 'and'), 'under', (1550, TY - 90, 1.5), (1950, TY - 90, 1.55), d_fuel)
# --- lab
DISH = [(1150, 1750, True), (1850, 1750, False)]
lab_ants = []
r = random.Random(21)
for di in range(2):
    for k in range(9): lab_ants.append((di, r.uniform(80, 250), r.uniform(0, 6.28), r.choice((1, -1)) * r.uniform(1.6, 2.4)))
def ant_top(c, x, y, ang, s, t, sp):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    for k in (-1, 0, 1):
        for sgn in (-1, 1):
            w = math.sin(t * 14 * sp + k) * 6
            seg(c, [(k * 10, 0), (k * 14 + w, sgn * 22)], 3, hx('#3a1207'))
    for px, r_ in ((-20, 10), (-2, 7), (14, 8)):
        c.set_source(rgrad(px - 2, -3, r_, [(0, hx('#e07040')), (1, hx('#5a1a08'))])); c.arc(px, 0, r_, 0, 6.3); c.fill()
    c.restore()
def d_lab(c, lt, t):
    tl = T('s10', 'lazier')
    for cx_, cy_, slow in DISH:
        shadow(c, cx_ + 20, cy_ + 30, 330, 330, .25)
        c.set_source(rgrad(cx_ - 80, cy_ - 80, 330, [(0, hx('#f8f4ea')), (.85, hx('#e8e0cc')), (1, hx('#b8c4cc'))])); c.arc(cx_, cy_, 300, 0, 6.3); c.fill()
        c.set_line_width(16); c.set_source_rgba(.85, .92, .98, .9); c.arc(cx_, cy_, 300, 0, 6.3); c.stroke()
        c.set_line_width(4); c.set_source_rgba(1, 1, 1, .9); c.arc(cx_, cy_, 288, 3.6, 4.6); c.stroke()
        if not slow:
            for k in range(4): syrup(c, cx_ + [-60, 80, 20, -110][k], cy_ + [-40, 30, 110, 90][k], 34)
    for di, rr, a0, sp in lab_ants:
        cx_, cy_, slow = DISH[di]
        if slow and t > tl: ang = a0 + sp * (tl - 0) + sp * .15 * (t - tl); spd = .15
        else: ang = a0 + sp * t; spd = 1
        x, y = cx_ + math.cos(ang) * rr, cy_ + math.sin(ang) * rr
        ant_top(c, x, y, ang + (math.pi / 2 if sp > 0 else -math.pi / 2), 1.1, t, spd)
shot(T('s10', 'in'), 'lab', (1500, 1700, .95), (1500, 1720, 1.0), d_lab)
# --- the catch (dark tunnel)
shot(T('s11', 'but'), 'under', (2400, TY - 90, 1.15), (2450, TY - 90, 1.2), lambda c, lt, t: [ant_side(c, 1900 + i * 420, TY, .9, t, face=1 if i % 2 else -1) for i in range(4)])
# --- brood
BX, BY = 3350, 2700 + 160
def d_brood(c, lt, t, chunk=None, digest=0.):
    for i, (dx, s) in enumerate(((-380, .9), (-120, 1.0), (150, .95), (400, .85))): larva(c, BX + dx, BY, s, t * 3 + i)
def d_b1(c, lt, t):
    d_brood(c, lt, t)
    ts = T('s12', 'sugar'); L = ease((t - ts) / .5)
    dx, dy = BX - 120, lerp(BY - 500, BY - 230, L)
    glow(c, dx, dy, 60, '#ffc21f', .6); c.set_source_rgba(1, .8, .2, 1); c.arc(dx, dy, 24, 0, 6.3); c.fill()
shot(T('s12', 'sugar'), 'under', (BX, BY - 150, 1.05), (BX, BY - 150, 1.15), d_b1)
def d_b2(c, lt, t):
    d_brood(c, lt, t); meat(c, BX - 120, BY - 260, 1.2 * ease((t - T('s13', 'protein')) / .3))
shot(T('s13', 'the'), 'under', (BX, BY - 150, 1.15), (BX, BY - 150, 1.25), d_b2)
def d_drag(c, lt, t):
    d_brood(c, lt, t)
    td = T('s14', 'drag'); x = lerp(2300, BX - 640, ease((t - td + .4) / 2.0))
    ant_side(c, x, BY, 1.0, t, walk=1 if t < td + 1.6 else 0, face=1)
    meat(c, x + 230, BY - 30, 1.1)
shot(T('s14', 'so'), 'under', (2700, BY - 130, 1.2), (3050, BY - 130, 1.25), d_drag)
def d_dig(c, lt, t):
    d_brood(c, lt, t)
    tg = T('s14', 'digest'); m = 1 - .6 * ease((t - tg) / 1.2)
    ant_side(c, BX - 640, BY, 1.0, t, face=1)
    meat(c, BX - 410, BY - 30, 1.1 * m)
    L = ease((t - tg - .5) / .8)
    if L > 0:
        x, y = lerp(BX - 380, BX - 520, L), lerp(BY - 120, BY - 160, L)
        glow(c, x, y, 50, '#ffc21f', .6); c.set_source_rgba(1, .85, .3, 1); c.arc(x, y, 16, 0, 6.3); c.fill()
shot(T('s14', 'digest') - .5, 'under', (BX - 420, BY - 140, 1.4), (BX - 420, BY - 140, 1.55), d_dig)
# --- honeypot chamber
CEIL = 1130
REP = [(700, 1.4), (1000, 1.7), (1300, 1.5), (1700, 1.0), (2050, 1.8), (2350, 1.5), (2650, 1.7)]
HERO = 1700
def hero_g(t):
    g = 1 + 1.0 * ease((t - T('s16', 'pump')) / (T('s16', 'grape') - T('s16', 'pump')))
    td = T('s17', 'drinks'); g -= .25 * ease((t - td) / 1.2)
    return g
def replete(c, x, g, t):
    c.save(); c.translate(x, CEIL + 10); c.rotate(math.pi / 2 + .05 * math.sin(t + x));
    ant_side(c, 140, 0, .8, t, gaster=g, gpal=['#fff2a0', '#ffb020', '#d06a00', '#7a3200'], face=-1, legs=True)
    c.restore()
def d_honey(c, lt, t, feed=False, grape_on=False, drink=False):
    for x, g in REP: replete(c, x, hero_g(t) if x == HERO else g, t)
    if feed or drink:
        c.save(); c.translate(HERO + 330, CEIL + 8); c.scale(1, -1)
        ant_side(c, 0, 0, .8, t, face=-1, head_dip=10 * math.sin(t * 8) if drink else 0, drop=(118, -60, 14) if feed and int(t * 2) % 2 == 0 else None)
        c.restore()
    if grape_on:
        a = ease((t - T('s16', 'grape')) / .3); grape(c, HERO + 420, CEIL + 420, 120 * a)
        if a > .5:
            c.set_source_rgba(1, 1, 1, a); c.rectangle(HERO + 235, CEIL + 395, 50, 12); c.fill(); c.rectangle(HERO + 235, CEIL + 425, 50, 12); c.fill()
shot(T('s15', 'and'), 'honey', (1700, 1700, .62), (1700, 1680, .68), lambda c, lt, t: d_honey(c, lt, t))
shot(T('s16', 'they'), 'honey', (HERO + 150, CEIL + 420, 1.2), (HERO + 180, CEIL + 420, 1.3), lambda c, lt, t: d_honey(c, lt, t, feed=True, grape_on=True))
shot(T('s17', 'these'), 'honey', (1100, 1650, .85), (2300, 1650, .85), lambda c, lt, t: d_honey(c, lt, t))
def d_dry(c, lt, t):
    for k in range(4): seg(c, [(900 + k * 400, GY + 20), (900 + k * 400 + 20, GY - 140), (900 + k * 400 + 70, GY - 170)], 7, hx('#8a6a3a'))
    ant_side(c, 1300 + lt * 120, GY + 300, 1.0, t, walk=.4, face=1)
shot(T('s17', 'when'), 'dry', (1450, GY + 120, 1.3), (1480, GY + 130, 1.4), d_dry)
shot(T('s17', 'colony') - .25, 'honey', (HERO + 150, CEIL + 470, 1.25), (HERO + 150, CEIL + 470, 1.35), lambda c, lt, t: d_honey(c, lt, t, drink=True))
shot(T('s18', 'so'), 'surface', (1500, GY - 420, .7), (1500, GY - 400, .78), lambda c, lt, t: draw_mound(c, 1.0))
shot(T('s19', 'to'), 'surface', (1500, GY - 120, 1.0), (1500, GY - 60, 1.1), d_hook)
SH.sort(key=lambda s: s[0])

# ---------------- render
if __name__ == '__main__':
    BGS['surface'] = build_surface(); BGS['blueprint'] = build_blueprint(); BGS['under'] = build_under()
    BGS['honey'] = build_honey(); BGS['lab'] = build_lab(); BGS['dry'] = build_dry()
    src = open('/home/claude/ants/comp.py').read(); src = src[:src.index('fl=sorted')]
    g = {'__name__': 'ovl'}; exec(src, g); overlay = g['overlay']
    only = [int(a) for a in sys.argv[1:]]
    out = None
    if not only:
        out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '/home/claude/ants/ants2d_v.mp4'], stdin=subprocess.PIPE)
    for f in (only or range(1, N + 1)):
        t = (f - 1) / FPS
        i = max(k for k in range(len(SH)) if SH[k][0] <= t + 1e-6)
        t0, bgn, c0, c1, draw = SH[i]; t1 = SH[i + 1][0] if i + 1 < len(SH) else END
        lt = cl((t - t0) / max(.01, t1 - t0))
        cam = tuple(lerp(a, b, ease(lt) * .5 + lt * .5) for a, b in zip(c0, c1))
        fr = bg_frame(bgn, cam)
        s = cairo.ImageSurface.create_for_data(memoryview(fr).cast('B'), cairo.FORMAT_ARGB32, W, H, W * 4); c = cairo.Context(s)
        c.translate(W / 2, H / 2); c.scale(cam[2], cam[2]); c.translate(-cam[0], -cam[1])
        draw(c, lt, t); s.flush()
        img = fr[..., :3].copy()
        # punch-in flash on cut
        if t - t0 < .07 and i > 0: img = cv2.addWeighted(img, .75, np.full_like(img, 255), .25, 0)
        ov = overlay(t); oa = ov[..., 3:4].astype(np.uint16)
        img = ((ov[..., :3].astype(np.uint16) * 255 + img.astype(np.uint16) * (255 - oa)) // 255).astype(np.uint8)
        if only: cv2.imwrite(f'/home/claude/ants/stills/d_{f:04d}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 88])
        else: out.stdin.write(img.tobytes())
    if out: out.stdin.close(); out.wait()
