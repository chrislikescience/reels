# "From this American island you can see tomorrow" (Diomede Islands) — storyboard as code. lon in 0..360 space.
import sys, math, json, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/claude/dio')
from eng import *
load_map()
R = json.load(open(f'{ROOT}/map_wide_rings.json'))
def biggest(rs): return max((np.array(r) for r in rs), key=lambda a: len(a))
from shapely.geometry import Polygon as _P
def _ok(r): a = np.array(r); return _P(r).area > .05 and np.ptp(a[:, 0]) < 60
ALASKA = [np.array(r) for r in R['United States of America'] if _ok(r)]
CHUK = [np.array(r) for r in R['Russia'] if _ok(r)]
RC = json.load(open(f'{ROOT}/map_close_rings.json'))
def isl(rs, lo): return [np.array(r) for r in rs if abs(np.array(r)[:, 0].mean() - lo) < .1]
BIGD = (190.952, 65.79); LITD = (191.075, 65.754); IDL_X = 191.023
IDL_WIDE = [(180., 75.), (191.0, 68.25), (IDL_X, 65.5), (188.0, 64.08), (186.0, 62.3), (180., 57.5), (172., 53.)]
IDL_CLOSE = [(IDL_X, 66.2), (IDL_X, 65.3)]
BLUE, RED = '#3d6fb6', '#c23b30'
def ckeys(t, K):
    if t <= K[0][0]: return K[0][1]
    for (t0, v0), (t1, v1) in zip(K, K[1:]):
        if t <= t1:
            x = eio((t - t0) / max(1e-6, t1 - t0)); lz = lerp(math.log(v0[2]), math.log(v1[2]), x); z = math.exp(lz)
            # keep screen-space path sensible: weight position by inverse zoom
            w = (1 / z - 1 / v0[2]) / ((1 / v1[2] - 1 / v0[2]) or 1e-9) if abs(v1[2] - v0[2]) > 1 else x
            return (lerp(v0[0], v1[0], w), lerp(v0[1], v1[1], w), z)
    return K[-1][1]
def mapframe(cam): fr = render_map(cam); s, c = cairo_on(fr); return fr, s, c
def maplabel(c, cam, s_, lon, lat, size=44, col='#3b2a18', a=1., italic=False, k=1.):
    x, y = S(cam, lon, lat); text(c, s_, x, y, size, col, a, fam=SERIF, italic=italic, shadow=.0, k=k)
def char_on(c, cam, name, lon, lat, h, t, t0, flip=False, bob=0., ph=0., a=1., dx=0, dy=0, rot=0.):
    k = pop(t, t0)
    if k <= 0: return
    x, y = S(cam, lon, lat); draw_sprite(c, name, x + dx, y + dy, h * k, a=a, flip=flip, bob=bob, t=t, ph=ph, rot=rot)
def year(c, s_, t, t0, t1, y=H * .3, size=150):
    if not (t0 <= t < t1): return
    k = 1 + .8 * (1 - eo((t - t0) / .35)) + .06 * ((t - t0) / (t1 - t0)); a = eo((t - t0) / .3) * (1 - eio((t - (t1 - .25)) / .25))
    text(c, s_, W / 2, y, size, '#ffffff', a, fam=SERIF, k=k, shadow=.8)
def finish(fr, warm=.0, vign=.32): return grade(fr, warm=warm, vign=vign)
def pin(c, x, y, col, k, flag=None):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    contact_shadow(c, 0, 2, 50, .4)
    c.move_to(0, 0); c.curve_to(-8, -30, -34, -44, -34, -70); c.arc(0, -70, 34, math.pi, 0); c.curve_to(34, -44, 8, -30, 0, 0); c.close_path()
    c.set_source_rgba(*rgb(col)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, .35); c.set_line_width(3); c.stroke()
    c.arc(0, -70, 14, 0, 6.3); c.set_source_rgba(1, 1, 1, .95); c.fill(); c.restore()
def flag_us(c, x, y, w, k=1.):
    if k <= 0: return
    h = w * .53; c.save(); c.translate(x, y); c.scale(k, k); c.translate(-w / 2, -h / 2)
    for i in range(13): c.rectangle(0, i * h / 13, w, h / 13 + .5); c.set_source_rgba(*rgb('#b22234' if i % 2 == 0 else '#ffffff')); c.fill()
    c.rectangle(0, 0, w * .4, h * 7 / 13); c.set_source_rgba(*rgb('#3c3b6e')); c.fill()
    for r_ in range(4):
        for q in range(5): c.arc(w * .04 + q * w * .08, h * .07 + r_ * h * .13, w * .012, 0, 6.3); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.rectangle(0, 0, w, h); c.set_source_rgba(0, 0, 0, .4); c.set_line_width(2); c.stroke(); c.restore()
def flag_ru(c, x, y, w, k=1.):
    if k <= 0: return
    h = w * .6; c.save(); c.translate(x, y); c.scale(k, k); c.translate(-w / 2, -h / 2)
    for i, col in enumerate(('#ffffff', '#0039a6', '#d52b1e')): c.rectangle(0, i * h / 3, w, h / 3 + .5); c.set_source_rgba(*rgb(col)); c.fill()
    c.rectangle(0, 0, w, h); c.set_source_rgba(0, 0, 0, .4); c.set_line_width(2); c.stroke(); c.restore()
def banner(c, s_, x, y, k, col='#c23b30', size=54, rot=0.):
    if k <= 0: return
    font(c, SERIF, size); _, _, tw, th, _ = ext(c, s_)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k)
    w, h = tw + 70, size * 1.55
    c.set_source_rgba(0, 0, 0, .3); rrect(c, -w / 2 + 6, -h / 2 + 8, w, h, 14); c.fill()
    c.set_source_rgba(*rgb(col)); rrect(c, -w / 2, -h / 2, w, h, 14); c.fill_preserve()
    c.set_source_rgba(1, 1, 1, .9); c.set_line_width(4); c.stroke()
    c.restore(); text(c, s_, x, y + 2, size, '#ffffff', 1, fam=SERIF, k=k, shadow=.3, rot=rot)
def clock(c, x, y, r, hh, mm, k, face='#fff8ea', label=None):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.arc(6, 10, r, 0, 6.3); c.set_source_rgba(0, 0, 0, .3); c.fill()
    c.arc(0, 0, r, 0, 6.3); c.set_source_rgba(*rgb('#6b4a2a')); c.fill()
    c.arc(0, 0, r * .88, 0, 6.3); c.set_source_rgba(*rgb(face)); c.fill()
    for i in range(12):
        a_ = i / 12 * 6.283; c.move_to(math.sin(a_) * r * .72, -math.cos(a_) * r * .72); c.line_to(math.sin(a_) * r * .82, -math.cos(a_) * r * .82)
    c.set_source_rgba(*rgb('#3a2a1a')); c.set_line_width(r * .05); c.stroke()
    c.set_line_cap(C.LINE_CAP_ROUND)
    ha = (hh % 12 + mm / 60) / 12 * 6.283; ma = mm / 60 * 6.283
    c.move_to(0, 0); c.line_to(math.sin(ha) * r * .45, -math.cos(ha) * r * .45); c.set_line_width(r * .09); c.stroke()
    c.move_to(0, 0); c.line_to(math.sin(ma) * r * .68, -math.cos(ma) * r * .68); c.set_line_width(r * .05); c.stroke()
    c.arc(0, 0, r * .07, 0, 6.3); c.set_source_rgba(*rgb('#c23b30')); c.fill()
    c.restore()
    if label: text(c, label, x, y + r * k + 48, 46, '#ffffff', 1, fam=SERIF, k=k, shadow=.9)
def glowline(c, pts, prog, col='#ffd54a', w=8, a=1.):
    if prog <= 0 or a <= 0: return
    P = np.asarray(pts, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); tot = seg.sum(); L_ = tot * prog
    c.save(); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
    def path():
        c.move_to(*P[0]); acc = 0
        for i, sl in enumerate(seg):
            if acc + sl >= L_: q = P[i] + (P[i + 1] - P[i]) * (L_ - acc) / max(sl, 1e-6); c.line_to(*q); return q
            c.line_to(*P[i + 1]); acc += sl
        return P[-1]
    for ww, al in ((w * 4, .12), (w * 2.2, .22)):
        path(); c.set_source_rgba(*rgb(col, al * a)); c.set_line_width(ww); c.stroke()
    path(); c.set_dash([w * 2.6, w * 1.6]); c.set_source_rgba(*rgb(col, a)); c.set_line_width(w); tip = path(); c.stroke()
    c.restore(); return tip
def splash(c, x, y, t, n=10, seed=5, a=1.):
    rng = np.random.default_rng(seed)
    for i in range(n):
        ph = rng.random(); f = (t * 1.6 + ph) % 1; ang = rng.uniform(-2.6, -.5)
        d = 40 + 90 * f; xx, yy = x + math.cos(ang) * d, y + math.sin(ang) * d + 120 * f * f
        c.arc(xx, yy, 7 * (1 - f) + 2, 0, 6.3); c.set_source_rgba(1, 1, 1, .8 * (1 - f) * a); c.fill()
def ripples(c, x, y, t, a=1.):
    for i in range(3):
        f = (t * .8 + i / 3) % 1; c.save(); c.translate(x, y); c.scale(1, .22)
        c.arc(0, 0, 80 + 160 * f, 0, 6.3); c.restore(); c.set_source_rgba(1, 1, 1, .5 * (1 - f) * a); c.set_line_width(4); c.stroke()
def binocular_glow(c, x, y, t, k, s_='TOMORROW'):
    if k <= 0: return
    g = C.RadialGradient(x, y, 0, x, y, 300 * k); g.add_color_stop_rgba(0, 1, .85, .35, .55 * k); g.add_color_stop_rgba(1, 1, .85, .35, 0)
    c.set_source(g); c.arc(x, y, 300 * k, 0, 6.3); c.fill()
    for i in range(6):
        a_ = t * 1.5 + i * 1.05; sparkle(c, x + math.cos(a_) * 170 * k, y + math.sin(a_) * 60 * k, 14 * k, .9 * k)
    text(c, s_, x, y - 20, 92, '#fff3c4', k, fam=SERIF, k=.6 + .4 * k, shadow=.9)
def ice_curtain(c, cam, t, t0):
    k = eo((t - t0) / .7)
    if k <= 0: return
    x, _ = S(cam, IDL_X, 65.7); w = 120
    c.save()
    rng = np.random.default_rng(3)
    c.move_to(x - w * k, -10)
    for yy in range(0, H + 60, 60): c.line_to(x - w * k * (.6 + .4 * rng.random()), yy)
    for yy in range(H + 60, -60, -60): c.line_to(x + w * k * (.6 + .4 * rng.random()), yy)
    c.close_path()
    g = C.LinearGradient(x - w, 0, x + w, 0); g.add_color_stop_rgba(0, .75, .9, 1, .0); g.add_color_stop_rgba(.5, .9, .97, 1, .85); g.add_color_stop_rgba(1, .75, .9, 1, .0)
    c.set_source(g); c.fill(); c.restore()
    for i in range(30):
        yy = (i * 97 + t * 160) % H; xx = x + math.sin(i * 7.3 + t) * 60 * k
        c.arc(xx, yy, 4, 0, 6.3); c.set_source_rgba(1, 1, 1, .8 * k); c.fill()
# ================= SCENES =================
def sc_open(t):  # 0 - 3.3: our own map — dive from the strait onto the two islands, Big one glows "TOMORROW"
    tt = wt('s0', 'tomorrow'); ta = wt('s0', 'america')
    cam = ckeys(t, [(0, (191.0, 65.5, 170.)), (1.9, (191.012, 65.772, 2300.)), (2.9, (191.012, 65.772, 2450.)), (3.3, (LITD[0], LITD[1] - .005, 5200.))])
    fr, s, c = mapframe(cam)
    if cam[2] < 900:
        region(c, cam, ALASKA, BLUE, a=.85, lift=.3); region(c, cam, CHUK, '#b8a47a', a=.6, lift=.2)
    else:
        region(c, cam, isl(RC['Russia'], BIGD[0]), '#b8a47a', a=1., lift=.3)
        region(c, cam, isl(RC['United States of America'], LITD[0]), BLUE, a=eo((t - 1.0) / .4), lift=.5)
    xl, yl = S(cam, *LITD); xb, yb = S(cam, *BIGD)
    pr = (t * 1.3) % 1
    c.arc(xl, yl, 20 + 70 * pr, 0, 6.3); c.set_source_rgba(1, 1, 1, .9 * (1 - pr)); c.set_line_width(6); c.stroke()
    if cam[2] > 900:
        pin(c, xl, yl - 30, BLUE, pop(t, ta - .3)); flag_us(c, xl + 110, yl - 150, 96, pop(t, ta - .1))
    binocular_glow(c, xb, yb - 60, t, eo((t - tt + .15) / .4))
    return finish(fr)
def sc_where(t):  # 3.3 - 9.5
    t0 = 3.3; ta, tj, tb, tr = wt('s1', 'alaska'), wt('s1', 'just'), wt('s1', 'big'), wt('s1', 'russia')
    cam = ckeys(t, [(t0, (LITD[0], LITD[1] - .005, 5200.)), (ta - .25, (LITD[0], LITD[1] - .01, 4300.)), (ta + .55, (199., 64.6, 300.)),
                   (tj - .1, (198.6, 64.7, 320.)), (tj + .7, (191.012, 65.772, 2600.)), (9.6, (191.012, 65.772, 2750.))])
    fr, s, c = mapframe(cam)
    if cam[2] < 900:
        region(c, cam, ALASKA, BLUE, a=eo((t - ta) / .4), lift=eo((t - ta) / .4))
        if t > ta: x, y = S(cam, 205, 66.2); text(c, 'ALASKA', x - 80, y, 64, '#ffffff', eo((t - ta - .1) / .3), fam=SERIF, shadow=.8)
    else:
        region(c, cam, isl(RC['Russia'], BIGD[0]), '#b8a47a', a=1., lift=.3)
        if t > tb - .1: region(c, cam, isl(RC['Russia'], BIGD[0]), RED, a=eo((t - tb) / .35), lift=.5)
        region(c, cam, isl(RC['United States of America'], LITD[0]), BLUE, a=1 if t < ta else eo((t - tj - .3) / .4), lift=.5)
    if cam[2] > 900:
        x, y = S(cam, *LITD); pin(c, x, y - 30, BLUE, pop(t, t0 + .05) if t < ta else pop(t, tj + .4))
        if t < ta - .1 or t > tj + .5:
            flag_us(c, x + 110, y - 150, 96, pop(t, t0 + .25) if t < ta else pop(t, tj + .6))
            text(c, 'Little Diomede', x + 70, y + 150, 48, '#ffffff', 1, fam=SERIF, shadow=.9)
        if t > tj + .5:
            xb, yb = S(cam, *BIGD); pin(c, xb, yb - 30, RED, pop(t, tb))
            if t > tb: text(c, 'Big Diomede', xb, yb - 175, 48, '#ffffff', eo((t - tb) / .3), fam=SERIF, shadow=.9)
            flag_ru(c, xb - 190, yb - 110, 96, pop(t, tr))
            # ruler
            p = eo((t - (wt('s1', 'two') - .1)) / .8); xa, ya = S(cam, 191.048, 65.752); xb2, yb2 = S(cam, 191.0, 65.762)
            if p > 0:
                c.set_source_rgba(1, 1, 1, .95); c.set_line_width(6); c.move_to(xa, ya); c.line_to(lerp(xa, xb2, p), lerp(ya, yb2, p)); c.stroke()
                for xx, yy in ((xa, ya), (lerp(xa, xb2, p), lerp(ya, yb2, p))): c.arc(xx, yy, 10, 0, 6.3); c.fill()
                text(c, f'{2.4 * p:.1f} miles', (xa + xb2) / 2 - 20, (ya + yb2) / 2 + 100, 56, '#ffffff', 1, fam=SERIF, shadow=1.)
    return finish(fr)
def sc_line(t):  # 9.5 - 15.9: date line drawn, MON / TUE
    t0 = 9.5; td, tm, tu = wt('s2', 'date'), wt('s2', 'monday'), wt('s2', 'tuesday')
    cam = ckeys(t, [(t0, (190.3, 64.9, 125.)), (11.9, (190.9, 65.4, 165.)), (12.7, (191.012, 65.77, 2300.)), (15.9, (191.012, 65.77, 2450.))])
    fr, s, c = mapframe(cam)
    if cam[2] < 900:
        region(c, cam, ALASKA, BLUE, a=.9, lift=.3); region(c, cam, CHUK, RED, a=.9, lift=.3)
        glowline(c, Sv(cam, IDL_WIDE), eo((t - td + .2) / 1.4))
        xd, yd = S(cam, 191.01, 65.77); pr = (t * 1.2) % 1
        c.arc(xd, yd, 18 + 50 * pr, 0, 6.3); c.set_source_rgba(1, 1, 1, .9 * (1 - pr)); c.set_line_width(5); c.stroke()
        if t > td: x, y = W * .3, H * .64; text(c, 'International', x, y, 54, '#fff3c4', eo((t - td) / .3), fam=SERIF, shadow=.9); text(c, 'Date Line', x, y + 62, 54, '#fff3c4', eo((t - td) / .3), fam=SERIF, shadow=.9)
    else:
        region(c, cam, isl(RC['Russia'], BIGD[0]), RED, lift=.5); region(c, cam, isl(RC['United States of America'], LITD[0]), BLUE, lift=.5)
        glowline(c, Sv(cam, IDL_CLOSE), 1.)
        xl, yl = S(cam, *LITD); xb, yb = S(cam, *BIGD)
        draw_sprite(c, 'cal_mon', xl + 150, yl - 70, 280 * pop(t, tm - .05), bob=.3, t=t)
        draw_sprite(c, 'cal_tue', xb - 150, yb - 230, 280 * pop(t, tu - .05), bob=.3, t=t, ph=1)
    return finish(fr)
def sc_names(t):  # 15.9 - 19.4: split Yesterday / Tomorrow
    t0 = 15.9; ty, tt = wt('s3', 'yesterday'), wt('s3', 'tomorrow')
    lt = t - t0
    A = render_plate('littlebg', zoom=1.12 + .03 * lt, cx=.5, cy=.55); sA, cA = cairo_on(A)
    banner(cA, 'YESTERDAY ISLAND', W / 2, H * .66, pop(t, ty), col=BLUE, size=60, rot=-.03)
    flag_us(cA, W / 2, H * .58, 110, pop(t, ty + .1))
    B = render_plate('bigbg', zoom=1.15 + .03 * lt, cx=.5, cy=.4); sB, cB = cairo_on(B)
    banner(cB, 'TOMORROW ISLAND', W / 2, H * .25, pop(t, tt), col=RED, size=60, rot=.03)
    flag_ru(cB, W / 2, H * .17, 110, pop(t, tt + .1))
    sA.flush(); sB.flush()
    p = eo((t - (tt - .35)) / .45)
    yl, yr = lerp(-H * .2, H * .48, p), lerp(-H * .4, H * .40, p)
    yy, xx = np.mgrid[0:H, 0:W]; m = yy < (yl + (yr - yl) * xx / W)
    fr = np.where(m[..., None], B, A)
    s, c = cairo_on(fr)
    if p > 0: c.move_to(0, yl); c.line_to(W, yr); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(10); c.stroke()
    return finish(fr)
def sc_hours(t):  # 19.4 - 25.7: clocks, not 24 but 21
    t0 = 19.4; tn, tz, t21 = wt('s4', 'not'), wt('s4', 'zones'), wt('s4', 'twenty-one')
    cam = ckeys(t, [(t0, (191.012, 65.775, 2100.)), (25.7, (191.012, 65.775, 2250.))])
    fr, s, c = mapframe(cam)
    region(c, cam, isl(RC['Russia'], BIGD[0]), RED, lift=.5); region(c, cam, isl(RC['United States of America'], LITD[0]), BLUE, lift=.5)
    glowline(c, Sv(cam, IDL_CLOSE), 1., a=.8)
    spin = eo((t - tz) / 1.6)  # Big clock spins from 9:00 (24h) back to 6:00 (21h ahead)
    mm_little = 0 + 60 * 0; xl, yl = S(cam, *LITD); xb, yb = S(cam, *BIGD)
    clock(c, xl + 30, yl - 300, 120, 9, 0, pop(t, t0 + .1), label='MON 9:00 AM')
    hb = 9 - 3 * spin
    clock(c, xb - 30, yb - 380, 120, int(hb), (hb % 1) * 60, pop(t, t0 + .3), label='TUE ' + ('9:00 AM' if spin < .5 else '6:00 AM'))
    # "24 hours" crossed out, then "21 hours"
    k24 = pop(t, tn - .1) * (1 - eio((t - (t21 - .3)) / .3))
    if k24 > 0:
        text(c, '24 hours?', W / 2, H * .7, 90, '#ffffff', k24, fam=SERIF, shadow=.9, k=k24)
        if t > tn + .5:
            pp = eo((t - tn - .5) / .3); c.set_source_rgba(*rgb('#e23b2e', k24)); c.set_line_width(14); c.move_to(W * .25, H * .7); c.line_to(lerp(W * .25, W * .75, pp), H * .7 - 20 * pp); c.stroke()
    banner(c, '21 HOURS AHEAD', W / 2, H * .7, pop(t, t21), col=RED, size=66)
    return finish(fr)
def sc_families(t):  # 25.7 - 29.9: villagers on both islands, umiak crossing
    t0 = 25.7; tf, tbo = wt('s5', 'families'), wt('s5', 'boat')
    cam = ckeys(t, [(t0, (191.012, 65.775, 2300.)), (29.9, (191.012, 65.772, 2600.))])
    fr, s, c = mapframe(cam)
    region(c, cam, isl(RC['Russia'], BIGD[0]), '#8a7a5a', a=.5, lift=.3); region(c, cam, isl(RC['United States of America'], LITD[0]), '#8a7a5a', a=.5, lift=.3)
    for i, (lo, la, fl) in enumerate(((190.94, 65.775, False), (190.965, 65.80, True), (191.07, 65.748, True), (191.085, 65.76, False))):
        char_on(c, cam, 'villager', lo, la, 210, t, tf + i * .15, flip=fl, bob=.6, ph=i)
    if t > tbo - .3:
        p = eio((t - tbo + .3) / 2.0); lo = lerp(191.04, 191.0, p); la = 65.745 + .004 * math.sin(p * 3)
        x, y = S(cam, lo, la); draw_sprite(c, 'umiak', x, y + 6 * math.sin(t * 5), 120 * pop(t, tbo - .3), flip=True, shadow=False); ripples(c, x, y + 10, t, .7)
    glowline(c, Sv(cam, IDL_CLOSE), 1., a=.35)
    return finish(fr, warm=.03)
def sc_sled(t):  # 29.9 - 32.5: dog sled over the ice
    t0 = 29.9; lt = t - t0
    fr = render_plate('icebg', zoom=1.08 + .03 * lt, cx=.5, cy=.55); s, c = cairo_on(fr)
    x = lerp(W * 1.25, W * .25, eio(lt / 2.6)); draw_sprite(c, 'dogsled', x, H * .74, 330, bob=.6, t=t, flip=False)
    draw_sprite(c, 'villager', x + 230, H * .745, 300, bob=.8, t=t, ph=1, flip=True)
    snow(c, t, n=90, a=.8, speed=1.2)
    return finish(fr, warm=.04)
def sc_1948(t):  # 32.5 - 39.75
    t0 = 32.5; ts, tm, tsh, tic = wt('s6', 'soviets'), wt('s6', 'moved'), wt('s6', 'shut'), wt('s6', 'ice')
    cam = ckeys(t, [(t0, (191.0, 65.78, 2300.)), (tm + .2, (190.98, 65.785, 2400.)), (tm + 1.0, (188.6, 65.6, 200.)), (tsh - .2, (188.8, 65.6, 215.)),
                   (tsh + .5, (191.012, 65.775, 2300.)), (39.8, (191.012, 65.775, 2450.))])
    fr, s, c = mapframe(cam)
    if cam[2] > 900:
        region(c, cam, isl(RC['Russia'], BIGD[0]), RED, lift=.5); region(c, cam, isl(RC['United States of America'], LITD[0]), BLUE, lift=.5)
        if t < tm + .6:
            for i, (lo, la, fl) in enumerate(((190.94, 65.775, False), (190.965, 65.80, True))):
                char_on(c, cam, 'villager', lo, la, 210, t, t0 - 5, flip=fl, bob=.4, ph=i, dx=-260 * eio((t - tm) / .6), a=1 - eo((t - tm) / .6))
        char_on(c, cam, 'soldier', 190.955, 65.79, 260, t, ts, bob=.2)
        if t > tsh:
            k = eo((t - tsh) / .4); x, _ = S(cam, IDL_X, 65.7)
            c.set_source_rgba(*rgb('#e23b2e', k)); c.set_line_width(16); c.move_to(x, 0); c.line_to(x, H); c.stroke()
            ice_curtain(c, cam, t, tic - .2)
            banner(c, 'THE ICE CURTAIN', W / 2, H * .22, pop(t, tic), col='#2c5d8a', size=64)
        char_on(c, cam, 'villager', 191.07, 65.752, 210, t, t0 - 5, bob=.3, flip=True)
    else:
        region(c, cam, CHUK, RED, a=.85, lift=.4); region(c, cam, ALASKA, BLUE, a=.85, lift=.4)
        xb, yb = S(cam, *BIGD); xm, ym = S(cam, 186.6, 65.5); p = eo((t - tm - .6) / .8)
        if p > 0: arrow(c, xb, yb, lerp(xb, xm, p), lerp(yb, ym, p), col='#ffffff', w=14)
        text(c, 'Moved to Siberia', W / 2, H * .3, 58, '#ffffff', p, fam=SERIF, shadow=.9)
    year(c, '1948', t, wt('s6', '1948') - .05, ts + .8, y=H * .2)
    return finish(fr)
def sc_swim(t):  # 39.75 - 43.0: swimmer in the cold strait
    t0 = 39.75; tl, tf = wt('s7', 'lynne'), wt('s7', 'freezing')
    lt = t - t0; fr = render_plate('swimbg', zoom=1.1 + .04 * lt, cx=.5, cy=.5); s, c = cairo_on(fr)
    wl = H * .68; x = W * .5 + 30 * math.sin(t * 1.3)
    c.save(); c.rectangle(0, 0, W, wl + 12 * math.sin(t * 4)); c.clip()
    draw_sprite(c, 'swimmer', x, wl + 330, 720, shadow=False, rot=.05 * math.sin(t * 3)); c.restore()
    ripples(c, x, wl, t); splash(c, x - 160, wl, t); splash(c, x + 160, wl, t, seed=9)
    nametag(c, 'Lynne Cox', W / 2, H * .17, pop(t, tl))
    year(c, '1987', t, wt('s7', '1987') - .05, tl - .1, y=H * .22)
    return finish(fr, warm=-.02)
def sc_cross(t):  # 43.0 - 50.0: path across the date line, MON -> TUE
    t0 = 43.0; t2, tcl = wt('s8', 'two'), wt('s8', 'climbed')
    cam = ckeys(t, [(t0, (191.025, 65.765, 2700.)), (50.0, (191.0, 65.775, 3000.))])
    fr, s, c = mapframe(cam)
    region(c, cam, isl(RC['Russia'], BIGD[0]), RED, lift=.5); region(c, cam, isl(RC['United States of America'], LITD[0]), BLUE, lift=.5)
    glowline(c, Sv(cam, IDL_CLOSE), 1., a=.8)
    ice_curtain(c, cam, t, t0 - 5)
    P = [(191.052, 65.749), (191.03, 65.744), (191.012, 65.748), (190.99, 65.758), (190.975, 65.770)]
    p = eio((t - t0 - .2) / (tcl - t0 + .2)); pts = Sv(cam, P)
    tip = glowline(c, pts, max(p, .001), col='#ffffff', w=6)
    if tip is not None:
        draw_sprite(c, 'swimmer', tip[0], tip[1] + 60, 190, shadow=False, flip=True); ripples(c, tip[0], tip[1] + 10, t, .8)
    xl, yl = S(cam, *LITD); xb, yb = S(cam, *BIGD)
    xi, _ = S(cam, IDL_X, 65.7); crossed = tip is not None and tip[0] < xi
    draw_sprite(c, 'cal_tue' if crossed else 'cal_mon', W * .5, H * .3, 260 * (1 + .25 * max(0, 1 - abs(tip[0] - xi) / 60) if tip is not None else 1), shadow=False)
    if t > t2 - .1: text(c, '2 hours later', W / 2, H * .66, 70, '#ffffff', eo((t - t2) / .3) * (1 - eo((t - tcl - .6) / .3)), fam=SERIF, shadow=.9)
    char_on(c, cam, 'soldier', 190.965, 65.778, 200, t, tcl - .2, flip=True)
    return finish(fr)
def sc_toast(t):  # 50.0 - 53.65
    t0 = 50.0; tr, tg, tto = wt('s8', 'reagan'), wt('s8', 'gorbachev'), wt('s8', 'toast')
    lt = t - t0; fr = render_plate('dinnerbg', zoom=1.1 + .04 * lt, cx=.5, cy=.55); s, c = cairo_on(fr)
    nametag(c, 'White House, Dec 1987', W / 2, H * .15, pop(t, t0 + .2))
    sw = eo((t - tto) / .35) * 40
    draw_sprite(c, 'usleader', W * .3 + sw, H * .86, 640 * pop(t, tr - .1), bob=.3, t=t)
    draw_sprite(c, 'sovleader', W * .72 - sw, H * .86, 640 * pop(t, tg - .1), bob=.3, t=t, ph=1)
    if t > tto:
        for i in range(8): sparkle(c, W * .5 + math.cos(i) * 120 * eo((t - tto) / .5), H * .5 + math.sin(i * 1.7) * 80, 22, 1 - eo((t - tto - .4) / .5))
    return finish(fr, warm=.05)
def sc_today(t):  # 53.65 - 58.35: Big Diomede off limits
    t0 = 53.65; tof, tso, tws = wt('s9', 'off'), wt('s9', 'soldiers'), wt('s9', 'weather')
    lt = t - t0; fr = render_plate('bigbg', zoom=1.1 + .05 * lt, cx=.5, cy=.45); s, c = cairo_on(fr)
    banner(c, 'TOMORROW ISLAND', W / 2, H * .14, pop(t, t0 + .15), col=RED, size=56)
    if t > tof:
        k = pop(t, tof); c.save(); c.translate(W * .5, H * .4); c.scale(k, k)
        c.arc(0, 0, 120, 0, 6.3); c.set_source_rgba(*rgb('#d62d20')); c.fill(); c.rectangle(-80, -22, 160, 44); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.arc(0, 0, 120, 0, 6.3); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(10); c.stroke(); c.restore()
        text(c, 'OFF LIMITS', W / 2, H * .4 + 180 * k, 70, '#ffffff', k, fam=SERIF, shadow=1., k=k)
    draw_sprite(c, 'soldier', W * .28, H * .9, 560 * pop(t, tso), bob=.2, t=t)
    draw_sprite(c, 'station', W * .72, H * .9, 460 * pop(t, tws), t=t)
    snow(c, t, n=60, a=.5)
    return finish(fr, warm=-.03)
def sc_end(t):  # 58.35 - END: eighty Americans looking at Tomorrow
    t0 = 58.35; te, tt = wt('s10', 'eighty'), wt('s10', 'tomorrow')
    lt = t - t0; z = 1.08 + .05 * lt; cy = keys(t, [(t0, .55), (tt - .5, .55), (tt + .5, .46)])
    fr = render_plate('littlebg', zoom=z, cx=.5, cy=cy); s, c = cairo_on(fr)
    snow(c, t, n=70, a=.7, speed=.6)
    for i, (xx, fl) in enumerate(((W * .2, False), (W * .78, True))):
        draw_sprite(c, 'villager', xx, H * .92, 520 * pop(t, t0 + .1 + i * .15), flip=fl, bob=.4, t=t, ph=i)
    draw_sprite(c, 'kid', W * .5, H * .95, 520 * pop(t, t0 + .3), bob=.4, t=t)
    n = int(80 * eo((t - te + .1) / .6))
    if t > te - .1: banner(c, f'~{n} people', W / 2, H * .62, pop(t, te - .1), col=BLUE, size=60)
    binocular_glow(c, W * .62, H * .3, t, eo((t - tt + .1) / .4))
    return finish(fr, warm=.02)
TL = [(0.0, sc_open, None), (3.3, sc_where, None), (9.5, sc_line, 'zoomout'), (15.9, sc_names, 'whip'), (19.4, sc_hours, 'whip'),
      (25.7, sc_families, 'whip'), (29.9, sc_sled, 'whip'), (32.5, sc_1948, 'whip'), (39.75, sc_swim, 'zoomin'), (43.0, sc_cross, 'whip'),
      (50.0, sc_toast, 'whip'), (53.65, sc_today, 'whip'), (58.35, sc_end, 'flash')]
TD = .3
def frame_at(t):
    i = max(k for k in range(len(TL)) if TL[k][0] <= t + 1e-6)
    t0, fn, tr = TL[i]; fr = fn(t)
    if tr and i > 0 and t - t0 < TD:
        x = (t - t0) / TD; prev = TL[i - 1][1](t)
        if tr == 'whip':
            a = mblur(prev, 120 * (1 - x) + 40); b = mblur(fr, 140 * (1 - x))
            a = np.roll(a, int(-W * .25 * x), 1); b = np.roll(b, int(W * .25 * (1 - x)), 1)
            fr = cv2.addWeighted(a, 1 - eio(x), b, eio(x), 0)
        elif tr in ('zoomin', 'zoomout'):
            zf = 1 + 1.2 * x if tr == 'zoomin' else 1 - .3 * x
            a = cv2.warpAffine(prev, cv2.getRotationMatrix2D((W / 2, H / 2), 0, zf), (W, H), borderMode=cv2.BORDER_REFLECT)
            zb = 1.35 - .35 * eo(x) if tr == 'zoomin' else .8 + .2 * eo(x)
            b = cv2.warpAffine(fr, cv2.getRotationMatrix2D((W / 2, H / 2), 0, zb), (W, H), borderMode=cv2.BORDER_REFLECT)
            fr = cv2.addWeighted(a, 1 - eio(x), b, eio(x), 0)
        elif tr == 'flash':
            fr = cv2.addWeighted(fr, 1, np.full_like(fr, 255), .6 * (1 - x), 0)
    return fr
CH = []
for L in D['lines']:
    cur = []
    for w in L['words']:
        cur.append(w)
        if len(cur) >= 3 or w['w'][-1] in ',.?!': CH.append(cur); cur = []
    if cur: CH.append(cur)
CAP = [(ch[0]['t0'], (CH[i + 1][0]['t0'] if i + 1 < len(CH) else END), ' '.join(w['w'] for w in ch)) for i, ch in enumerate(CH)]
def captions(fr, t):
    s, c = cairo_on(fr)
    for a, b, txt in CAP:
        if a <= t < b: text(c, txt, W / 2, H * .79, 50, '#ffffff', 1, fam=SANS, shadow=1.0); break
    s.flush(); return fr
def render(t): fr = frame_at(t); return captions(fr, t)
if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for tt in map(float, sys.argv[2:]):
            fr = render(tt); cv2.imwrite(f'{ROOT}/st_{tt:05.1f}.jpg', fr[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 88])
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], stdin=subprocess.PIPE)
        f = int(round(a * 30))
        while f / 30 < b:
            p.stdin.write(render(f / 30).tobytes()); f += 1
        p.stdin.close(); p.wait()
        if p.returncode == 0: import os; os.replace(out + '.tmp.mp4', out)
