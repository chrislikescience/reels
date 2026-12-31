"""Spain's clock is wrong. Hero picture: the dinner plate IS the clock. Every time comes from the spoken words in lines.json."""
import sys, math, json, random, subprocess, numpy as np, cv2, cairocffi as C
import sam as S
from cine import *; from geostyle import fill, label, caption, _font, zoomblur
import captions
GR, RG, pop, rr, path, page = S.GR, S.RG, S.pop, S.rr, S.path, S.page; GOLD, BLUE, RED = '#ffb51f', '#2f86ff', '#ff3b30'
D = json.load(open('lines.json')); LN = {l['id']: l for l in D['lines']}; END = D['dur']
def w(i, s, n=0): return [x['t0'] for x in LN[i]['words'] if x['w'].lower().strip(".,?!…'").startswith(s)][n]
def T0(i): return LN[i]['t0']
MAD, LON, BER = (-3.7, 40.42), (-0.12, 51.5), (13.4, 52.52)
def keyed(t, *p):
    if t <= p[0][0]: return p[0][1]
    for (a, x), (b, y) in zip(p, p[1:]):
        if t <= b: return x + (y - x) * io((t - a) / max(1e-6, b - a))
    return p[-1][1]
def tint(fr, col, a): return fr if a < .01 else np.ascontiguousarray(cv2.addWeighted(fr, 1 - a, np.full_like(fr, (*col, 255)), a, 0))
def sepia(fr, a):
    if a < .01: return fr
    g = cv2.cvtColor(fr[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; g = np.clip(.12 + g * 1.05, 0, 1); o = np.stack([g * 128 + 16, g * 172 + 12, g * 205 + 12], -1); m = fr[..., :3].astype(np.float32); o = o * .86 + m * .14; out = fr.copy(); out[..., :3] = np.clip(m * (1 - a) + o * a, 0, 255); return out
def center(c, s, x, y, z, col, a=1.): _font(c, z); e = c.text_extents(s); c.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1]); c.set_source_rgba(*rgb(col, a)); c.show_text(s); c.new_path()
def lg(c, x0, y0, x1, y1, a, b, al=1.): g = C.LinearGradient(x0, y0, x1, y1); g.add_color_stop_rgba(0, *rgb(a, al)); g.add_color_stop_rgba(1, *rgb(b, al)); c.set_source(g)
def land(c, xy, code, col, a=1., st=.45): fill(c, lambda c: [(path(c, xy(r)), c.close_path()) for r in RG[code]], col, a, strength=st)
def ground(t, K, draw): return S.ground(t, K, draw)
def grad(a, b):
    v = np.linspace(0, 1, H)[:, None]; g = np.zeros((H, W, 4), np.uint8); p, q = [[int(x[i:i + 2], 16) for i in (5, 3, 1)] for x in (a, b)]; g[..., 3] = 255
    for i in range(3): g[..., i] = p[i] + (q[i] - p[i]) * v
    return g
def clock(c, x, y, R, h, a=1., rim='#1b2550', face='#ffffff', ink='#1b1f2e', hot='#ff3b30', plate=False, crack=0., nums=True, blur=0., sh=1.):
    """h = hours as a float; plate=True turns the rim into a dinner plate"""
    if R <= 1: return
    c.save(); c.translate(x, y); c.scale(R / 100, R / 100); c.new_path()
    for d, al in ((16, .10), (9, .14)): c.arc(2, 6 + d * .4, 104 + d * .5, 0, 6.3); c.set_source_rgba(0, 0, 0, al * a * sh); c.fill()
    if plate:
        c.arc(0, 0, 112, 0, 6.3); lg(c, -80, -100, 80, 110, '#ffffff', '#d5dae6', a); c.fill(); c.arc(0, 0, 104, 0, 6.3); c.set_line_width(3.2); c.set_source_rgba(*rgb('#2b62c9', a)); c.stroke(); c.arc(0, 0, 98.5, 0, 6.3); c.set_line_width(1.2); c.stroke(); c.arc(0, 0, 84, 0, 6.3); lg(c, -60, -80, 60, 90, '#e3e8f2', '#ffffff', a); c.fill(); c.arc(0, 0, 81, 0, 6.3); c.set_source_rgba(*rgb('#ffffff', a)); c.fill(); q = .80
    else: c.arc(0, 0, 103, 0, 6.3); c.set_source_rgba(*rgb(rim, a)); c.fill(); c.arc(0, 0, 90, 0, 6.3); lg(c, 0, -90, 0, 90, face, '#e6e9f1' if face == '#ffffff' else face, a); c.fill(); q = .88
    for i in range(60):
        an = i * math.pi / 30; m = i % 5 == 0; r1 = 98 * q; r0 = r1 - (10 if m else 4); c.move_to(math.sin(an) * r0, -math.cos(an) * r0); c.line_to(math.sin(an) * r1, -math.cos(an) * r1); c.set_line_width(3.2 if m else 1.2); c.set_source_rgba(*rgb(ink, a * (1 if m else .55))); c.stroke()
    if nums:
        for i in range(1, 13): an = i * math.pi / 6; center(c, str(i), math.sin(an) * 71 * q, -math.cos(an) * 71 * q, 15.5 * q + 1, ink, a)
    c.set_line_cap(C.LINE_CAP_ROUND)
    for an, L, ww, col in ((h * math.pi / 6, 46 * q, 8.5, ink), (h * 2 * math.pi, 68 * q, 5.5, ink)):
        for dx, al in ((3, .18), (0, 1)): c.move_to(dx - math.sin(an) * 9, dx + math.cos(an) * 9); c.line_to(dx + math.sin(an) * L, dx - math.cos(an) * L); c.set_line_width(ww); c.set_source_rgba(*(rgb(col, a) if al == 1 else (0, 0, 0, al * a))); c.stroke()
    c.arc(0, 0, 7, 0, 6.3); c.set_source_rgba(*rgb(hot, a)); c.fill()
    if crack > 0:
        rn = random.Random(3)
        for k in range(9):
            an = k * .7 + rn.random() * .4; px, py = 14 + rn.random() * 6, -10; c.move_to(px, py); r = 0
            while r < 92 * crack: r += rn.uniform(10, 20); an += rn.uniform(-.38, .38); X, Y = px + math.cos(an) * r, py + math.sin(an) * r; R2 = math.hypot(X, Y); s_ = min(1, (108 if plate else 90) / R2); c.line_to(X * s_, Y * s_)
            c.set_line_width(1.5); c.set_source_rgba(.10, .11, .18, .9 * a); c.stroke()
    c.restore()
def fork(c, x, y, s, a=1.):
    c.save(); c.translate(x, y); c.scale(s, s); lg(c, -20, 0, 24, 0, '#f4f6fb', '#aab3c6', a); rr(c, -5, -20, 10, 150, 5); c.fill(); lg(c, -20, 0, 24, 0, '#f4f6fb', '#aab3c6', a); c.move_to(-20, -70); c.curve_to(-20, -30, -12, -18, 0, -14); c.curve_to(12, -18, 20, -30, 20, -70); c.close_path(); c.fill()
    for i in range(4): lg(c, -20, 0, 24, 0, '#f4f6fb', '#aab3c6', a); rr(c, -20 + i * 11.3, -118, 6, 56, 3); c.fill()
    c.restore()
def knife(c, x, y, s, a=1.):
    c.save(); c.translate(x, y); c.scale(s, s); lg(c, -14, 0, 14, 0, '#aab3c6', '#f4f6fb', a); rr(c, -6, 10, 12, 120, 6); c.fill(); lg(c, -14, 0, 14, 0, '#c3cad8', '#ffffff', a); c.move_to(-8, 12); c.line_to(-8, -118); c.curve_to(10, -106, 15, -60, 11, 12); c.close_path(); c.fill(); c.restore()
def ring(c, x, y, u, r0=60, r1=900, col='#ffd98a', ww=24):
    if 0 < u < 1: c.new_path(); c.arc(x, y, r0 + (r1 - r0) * out5(u), 0, 6.3); c.set_line_width(ww * (1 - u) + 1); c.set_source_rgba(*rgb(col, 1 - u)); c.stroke()
def standclock(c, x, y, k, t, ph, h, R=118, col='#1b2550', lift=260, **kw):
    if k <= .01: return
    yb = y - lift * k + 7 * math.sin(t * 2.4 + ph); c.save(); c.translate(x, y); c.scale(1, .35); c.new_path(); c.arc(0, 0, 38 * k, 0, 6.3); c.set_source_rgba(0, 0, 0, .45); c.fill(); c.restore(); c.move_to(x, y); c.line_to(x, yb + R * k * .8); c.set_line_width(9); c.set_source_rgba(1, 1, 1, .95); c.stroke(); clock(c, x, yb, R * k, h, rim=col, **kw)
# ---- when
tB, tC, tE1, tF, tF2, tG, tHh, tI, tJ, tK, tL = 1.02, T0('s1') - .12, T0('s3') - .15, T0('s4') - .1, w('s4', 'eleven') - .22, T0('s5') - .08, T0('s6') - .08, T0('s7') - .08, T0('s8') - .1, T0('s9') - .1, T0('s10') - .1; tDd = T0('s2') - .12
def A(t):
    u = out5(t / tB) * .95 + .05 * t / tB; lo, la, R = -86 + 82.3 * u, 18 + 22 * u, 330 + 260 * u + 90 * t; fr = S.globe(lo, la, R); c = surf(fr); x, y, v = S.gxy(*MAD, lo, la, R); k = pop(t, .3)
    if v > .1 and k > 0:
        for j in range(2): p = (t * 1.6 + j * .5) % 1; c.arc(x, y, 12 + 80 * p, 0, 6.3); c.set_source_rgba(*rgb(GOLD, (1 - p) * k)); c.set_line_width(7); c.stroke()
        c.arc(x, y, 17 * k, 0, 6.3); c.set_source_rgba(*rgb(GOLD)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(5); c.stroke()
    c.get_target().flush(); return fr
def nightsky(c, n, seed=4, hh=.34):
    rn = random.Random(seed)
    for i in range(80): c.arc(rn.uniform(0, W), rn.uniform(0, H * hh), rn.uniform(1.2, 3.4), 0, 6.3); c.set_source_rgba(1, 1, .92, n * rn.uniform(.35, 1)); c.fill()
def B(t):   # Spain by night, dinner clock at ten
    K = [(tB, (-3.9, 39.2, 62, 40, 6)), (tC, (-3.7, 39.7, 78, 30, -3))]; fr, cam, pi, ro = ground(t, K, lambda c, xy: land(c, xy, 'ESP', GOLD, 1, .40)); fr = tint(fr, (58, 20, 10), .42); c = surf(fr); nightsky(c, .9); x, y, _ = GR.proj(cam, *MAD, pi, ro); tt = w('s0', 'ten'); k = pop(t, tB + .13, .34); h = keyed(t, (tB, 6.), (tt + .08, 10.)); X, Y, R = x, y - 330, 205
    if k > 0:
        c.move_to(x, y); c.line_to(x, Y + R * k * .9); c.set_line_width(12); c.set_source_rgba(1, 1, 1, .95); c.stroke(); kk = max(.01, pop(t, tB + .2, .3)); fork(c, X - (R * 1.12 + 62) * kk, Y + 6, 1.5 * kk); knife(c, X + (R * 1.12 + 58) * kk, Y + 6, 1.5 * kk); clock(c, X, Y, R * k * (1 + .08 * max(0, 1 - abs(t - tt - .1) / .16)), h, plate=True); ring(c, X, Y, (t - tt - .08) / .7, 200, 900)
    label(c, 'SPAIN', x, y + 230, 104, a=cl((t - tB - .15) * 6), k=pop(t, tB + .15), glow='#ff8a00'); c.get_target().flush(); return fr
CLOTH = None
def cloth(t, warm=1.):
    global CLOTH
    if CLOTH is None:
        g = np.zeros((H + 500, W + 500, 4), np.uint8); g[...] = (38, 24, 150, 255); n = 170
        for yy in range(0, H + 500, n):
            for xx in range(0, W + 500, n): a, b = (yy // n) % 2, (xx // n) % 2; g[yy:yy + n, xx:xx + n, :3] = ((232, 236, 246), (120, 108, 214), (120, 108, 214), (44, 30, 176))[a * 2 + b]
        CLOTH = np.ascontiguousarray(g)
    k = 1.04 + .02 * noise1(t * .7, 5); ro = -.20 + .025 * noise1(t, 3); M = np.float32([[math.cos(ro) * k, -math.sin(ro) * k, W / 2], [math.sin(ro) * k, math.cos(ro) * k, H / 2]]); M[:, 2] -= M[:, :2] @ np.array([W / 2 + 250 + 40 * noise1(t * .8, 2), H / 2 + 250 + 40 * noise1(t * .8, 6)]); fr = np.ascontiguousarray(cv2.warpAffine(CLOTH, M, (W, H), borderMode=cv2.BORDER_REFLECT)); return fr
def vign(fr, c, al=.55, x=W / 2, y=H * .42): g = C.RadialGradient(x, y, 300, x, y, 1250); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, .06, 0, .04, al); c.set_source(g); c.paint()
def Cc(t):   # the plate is the clock, and the clock is broken
    tl, tk, tr = w('s1', 'late'), w('s1', 'clock'), w('s1', 'wrong'); fr = cloth(t); c = surf(fr); vign(fr, c, .62); z = keyed(t, (tC, .92), (tl, 1.0), (tk, 1.07), (tDd, 1.14)); s = cl((t - tk) / .12); jit = 7 * math.sin(t * 70) * s * cl(1 - (t - tr - .15) / .3); X, Y, R = W / 2 + jit, H * .42, 302 * z
    fork(c, X - R * 1.12 - 78 * z, Y, 2.35 * z); knife(c, X + R * 1.12 + 74 * z, Y, 2.35 * z); clock(c, X, Y, R, 10. + (.05 * math.sin(t * 47) * s * cl(1 - (t - tr) / .5)), plate=True, crack=out5((t - tk) / .35) if t > tk else 0)
    if t < tk: q = pop(t, tl - .05); q > 0 and label(c, 'NOT LATE', W / 2, H * .15, 104, k=q, glow='#1f9d4d')
    else: label(c, 'WRONG', W / 2, H * .15, 170, '#ffffff', a=cl((t - tr) * 8), k=2 - out5((t - tr) / .3) if t > tr else 0, glow='#ff1f14', rot=-.05); ring(c, X, Y, (t - tk) / .6, 300, 1100, '#ff8a80', 30)
    c.get_target().flush(); return tint(fr, (40, 30, 255), .22 * max(0, 1 - abs(t - tk - .08) / .16))
KD = [(tDd, (-4., 41.5, 58, 34, -6)), (w('s2', 'below') - .1, (-4.2, 44.2, 47, 30, 3)), (w('s2', 'same') - .2, (-4.0, 46.4, 38, 24, -2)), (tE1, (-3.6, 46.6, 41, 20, 2))]
def Dd(t):   # straight below the UK; one sunrise crosses both
    tl, tu, tb, ts = w('s2', 'look'), w('s2', 'uk'), w('s2', 'right'), w('s2', 'sun'); day = (t - w('s2', 'get') + .1) / 1.9
    def d(c, xy):
        a, b = xy([(-7.6, 60), (-7.6, 34)]), xy([(1.2, 60), (1.2, 34)]); q = io((t - tb) / .7)
        if q > 0: y0, y1 = b[1][1], b[0][1]; yy = y0 + (y1 - y0) * q; c.rectangle(a[0][0], yy, b[0][0] - a[0][0], y0 - yy); c.set_source_rgba(1, .86, .35, .20); c.fill(); [(c.move_to(X, y0), c.line_to(X, yy), c.set_line_width(8), c.set_dash([34, 22], -t * 80), c.set_source_rgba(1, .9, .5, .95), c.stroke()) for X in (a[0][0], b[0][0])]; c.set_dash([])
        land(c, xy, 'ESP', GOLD, 1, .5); land(c, xy, 'GBR', BLUE, io((t - tu + .15) / .35), .5)
        if day > 0:                       # night side retreats west as the sun comes up
            X = xy([(26 - 44 * io(day), 45)])[0][0]; g = C.LinearGradient(X - 420, 0, X + 60, 0); g.add_color_stop_rgba(0, .01, .02, .13, .72 * (1 - cl((day - .95) * 5))); g.add_color_stop_rgba(1, .01, .02, .13, 0); c.set_source(g); c.paint(); g = C.LinearGradient(X - 60, 0, X + 520, 0); f = .5 * (1 - cl((day - .7) * 3)); g.add_color_stop_rgba(0, 1, .7, .2, 0); g.add_color_stop_rgba(.35, 1, .8, .35, f); g.add_color_stop_rgba(1, 1, .9, .6, 0); c.set_source(g); c.paint()
    fr, cam, pi, ro = ground(t, KD, d); c = surf(fr); x, y, _ = GR.proj(cam, -3.8, 39.6, pi, ro); x2, y2, _ = GR.proj(cam, -2.2, 53.0, pi, ro); f = max(0, 1 - abs(t - w('s2', 'same', 1) - .25) / .35); label(c, 'SPAIN', x, y + 8, 82, k=1 + .22 * f, glow='#ff8a00'); label(c, 'UK', x2, y2, 86, a=cl((t - tu + .1) * 6), k=pop(t, tu - .1) * (1 + .22 * f), glow='#1f6bff')
    if day > 0:
        u = cl(day); sx = W * 1.12 - (W * .62) * out5(u * .55); sy = H * .115 + 40 * math.sin(t); 
        for i in range(14): a = i * math.pi / 7 + t * .5; c.move_to(sx + math.cos(a) * 118, sy + math.sin(a) * 118); c.line_to(sx + math.cos(a) * 168, sy + math.sin(a) * 168); c.set_line_width(15); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(1, .83, .25, 1); c.stroke()
        c.arc(sx, sy, 94, 0, 6.3); lg(c, sx - 60, sy - 80, sx + 60, sy + 90, '#ffe680', '#ffb51f'); c.fill()
    c.get_target().flush(); return fr
KE = [(tE1, (-2.6, 48.2, 60, 32, 5)), (w('s3', 'london') + .5, (-2.4, 49.2, 52, 28, 2)), (w('s3', 'one'), (-2.8, 43.6, 56, 24, -3)), (tF, (-2.6, 45.6, 45, 20, 1))]
def E(t):   # noon against one
    tn, to = w('s3', 'noon'), w('s3', 'one')
    fr, cam, pi, ro = ground(t, KE, lambda c, xy: (land(c, xy, 'ESP', GOLD, 1, .5), land(c, xy, 'GBR', BLUE, 1, .5))); c = surf(fr); xl, yl, _ = GR.proj(cam, *LON, pi, ro); xm, ym, _ = GR.proj(cam, *MAD, pi, ro)
    standclock(c, xl, yl, pop(t, tn - .3), t, 0, keyed(t, (tn - .3, 11.), (tn + .1, 12.)), 165, '#1c56c4', 250); label(c, 'LONDON', xl, yl + 62, 58, a=cl((t - tn) * 6), glow='#1f6bff'); kk = 1 + .14 * max(0, 1 - abs(t - to - .1) / .18); standclock(c, xm, ym, pop(t, to - .55) * kk, t, 2, keyed(t, (to - .3, 12.), (to + .1, 13.)), 185, '#d9480f', 270); label(c, 'MADRID', xm, ym + 66, 62, a=cl((t - to + .1) * 6), glow='#ff8a00')
    if t > to: ring(c, xm, ym - 270, (t - to - .08) / .7, 180, 800); label(c, '+1 HOUR', min(W - 205, xm + 385), ym - 270, 78, '#ffd83d', a=cl((t - to - .35) * 6), k=pop(t, to + .35), glow='#d9480f', rot=-.04)
    c.get_target().flush(); return fr
CIT = [MAD, (2.1, 41.5), (-.45, 39.4), (-6.0, 37.4), (-2.9, 43.1), (-8.2, 43.0), (-1.0, 41.75), (-4.5, 36.9), (-6.2, 40.2)]
KF = [(tF, (-3.6, 40.2, 60, 14, -4)), (w('s4', '1940'), (-3.8, 40.0, 76, 26, 3)), (w('s4', 'every'), (-3.1, 39.6, 72, 34, -3)), (tF2, (-3.5, 40.2, 92, 30, 2))]
def F(t):   # one night in 1940
    t9, te = w('s4', '1940'), w('s4', 'every'); fr, cam, pi, ro = ground(t, KF, lambda c, xy: land(c, xy, 'ESP', GOLD, 1, .35)); old = io((t - T0('s4') - 1.1) / .8); fr = tint(sepia(fr, .9 * old), (70, 26, 12), .20 + .22 * old); c = surf(fr); nightsky(c, old, 7, .26); x, y, _ = GR.proj(cam, -3.7, 40.2, pi, ro)
    if t < T0('s4') + 1.75: a = 1 - cl((t - T0('s4') - 1.45) * 5); label(c, '?', x, y - 40, 420, a=a, k=pop(t, w('s4', 'who')), glow='#ff1f14', rot=.08 * math.sin(t * 5))
    label(c, '1940', W / 2, H * .15, 190, a=cl((t - t9) * 6), k=pop(t, t9, .35), glow='#3a1c00')
    for i in sorted(range(len(CIT)), key=lambda i: -CIT[i][1]): X, Y, _ = GR.proj(cam, *CIT[i], pi, ro); standclock(c, X, Y, pop(t, t9 + .55 + .24 * i), t, i, 11. + .004 * (t - te), 74 if i else 100, '#5a3a18', (120 if i else 165) + 26 * max(0, 1 - abs(t - te - .1 - .05 * i) / .16), face='#fff3d6', nums=i == 0)
    c.get_target().flush(); return fr
def F2(t):   # the tower on the square: eleven, then midnight
    tm = w('s4', 'midnight'); fr = grad('#0a1030', '#3a2a52').copy(); c = surf(fr); nightsky(c, 1, 9, .6); z = keyed(t, (tF2, 1.0), (tm - .1, 1.16), (tG, 1.30)); hit = max(0, 1 - abs(t - tm - .1) / .2); c.save(); c.translate(W / 2 + 9 * hit * math.sin(t * 80), H * .42); c.scale(z, z); c.translate(-W / 2, -H * .42)
    c.arc(W * .84, H * .12, 66, 0, 6.3); c.set_source_rgba(1, .96, .82, 1); c.fill(); rn = random.Random(5); bx = -160
    while bx < W + 160: bw = rn.uniform(120, 210); bh = rn.uniform(330, 520); c.rectangle(bx, H * .86 - bh, bw + 2, bh + 900); c.set_source_rgba(.09, .09, .20, 1); c.fill(); [(c.rectangle(bx + 24 + i * 44, H * .86 - bh + 44 + j * 72, 20, 34), c.set_source_rgba(1, .8, .4, .85 if rn.random() > .55 else .12), c.fill()) for i in range(int((bw - 30) // 44)) for j in range(5)]; bx += bw
    X, Y = W / 2, H * .42; lg(c, X - 300, 0, X + 300, 0, '#e2b987', '#a87446'); c.rectangle(X - 300, Y - 290, 600, 1900); c.fill(); lg(c, X - 340, 0, X + 340, 0, '#f0cfa2', '#bd8a59'); c.rectangle(X - 345, Y - 340, 690, 56); c.fill(); c.rectangle(X - 345, Y + 300, 690, 46); lg(c, X - 340, 0, X + 340, 0, '#f0cfa2', '#bd8a59'); c.fill()
    lg(c, X - 260, 0, X + 260, 0, '#d8ab78', '#96643a'); c.move_to(X - 230, Y - 340); c.line_to(X - 150, Y - 480); c.line_to(X + 150, Y - 480); c.line_to(X + 230, Y - 340); c.close_path(); c.fill(); c.set_line_width(12); c.set_source_rgba(.25, .2, .22, 1); c.move_to(X - 90, Y - 480); c.line_to(X - 62, Y - 640); c.line_to(X + 62, Y - 640); c.line_to(X + 90, Y - 480); c.move_to(X, Y - 640); c.line_to(X, Y - 720); c.stroke(); sw = .5 * math.sin((t - tm) * 13) * math.exp(-max(0, t - tm) * 1.2) * (t > tm); c.save(); c.translate(X, Y - 636); c.rotate(sw); c.move_to(-50, 104); c.curve_to(-34, 80, -40, 26, 0, 20); c.curve_to(40, 26, 34, 80, 50, 104); c.close_path(); c.set_source_rgba(*rgb('#d8a02c')); c.fill(); c.arc(0, 110, 13, 0, 6.3); c.fill(); c.restore()
    for sx in (-1, 1): [(c.rectangle(X + sx * 160 - 42, Y + 420 + j * 230, 84, 130), c.set_source_rgba(1, .82, .45, .9), c.fill()) for j in range(3)]
    h = 11. + out5((t - tm + .02) / .3) if t > tm - .02 else 11.; g = C.RadialGradient(X, Y, 180, X, Y, 460); g.add_color_stop_rgba(0, 1, .85, .5, .35 + .5 * hit); g.add_color_stop_rgba(1, 1, .8, .4, 0); c.set_source(g); c.paint(); clock(c, X, Y, 232, h, rim='#4a3017', face='#fff3d6'); ring(c, X, Y, (t - tm - .1) / .8, 230, 1200, '#ffe0a0', 34); c.restore()
    s = '11:00' if t < tm else '12:00'; rr(c, W / 2 - 270, H * .655 - 96, 540, 192, 34); c.set_source_rgba(.05, .05, .13, .88 * cl((t - tF2 - .05) * 6)); c.fill(); label(c, s, W / 2, H * .655, 150, '#ffffff' if t < tm else '#ffd83d', k=pop(t, tF2 + .1) * (1 + .25 * hit), glow='#000000' if t < tm else '#ff5a00'); c.get_target().flush(); return tint(fr, (160, 225, 255), .30 * hit)
KG = [(tG, (-2., 41.5, 60, 30, -5)), (w('s5', 'berlin') + .15, (3.4, 45.6, 40, 26, 3)), (tHh, (3.6, 46.0, 43, 20, -1))]
def arc(c, p, q, u, t, col, bend=.30):
    if u <= 0: return p
    p, q = np.array(p), np.array(q); m = (p + q) / 2 + np.array([-abs(q[1] - p[1]) * .3, -abs(q[0] - p[0]) * bend]); P = [(1 - s) ** 2 * p + 2 * s * (1 - s) * m + s * s * q for s in np.linspace(0, u, 44)]
    for ww, al in ((30, .16), (11, 1.)): path(c, P); c.set_source_rgba(*rgb(col, al)); c.set_line_width(ww); c.set_line_cap(C.LINE_CAP_ROUND); c.set_dash([] if ww > 11 else [32, 22], -t * 110); c.stroke()
    c.set_dash([]); return P[-1]
def G(t):   # same face as Berlin
    tb = w('s5', 'berlin'); q = io((t - tb + .15) / .45); fr, cam, pi, ro = ground(t, KG, lambda c, xy: (land(c, xy, 'DEU', RED, q, .5), land(c, xy, 'ESP', GOLD, 1 - q, .45), land(c, xy, 'ESP', RED, q, .5))); fr = tint(sepia(fr, .55 * (1 - io((t - tG) / 1.2))), (70, 26, 12), .16); c = surf(fr); xm, ym, _ = GR.proj(cam, *MAD, pi, ro); xb, yb, _ = GR.proj(cam, 10.6, 51.3, pi, ro); arc(c, (xb, yb), (xm, ym), io((t - tb - .05) / .5), t, '#ffffff'); standclock(c, xm, ym, 1, t, 1, 12., 140, '#a3140c', 215); standclock(c, xb, yb, pop(t, tb - .15), t, 3, 12., 140, '#a3140c', 215); label(c, 'MADRID', xm, ym + 56, 54, glow='#7a0d06'); label(c, 'BERLIN', xb, yb + 56, 54, a=cl((t - tb) * 6), glow='#7a0d06')
    label(c, 'SAME TIME', W * .66, H * .60, 88, a=cl((t - w('s5', 'time')) * 7), k=pop(t, w('s5', 'time')), glow='#7a0d06'); c.get_target().flush(); return fr
def Hh(t):   # the clock nobody touched
    te, tn, tv, tb = w('s6', 'ended'), w('s6', 'nobody'), w('s6', 'ever'), w('s6', 'back'); fr = grad('#2c3f4d', '#16222c').copy(); c = surf(fr)
    for i in range(-1, 9): c.rectangle(i * 150 + 14 * noise1(t * .6, 1), 0, 75, H); c.set_source_rgba(1, 1, 1, .030); c.fill()
    z = keyed(t, (tHh, .94), (tI, 1.10)); q = cl((t - te + .1) / (tb + .1 - te)); yr = int(round(1945 + 81 * io(q))); X, Y = W / 2 + 8 * noise1(t, 2), H * .37; g = C.RadialGradient(X - 120, Y - 300, 60, X, Y, 900); g.add_color_stop_rgba(0, 1, .9, .7, .30); g.add_color_stop_rgba(1, 1, .9, .7, 0); c.set_source(g); c.paint(); c.save(); c.translate(X, Y); c.scale(z, z); clock(c, 0, 0, 300, 12. + 81 * 3 * io(q), rim='#7a4a22', face='#f7ecd2')
    n = out5(q); c.set_line_cap(C.LINE_CAP_ROUND)             # cobweb grows over the corner
    for cx, cy, sg in ((-215, -215, 1),):
        for i in range(6): an = .02 + i * .31; c.move_to(cx, cy); c.line_to(cx + math.cos(an) * 270 * n, cy + math.sin(an) * 270 * n); c.set_line_width(4); c.set_source_rgba(1, 1, 1, .8); c.stroke()
        for r in (70, 125, 180, 235):
            if r < 270 * n:
                for i in range(5): a1, a2 = .02 + i * .31, .02 + (i + 1) * .31; am = (a1 + a2) / 2; c.move_to(cx + math.cos(a1) * r, cy + math.sin(a1) * r); c.curve_to(cx + math.cos(am) * r * .88, cy + math.sin(am) * r * .88, cx + math.cos(am) * r * .88, cy + math.sin(am) * r * .88, cx + math.cos(a2) * r, cy + math.sin(a2) * r); c.set_line_width(3); c.set_source_rgba(1, 1, 1, .7); c.stroke()
    c.restore(); x0 = W / 2 - 2 * 150 + 8
    for i, ch in enumerate(str(yr)): bx = x0 + i * 150; rr(c, bx + 5, H * .61 + 12, 134, 190, 20); c.set_source_rgba(0, 0, 0, .35); c.fill(); rr(c, bx, H * .61, 134, 190, 20); lg(c, 0, H * .61, 0, H * .61 + 190, '#ffffff', '#d9dee8'); c.fill(); center(c, ch, bx + 67, H * .61 + 95, 138, '#1b1f2e'); c.rectangle(bx, H * .61 + 93, 134, 4); c.set_source_rgba(0, 0, 0, .22); c.fill()
    c.get_target().flush(); return fr
KI = [(tI, (-3., 41.2, 74, 32, 5)), (w('s7', 'runs'), (2.8, 43.8, 45, 28, -3)), (w('s7', 'over'), (4.9, 44.9, 41, 24, 2)), (tJ, (4.7, 45.0, 45, 18, -2))]
def I(t):   # 1,160 miles from its own clock
    tb, to = w('s7', 'berlin'), w('s7', 'over'); tm = w('s7', 'miles')
    def d(c, xy):
        a = io((t - w('s7', 'still')) / .6)
        for l0, l1, col in ((-7.5, 7.5, (.10, .42, 1)), (7.5, 22.5, (1, .22, .16))): p, q = xy([(l0, 60)])[0], xy([(l1, 28)])[0]; c.rectangle(p[0], p[1] - 900, q[0] - p[0], q[1] - p[1] + 1800); c.set_source_rgba(*col, .20 * a); c.fill()
        X = xy([(7.5, 45)])[0][0]; c.move_to(X, 0); c.line_to(X, CH); c.set_line_width(8); c.set_dash([36, 24]); c.set_source_rgba(1, 1, 1, .8 * a); c.stroke(); c.set_dash([]); land(c, xy, 'DEU', RED, a, .5); land(c, xy, 'ESP', RED, 1, .5)
    fr, cam, pi, ro = ground(t, KI, d); c = surf(fr); xm, ym, _ = GR.proj(cam, *MAD, pi, ro); xb, yb, _ = GR.proj(cam, *BER, pi, ro); u = io((t - to + .3) / 1.35); arc(c, (xm, ym), (xb, yb), u, t, '#ffd83d', .12)
    for (x, y), s_, k in (((xm, ym), 'MADRID', 1), ((xb, yb), 'BERLIN', pop(t, tb - .1))): k > 0 and (c.arc(x, y, 20 * k, 0, 6.3), c.set_source_rgba(1, 1, 1, 1), c.fill_preserve(), c.set_source_rgba(*rgb(RED)), c.set_line_width(8), c.stroke(), label(c, s_, min(W - 170, max(170, x)), y + 70, 60, k=k, glow='#7a0d06'))
    a = cl((t - w('s7', 'still') - .2) * 4); label(c, 'UK TIME', 235, H * .085, 58, '#bcd6ff', a=a, glow='#0b2f80'); label(c, 'BERLIN TIME', W - 265, H * .085, 58, '#ffc9c4', a=a, glow='#7a0d06')
    if u > 0: label(c, f'{int(round(1160 * u, -1 if u < 1 else 0)):,} miles', W * .60, H * .575, 108, '#ffd83d', a=cl(u * 8), k=1 + .12 * max(0, 1 - abs(t - tm - .1) / .2), glow='#5a2a00')
    c.get_target().flush(); return fr
def sunshape(c, x, y, R, t, a=1.):
    for i in range(16): an = i * math.pi / 8 + t * .35; c.move_to(x + math.cos(an) * R * 1.22, y + math.sin(an) * R * 1.22); c.line_to(x + math.cos(an) * R * 1.55, y + math.sin(an) * R * 1.55); c.set_line_width(R * .13); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(*rgb('#ffd34d', a)); c.stroke()
    c.arc(x, y, R, 0, 6.3); lg(c, x, y - R, x, y + R, '#ffe98a', '#ff9f1f', a); c.fill()
def J(t):   # clock on the wall against clock in the sky
    tt, ts, tq = w('s8', 'ten'), w('s8', 'sun'), w('s8', 'quarter'); fr = grad('#0d1536', '#1c2a5c').copy(); m = int(H * .455); fr[m:] = grad('#ff9a3d', '#ffd98a')[::1][int(0):H - m]; c = surf(fr); dr = 14 * noise1(t, 2); nightsky(c, .7, 3, .42)
    k1 = pop(t, tJ + .12); X, Y = W * .5 + dr, H * .235; clock(c, X - 215 * io((t - tt + .15) / .35), Y, 232 * k1, keyed(t, (tJ + .2, 6.), (tt + .05, 10.)), rim='#d9480f'); label(c, '10:00', X + 255, Y + 6, 132, '#ffffff', a=cl((t - tt) * 7), k=pop(t, tt), glow='#d9480f')
    c.rectangle(0, m - 5, W, 10); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.save(); c.rectangle(0, m + 5, W, H); c.clip(); g = C.RadialGradient(W * .30, H * .70, 40, W * .30, H * .70, 900); g.add_color_stop_rgba(0, 1, .97, .75, .9); g.add_color_stop_rgba(1, 1, .8, .4, 0); c.set_source(g); c.paint()
    cx, cy, R = W * .47, H * .725, 385; k = io((t - tJ - .1) / .7)     # the sun's own dial: noon at the top, 6 left/right
    c.arc(cx, cy, R, math.pi, math.pi + math.pi * k); c.set_line_width(7); c.set_source_rgba(1, 1, 1, .95); c.set_dash([24, 18]); c.stroke(); c.set_dash([])
    P = keyed(t, (tJ + .3, 9.), (ts - .1, 13.), (tq + .15, 19.75)); an = lambda h: math.pi * 1.5 + (h - 12.) / 8.4 * math.pi / 2; sx, sy = cx + math.cos(an(P)) * R, cy + math.sin(an(P)) * R; sunshape(c, sx, sy, 88 * pop(t, tJ + .3), t)
    c.move_to(-20, H); c.line_to(-20, H * .735); c.curve_to(W * .25, H * .695, W * .42, H * .755, W * .62, H * .725); c.curve_to(W * .8, H * .70, W * .9, H * .74, W + 20, H * .722); c.line_to(W + 20, H); c.close_path(); lg(c, 0, H * .70, 0, H * .95, '#b5531f', '#5e2312'); c.fill()
    label(c, '7:45', cx - 60, H * .625, 190, '#ffffff', a=cl((t - tq) * 7), k=pop(t, tq, .4), glow='#c2410c'); c.restore(); c.get_target().flush(); z = 1.0 + .085 * (t - tJ) / (tK - tJ); r = .012 * math.sin((t - tJ) * .9); M = cv2.getRotationMatrix2D((W * .5, H * .46), math.degrees(r), z + .02); return np.ascontiguousarray(cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
def K_(t):   # the plate goes back to where the sun is
    tl, tj, ts = w('s9', 'late'), w('s9', 'just'), w('s9', 'sun'); q = keyed(t, (tK + .1, 0.), (tl + .1, 1.)); fr = cloth(t); fr = tint(fr, (70, 20, 20), .45 * (1 - q)); c = surf(fr); vign(fr, c, .62 - .3 * q); z = keyed(t, (tK, 1.12), (tj, 1.0), (tL, .92)); X, Y, R = W / 2, H * .42, 302 * z; s = pop(t, ts - .25, .5)
    g = C.RadialGradient(X, Y, 200, X, Y, 1000); g.add_color_stop_rgba(0, 1, .85, .4, .9 * cl(s)); g.add_color_stop_rgba(1, 1, .75, .3, 0); c.set_source(g); c.paint()
    if s > 0:
        for i in range(18): an = i * math.pi / 9 + t * .3; r0, r1 = R * 1.20, R * (1.20 + .36 * s); c.move_to(X + math.cos(an) * r0, Y + math.sin(an) * r0); c.line_to(X + math.cos(an) * r1, Y + math.sin(an) * r1); c.set_line_width(40); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(*rgb('#ffc933')); c.stroke()
    o = 1 + .9 * cl(s); fork(c, X - R * 1.12 * o + (-78 * z), Y, 2.35 * z, 1 - cl(s * 1.3)); knife(c, X + R * 1.12 * o + 74 * z, Y, 2.35 * z, 1 - cl(s * 1.3)); clock(c, X, Y, R, 10. - 2.25 * q, plate=True, crack=(1 - q) if q < .98 else 0); label(c, '10:00' if q < .5 else '7:45', X, H * .665, 150, k=1 + .2 * math.sin(math.pi * q), glow='#7a0d06' if q < .5 else '#c2410c'); c.get_target().flush(); return fr
def person(c, x, y, s, t, up=0.):
    c.save(); c.translate(x, y); c.rotate(.16 + .05 * math.sin(t * 6)); c.scale(s, s); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgba(.1, .1, .16, 1); c.set_line_width(7); c.move_to(0, 0); c.line_to(0, 74); c.stroke(); c.arc(0, 0, 15, 0, 6.3); c.set_source_rgba(*rgb('#30384f')); c.fill()
    for pts, col, ww in (([(-16, 100), (-26, 40), (-6, 10)], '#ffcf9e', 15), ([(16, 100), (26, 44), (6, 12)], '#ffcf9e', 15), ([(-10, 168), (-52, 190), (-74, 160)], '#2b4fa8', 21), ([(10, 168), (-26, 204), (-58, 196)], '#234391', 21)): path(c, pts); c.set_source_rgba(*rgb(col)); c.set_line_width(ww); c.stroke()
    rr(c, -25, 92, 50, 84, 20); c.set_source_rgba(*rgb('#ff5a3c')); c.fill(); c.set_line_width(6); c.set_source_rgba(.12, .12, .2, 1); c.move_to(-20, 100); c.line_to(18, 168); c.move_to(20, 100); c.line_to(-18, 168); c.stroke(); c.arc(0, 66, 27, 0, 6.3); c.set_source_rgba(*rgb('#ffd9ae')); c.fill(); c.arc(0, 62, 29, math.pi, 6.284); c.close_path(); c.set_source_rgba(*rgb('#ffb51f')); c.fill(); c.arc(-14, 70, 3.6, 0, 6.3); c.set_source_rgba(.1, .1, .15, 1); c.fill(); c.move_to(-22, 80); c.curve_to(-16, 88, -8, 88, -4, 82); c.set_line_width(4); c.stroke(); c.restore()
def L_(t):   # the zip line that beats the clock (Spain is the east bank, so we ride right to left)
    tz, tp, tr, tm, tb, tn = w('s10', 'zip'), w('s10', 'portugal'), w('s10', 'ride'), w('s10', 'minute'), w('s11', 'before'), w('s11', 'land'); u = keyed(t, (tr - .25, 0.), (tn + .12, 1.)); 
    A_, B_ = np.array([2300., 520.]), np.array([330., 1010.]); cab = lambda s: A_ + (B_ - A_) * s + np.array([0, 190 * math.sin(math.pi * s)]); pos = cab(u * .95 + .02); z = keyed(t, (tL, .52), (tz + .6, .62), (tr - .1, .78), (tm, .80), (tn + .3, .92), (END, .98)); fx = keyed(t, (tL, 1350), (tr - .3, 2050), (tr, 2050)) if t < tr else keyed(t, (tr, 2050.), (tr + .25, pos[0] + 60 if u > 0 else 2050.)) if t < tr + .25 else pos[0] + 60 * (1 - u) - 75 * u; fy = keyed(t, (tL, 900), (tr, 760), (tn, 940), (END, 900)); fr = grad('#4db3ff', '#d8f1ff').copy(); c = surf(fr); sunshape(c, W * .93 - fx * .03, H * .225, 74, t)
    for i in range(7): x = (i * 420 - fx * .18 - t * 14) % 2600 - 500; y = H * (.09 + .055 * (i * 7 % 5)); [(c.arc(x + dx, y + dy, r, 0, 6.3), c.set_source_rgba(1, 1, 1, .92), c.fill()) for dx, dy, r in ((0, 0, 46), (56, -20, 60), (118, 2, 44), (60, 14, 48))]
    for par, y0, col, amp, fq in ((.30, 1080, '#8fc7a0', 70, .0042), (.52, 1190, '#5fa873', 60, .0060)):
        c.move_to(-10, H); [c.line_to(x, y0 - 260 + amp * math.sin((x + fx * par) * fq) + amp * .5 * math.sin((x + fx * par) * fq * 2.3 + 1)) for x in range(-10, W + 40, 24)]; c.line_to(W + 20, H); c.close_path(); c.set_source_rgba(*rgb(col)); c.fill()
    c.save(); c.translate(W / 2, H * .42); c.scale(z, z); c.translate(-fx, -fy)
    c.rectangle(-900, 1480, 5200, 4200); lg(c, 0, 1480, 0, 2300, '#2aa7d8', '#0d4f86'); c.fill()
    for i in range(26): x = -600 + i * 170 + 40 * math.sin(t * 1.2 + i); y = 1530 + (i * 53 % 5) * 74; c.move_to(x, y); c.curve_to(x + 30, y - 14, x + 60, y + 14, x + 92, y); c.set_line_width(9); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(1, 1, 1, .45); c.stroke()
    for P, c1, c2 in (([(-900, 1130), (100, 1130), (430, 1140), (560, 1230), (640, 1390), (760, 1500), (820, 5200), (-900, 5200)], '#7ed07a', '#2f7a4a'), ([(3900, 690), (2700, 690), (2160, 700), (2020, 860), (1900, 1080), (1740, 1330), (1600, 1500), (1540, 5200), (3900, 5200)], '#ffc65c', '#b5641c')): path(c, P); c.close_path(); lg(c, 0, 700, 0, 1900, c1, c2); c.fill()
    for x, y, hh in ((40, 1132, 150), (-90, 1132, 190), (2560, 692, 170), (2700, 692, 210), (180, 1134, 110)): c.arc(x, y - hh * .62, hh * .42, 0, 6.3); c.set_source_rgba(*rgb('#2f7d46')); c.fill(); c.rectangle(x - 9, y - hh * .4, 18, hh * .4); c.set_source_rgba(*rgb('#6b431f')); c.fill()
    for p, yb in ((A_, 700), (B_, 1138)): c.rectangle(p[0] - 14, p[1] - 30, 28, yb - p[1] + 40); c.set_source_rgba(*rgb('#4a3320')); c.fill(); c.move_to(p[0], p[1]); c.line_to(p[0] + (110 if p is A_ else -110), yb); c.set_line_width(14); c.stroke()
    [c.line_to(*cab(s)) for s in np.linspace(0, 1, 50)]; c.set_line_width(9); c.set_source_rgba(.12, .13, .2, 1); c.stroke(); k = pop(t, tz - .1); clock(c, 2330 + 190, 330, 175 * k, 12., rim='#d9480f'); k > .3 and label(c, 'SPAIN', 2520, 575, 96, k=k, glow='#c2410c'); kp = pop(t, max(tp - .1, 0)); mv = 11. + u / 60
    clock(c, 90, 600, 175 * kp * (1 + .14 * max(0, 1 - abs(t - tb - .1) / .2)), mv, rim='#1f8a4c'); kp > .3 and label(c, 'PORTUGAL', 90, 838, 84, k=kp, glow='#0f5a30')
    if u > .02:
        for i in range(5): p = cab(max(0, u * .95 + .02 - .016 * (i + 1))); c.move_to(p[0] + 60, p[1] + 60 + i * 26); c.line_to(p[0] + 170 + 40 * (i % 2), p[1] + 44 + i * 26); c.set_line_width(9); c.set_source_rgba(1, 1, 1, .7 * (1 - abs(2 * u - 1) ** 6)); c.stroke()
    person(c, pos[0], pos[1], 1.25, t); c.restore()
    label(c, '1 MINUTE', W / 2, H * .10, 120, a=cl((t - w('s10', 'one')) * 6) * (1 - cl((t - tn + .1) * 6)), k=pop(t, w('s10', 'one')), glow='#0b4f86'); label(c, '-59 MINUTES', W / 2, H * .10, 126, '#ffffff', a=cl((t - tb) * 7), k=pop(t, tb, .4), glow='#0f7a3a'); c.get_target().flush(); return fr
SC = [(0, A), (tB, B), (tC, Cc), (tDd, Dd), (tE1, E), (tF, F), (tF2, F2), (tG, G), (tHh, Hh), (tI, I), (tJ, J), (tK, K_), (tL, L_)]
CUTS = [Cut(tB, 'in', y=H * .47), Cut(tC, 'in', y=H * .3), Cut(tDd, 'out'), Cut(tE1, 'in', y=H * .4), Cut(tF, 'out'), Cut(tF2, 'in', y=H * .42), Cut(tG, 'out'), Cut(tHh, 'in', y=H * .4), Cut(tI, 'out'), Cut(tJ, 'in', y=H * .35), Cut(tK, 'out'), Cut(tL, 'left')]
CAP = captions.build(D['lines']); KEYW = set('ten dinner late clock wrong spain uk same noon one madrid 1940 eleven midnight berlin war nobody ever thousand sun quarter eight summer zip portugal minute before hour'.split()) - {'spain', 'same', 'one'}
def render(t, cap=True):
    fr = [f for a, f in SC if a <= t + 1e-6][-1](t)
    for k in CUTS: fr = k.apply(fr, t)
    fr = np.ascontiguousarray(fr); c = surf(fr)
    if cap:
        for a, b, s in CAP:
            if a <= t < b: caption(c, s, KEYW, y=H * .76, size=54); break
    c.get_target().flush(); return fr
if __name__ == '__main__':
    if sys.argv[1] == 'strip':
        n = int(sys.argv[3]); ts = [eval(x) for x in sys.argv[4:]]; ts += [ts[-1]] * (-len(ts) % n); cv2.imwrite(sys.argv[2], np.vstack([np.hstack([cv2.resize(render(x)[..., :3], (1980 // n, int(1980 / n * 16 / 9)), interpolation=cv2.INTER_AREA) for x in ts[i:i + n]]) for i in range(0, len(ts), n)]))
    else:
        a, b, out = eval(sys.argv[2]), eval(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', 'tmp_' + out], stdin=subprocess.PIPE); f = int(round(a * 30)); e = int(round(b * 30))
        while f < e: p.stdin.write(render(f / 30).tobytes()); f += 1
        p.stdin.close(); r = p.wait(); import os; r or os.rename('tmp_' + out, out); sys.exit(r)
