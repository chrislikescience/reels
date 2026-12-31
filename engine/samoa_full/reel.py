"""Samoa deleted a Friday. Every time is keyed to the spoken words in lines.json, so a new voice re-times the whole film."""
import sys, math, json, random, subprocess, numpy as np, cv2, cairocffi as C
import sam as S
from cine import *; from geostyle import fill, label, caption, _font, zoomblur
import captions
S.L0.append((-180, -59.5)); S.L1.append((-180, -59.5)); S.L0.insert(0, (-180, 43.5)); S.L1.insert(0, (-180, 43.5))
GR, GOLD, BLUE, RED = S.GR, S.GOLD, S.BLUE, S.RED; SAM, ASM_ = S.SAM, S.ASM_; pop, page, isle, days, RG = S.pop, S.page, S.isle, S.days, S.RG
D = json.load(open('lines.json')); LN = {l['id']: l for l in D['lines']}; END = D['dur']
def w(i, s, n=0): return [x['t0'] for x in LN[i]['words'] if x['w'].lower().strip(".,?!…").startswith(s)][n]
def T0(i): return LN[i]['t0']
def ground(t, K, draw): return S.ground(t, K, draw)
def keyed(t, *p):   # value track [(t, v)...] smooth
    if t <= p[0][0]: return p[0][1]
    for (a, x), (b, y) in zip(p, p[1:]):
        if t <= b: return x + (y - x) * io((t - a) / max(1e-6, b - a))
    return p[-1][1]
def tint(fr, col, a): return fr if a < .01 else np.ascontiguousarray(cv2.addWeighted(fr, 1 - a, np.full_like(fr, (*col, 255)), a, 0))
def sepia(fr, a):
    if a < .01: return fr
    g = cv2.cvtColor(fr[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; g = np.clip(.30 + g * 1.25, 0, 1) ** .9; o = np.stack([g * 158 + 6, g * 206 + 6, g * 238 + 6], -1); m = fr[..., :3].astype(np.float32); o = o * .84 + m * .16
    out = fr.copy(); out[..., :3] = np.clip(m * (1 - a) + o * a, 0, 255); return out
def center(c, s, x, y, z, col, a=1.): _font(c, z); e = c.text_extents(s); c.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1]); c.set_source_rgba(*rgb(col, a)); c.show_text(s); c.new_path()
def shadow_card(c, x, y, ww, h, r, col, a=1., col2=None):
    for d, al in ((26, .10), (14, .16)): S.rr(c, x - d * .4, y + d * .5, ww + d * .8, h + d * .4, r); c.set_source_rgba(0, 0, 0, al * a); c.fill()
    S.rr(c, x, y, ww, h, r); g = C.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgba(0, *rgb(col, a)); g.add_color_stop_rgba(1, *rgb(col2 or col, a)); c.set_source(g); c.fill()
def board(t, sp=1.):   # blue drafting board that keeps moving
    if S.BGP is None: S.Dd(8.75)
    k = 1.06 + .03 * noise1(t * .7, 5); ro = .03 * noise1(t, 3) * sp; ox, oy = 200 + 60 * noise1(t * .8, 2), 200 + 60 * noise1(t * .8, 6); M = np.float32([[math.cos(ro) * k, -math.sin(ro) * k, W / 2], [math.sin(ro) * k, math.cos(ro) * k, H / 2]]); M[:, 2] -= M[:, :2] @ np.array([W / 2 + ox, H / 2 + oy]); fr = np.ascontiguousarray(cv2.warpAffine(S.BGP, M, (W, H), borderMode=cv2.BORDER_REFLECT)); return fr, k, ro
# ---- scene times
tA = 0.; tB = 1.55; tC = T0('s1') - .12; tG = w('s1', 'ask') - .1; tD = T0('s2') - .1; tE = T0('s3') - .1; tF = w('s4', 'it') - .1; tW = T0('s5') + .55; tJ = T0('s7') - .1; tK = T0('s8') - .12; tL = w('s9', 'to') - .08; tM = T0('s11') - .1
def A(t):   # globe dive
    u = out5(t / tB) * .96 + .04 * t / tB; lo, la, R = -30 - 142 * u, 34 - 47 * u, 300 + 190 * u + 60 * t; fr = S.globe(lo, la, R); c = surf(fr); x, y, v = S.gxy(*SAM, lo, la, R); k = pop(t, .55)
    if v > .1 and k > 0:
        for j in range(2): p = (t * 1.5 + j * .5) % 1; c.arc(x, y, 12 + 70 * p, 0, 6.3); c.set_source_rgba(*rgb(GOLD, (1 - p) * k)); c.set_line_width(6); c.stroke()
        c.arc(x, y, 15 * k, 0, 6.3); c.set_source_rgba(*rgb(GOLD)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(4); c.stroke()
    label(c, '2011', W / 2, H * .16, 150, a=cl((t - .1) * 6), k=pop(t, .1), glow='#ff8a00'); c.get_target().flush(); return fr
def flip(c, t, tf, p1, p2, s, col1=RED, col2=RED, d=.42):
    x = cl((t - tf) / d); sc = abs(math.cos(math.pi * x)); q = p1 if x < .5 else p2; c.save(); c.scale(1 + .10 * math.sin(math.pi * x), 1); c.scale(max(.03, sc), 1); page(c, q[0], q[1], s, col1 if x < .5 else col2, sub=q[2]); c.restore()
def B(t):   # night falls on Thursday, sun comes up on Saturday
    tT, tS = w('s0', 'thursday'), w('s0', 'saturday'); tw = w('s0', 'woke')
    K = [(tB, (-172.15, -14.0, 540, 44, -8)), (tT + .3, (-172.05, -13.72, 660, 38, -2)), (tw, (-172.0, -13.6, 600, 36, 3)), (tC, (-172.1, -13.45, 700, 30, -3))]
    def d(c, xy): pass
    GR.water.amt = .062; fr, cam, pi, ro = ground(t, K, d); n = io((t - w('s0', 'sleep') + .35) / .8) * (1 - io((t - tw) / .7)); fr = tint(fr, (46, 16, 6), .66 * n); day = math.sin(math.pi * cl((t - tw) / 1.1)); fr = tint(fr, (120, 205, 255), .20 * day); c = surf(fr); x, y, _ = GR.proj(cam, -172.1, -13.72, pi, ro)
    if n > .05:
        rn = random.Random(4)
        for i in range(70): a = n * (.4 + .6 * abs(math.sin(t * 2 + i))); c.arc(rn.uniform(0, W), rn.uniform(0, H * .30), rn.uniform(1.2, 3.4), 0, 6.3); c.set_source_rgba(1, 1, .92, a); c.fill()
        mx, my_ = W * .80 - 130 * (t - tT), H * .13 + 20 * (t - tT); c.arc(mx, my_, 62, 0, 6.3); c.set_source_rgba(1, .97, .82, n); c.fill(); c.arc(mx + 27, my_ - 14, 54, 0, 6.3); c.set_source_rgba(.05, .06, .20, n); c.fill()
        for i in range(24): a = rn.random() * 6.3; r = rn.uniform(0, .22); px, py, _ = GR.proj(cam, -172.42 + math.cos(a) * r, -13.62 + math.sin(a) * r * .45, pi, ro) if i % 2 else GR.proj(cam, -171.78 + math.cos(a) * r * 1.1, -13.92 + math.sin(a) * r * .28, pi, ro); c.arc(px, py, 3.6, 0, 6.3); c.set_source_rgba(1, .82, .4, n * (.7 + .3 * math.sin(t * 5 + i))); c.fill()
    if day > 0: g = C.RadialGradient(W * .5, H * .02, 0, W * .5, H * .02, 900); g.add_color_stop_rgba(0, 1, .86, .5, .75 * day); g.add_color_stop_rgba(1, 1, .8, .4, 0); c.set_source(g); c.paint()
    k = pop(t, tT - .25)
    if k > 0:
        yb = y - 330; c.save(); c.translate(x, y); c.scale(1, .35); c.arc(0, 0, 44 * k, 0, 6.3); c.set_source_rgba(0, 0, 0, .45); c.fill(); c.restore(); c.move_to(x, y); c.line_to(x, yb + 100); c.set_line_width(10); c.set_source_rgba(1, 1, 1, .95); c.stroke()
        c.save(); c.translate(x, yb - 40 + 8 * math.sin(t * 2.4)); c.rotate(.04 * math.sin(t * 1.8)); c.scale(k, k); flip(c, t, tS - .22, ('DEC', '29', 'THURSDAY'), ('DEC', '31', 'SATURDAY'), .92, BLUE, GOLD); c.restore()
    c.get_target().flush(); return fr
PAR = S.PAR
def Cc(t):   # Friday gets stamped and ripped out
    fr, k, ro = board(t); q = t - tC; k *= 1 + .05 * q; c = surf(fr); c.translate(W / 2, H * .43); c.rotate(ro * 1.3 - .05); c.scale(1.66 * k, 1.66 * k); g = C.RadialGradient(0, 0, 60, 0, 0, 430); g.add_color_stop_rgba(0, 1, .9, .6, .35); g.add_color_stop_rgba(1, 1, .9, .6, 0); c.set_source(g); c.paint()
    ts, tr = w('s1', 'never') - .05, tG - .62; page(c, 'DEC', '31', 1, sub='SATURDAY'); s = cl((t - ts) / .3); x = cl((t - tr) / .6); e = x ** 1.7; c.save(); c.translate(6 * s * math.sin(t * 61) * (x == 0) * cl(1.3 - (t - ts)) + 320 * e, -60 * math.sin(x * math.pi) + 480 * e * e); r = 1.5 * e; page(c, 'DEC', '30', 1 + 1.9 * e, '#ff1a10' if s else RED, r, sub='FRIDAY', a=1 - cl((x - .75) * 4))
    if s: c.rotate(r - .17); label(c, 'DELETED', 0, 40, 92, '#ff3b30', k=(2.2 - 1.2 * out5(s)) * (1 + 1.9 * e), a=min(1, s * 2) * (1 - cl((x - .75) * 4)), glow='#ffffff')
    c.restore()
    if t > tr: x = (t - tr) / .8; [(c.save(), c.translate(rx * 330 * out5(x) * 1.2, -230 + ry * 90 + 620 * x * x * abs(rx) + 80 * x), c.rotate(rx * 9 * x), c.rectangle(-9, -5, 18, 10), c.set_source_rgba(1, 1, 1, cl(1.4 - x)), c.fill(), c.restore()) for rx, ry in PAR]
    c.get_target().flush(); return fr
CW_, CH_ = 132, 146
def cell(d): i = d + 3; return -3.5 * CW_ + (i % 7) * CW_, -300 + (i // 7) * CH_      # Dec 1 2011 was a Thursday, Sunday first
def month(c, hole=1., heat=0., t=0., fillk=None):
    """December 2011 as a sheet with one day missing"""
    x0, y0 = -3.5 * CW_ - 26, -300 - 210; ww, hh = 7 * CW_ + 52, 210 + 5 * CH_ + 36; shadow_card(c, x0, y0, ww, hh, 34, '#ffffff', 1., '#dfe3ee')
    c.save(); S.rr(c, x0, y0, ww, hh, 34); c.clip(); c.rectangle(x0, y0, ww, 128); c.set_source_rgba(*rgb(RED)); c.fill(); c.restore(); center(c, 'DECEMBER 2011', 0, y0 + 66, 66, '#ffffff')
    for i, s in enumerate('SMTWTFS'): center(c, s, -3.5 * CW_ + (i + .5) * CW_, y0 + 168, 38, '#8a90a0')
    for d in range(1, 32):
        x, y = cell(d)
        if d == 30:
            S.rr(c, x + 5, y + 5, CW_ - 10, CH_ - 10, 12)
            if hole > 0:
                c.set_source_rgba(.02, .03, .10, hole); c.fill(); p = .5 + .5 * math.sin(t * 6); rn = random.Random(9); pts = []
                for j in range(40): a = j / 40; side = int(a * 4); f = a * 4 - side; jx = rn.uniform(-7, 7); pts.append([(x + 5 + f * (CW_ - 10), y + 5 + jx), (x + CW_ - 5 + jx, y + 5 + f * (CH_ - 10)), (x + CW_ - 5 - f * (CW_ - 10), y + CH_ - 5 + jx), (x + 5 + jx, y + CH_ - 5 - f * (CH_ - 10))][side])
                S.path(c, pts); c.close_path(); c.set_source_rgba(.02, .03, .10, hole); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(1, .25, .2, hole * (.5 + .5 * p)); c.stroke()
            continue
        S.rr(c, x + 5, y + 5, CW_ - 10, CH_ - 10, 12); c.set_source_rgba(*rgb('#eef1f8' if d not in (29, 31) else '#ffe9b8')); c.fill(); center(c, str(d), x + CW_ / 2, y + CH_ / 2, 58, '#1b1f2e' if d in (29, 31) else '#666f86')
def G(t):   # push into the hole
    fr, k, ro = board(t); c = surf(fr); hx, hy = cell(30); hx += CW_ / 2; hy += CH_ / 2; tn, te = w('s1', 'nothing'), w('s1', 'exist'); z = keyed(t, (tG, 1.0), (w('s1', 'december'), 1.12), (tn, 2.1), (tD, 2.7)); f = keyed(t, (tG, 0.), (w('s1', 'december'), .25), (tn, 1.), (tD, 1.)); c.translate(W / 2, H * .42); c.rotate(ro * 1.5 + .05 * (1 - f) - .03 * f); c.scale(z, z); c.translate(-hx * f, -hy * f + 60 * (1 - f)); month(c, t=t)
    if t > w('s1', 'december') - .1: kk = pop(t, w('s1', 'december') - .1); c.new_path(); c.arc(hx, hy, 106, -1.2, -1.2 + 6.283 * io((t - w('s1', 'december') + .1) / .45)); c.set_source_rgba(*rgb('#ffcf1a')); c.set_line_width(10); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke()
    if t > tn - .05: label(c, '?', hx, hy, 96, '#ffffff', a=1 - cl((t - te + .25) * 6), k=pop(t, tn - .05), glow=RED)
    if t > te - .1: label(c, '404', hx, hy, 50, '#ff6b5e', k=pop(t, te - .1), glow=RED)
    c.get_target().flush(); return fr
def Dk(t):   # the island, and the delete key
    tl, td, tp = w('s2', 'samoa'), w('s2', 'deleted'), w('s2', 'purpose'); K = [(tD, (-172.3, -13.75, 900, 48, 9)), (tl + .35, (-172.1, -13.9, 640, 40, 2)), (td, (-172.08, -14.0, 560, 34, -2)), (tE, (-172.0, -14.0, 640, 30, -5))]; GR.water.amt = .062
    fr, cam, pi, ro = ground(t, K, None); x, y, _ = GR.proj(cam, *SAM, pi, ro); hit = max(0, 1 - abs(t - td - .12) / .16); c = surf(fr); label(c, 'SAMOA', x, y - 210, 96, a=cl((t - tl) * 6), k=pop(t, tl), glow='#ff8a00'); k = pop(t, w('s2', 'day') + .02)
    if k > 0:
        press = cl((t - td) / .10) * (1 - cl((t - td - .22) / .25) * .6); c.save(); c.translate(W / 2 + 6 * noise1(t * 2, 1), H * .63); c.rotate(-.05 + .03 * noise1(t, 4)); c.scale(k, k); shadow_card(c, -250, -88 + 34, 500, 190, 34, '#7d1410'); c.translate(0, 34 * press); shadow_card(c, -250, -100, 500, 180, 34, '#ff5a4d', 1., '#e3271c'); S.rr(c, -222, -86, 444, 134, 26); c.set_source_rgba(1, 1, 1, .13); c.fill(); center(c, 'DELETE', 0, -14, 88, '#ffffff'); c.restore()
        if t > td + .08:
            u = cl((t - td - .08) / .6); c.arc(W / 2, H * .63, 180 + 760 * out5(u), 0, 6.3); c.set_line_width(26 * (1 - u) + 1); c.set_source_rgba(1, .35, .28, 1 - u); c.stroke()
    c.get_target().flush(); fr = tint(fr, (60, 60, 255), .28 * hit); return fr
def wide(t, K, u, a1, a2, amt=1.6, extra=None, t1=0, t2=0, reach=1.):
    GR.water.amt = .062 * amt
    def d(c, xy):
        days(c, xy, u, t, reach)
        if extra: extra(c, xy)
        isle(c, xy, 'WSM', GOLD if u > .5 else BLUE, 1, .8); isle(c, xy, 'ASM', BLUE, 1, .8)
    return ground(t, K, d)
KE = [(tE, (-172.6, -13.9, 330, 40, 8)), (tE + 1.1, (-173.4, -12.2, 74, 36, -5)), (w('s3', 'already'), (-173.8, -13.2, 62, 28, 3)), (tF + .15, (-173.0, -13.6, 86, 20, 0)), (w('s4', 'australia') - .15, (-191.6, -28.5, 23.2, 12, 2)), (tW + .4, (-192.0, -29.2, 24.6, 7, -2))]
def arc(c, p, q, u, t, col):
    if u <= 0: return
    m = (p + q) / 2 + np.array([0, -abs(q[0] - p[0]) * .32]); P = [(1 - s) ** 2 * p + 2 * s * (1 - s) * m + s * s * q for s in np.linspace(0, u, 40)]
    for ww, al in ((26, .16), (9, 1.)): S.path(c, P); c.set_source_rgba(*rgb(col, al)); c.set_line_width(ww); c.set_dash([] if ww > 9 else [30, 18], -t * 90); c.stroke()
    c.set_dash([]); e = P[-1]; c.arc(*e, 14, 0, 6.3); c.set_source_rgba(1, 1, 1, 1); c.fill()
def E(t):   # one line, two days, wrong side, far-away partners
    ta, tn = w('s4', 'australia'), w('s4', 'new'); g1, g2 = io((t - ta + .1) / .4), io((t - tn + .1) / .4)
    def ex(c, xy):
        for code, g, col in (('AUS', g1, '#ffb51f'), ('NZL', g2, '#ff7a1f')):
            if g > 0: fill(c, lambda c: [(S.path(c, xy(r)), c.close_path()) for r in RG[code] if len(r) > 60], col, g, strength=.5)
    fr, cam, pi, ro = wide(t, KE, 0, 0, 0, extra=ex, reach=io((t - tE - .15) / .55)); c = surf(fr); xs, ys, _ = GR.proj(cam, *SAM, pi, ro); tk = w('s4', 'stuck'); a = 1 - io((t - tk + .3) / .3); t1, t2 = w('s3', 'today'), w('s3', 'tomorrow')
    x1, y1, _ = GR.proj(cam, -178.6, -17.5, pi, ro); x2, y2, _ = GR.proj(cam, -168.4, -17.5, pi, ro)
    if a > 0:
        for s, x, y, tt, col, gl, rot in (('TODAY', min(W - 190, max(W * .78, x2)), min(H * .60, y2), t1, '#ffffff', '#1f6bff', .05), ('TOMORROW', max(270, min(W * .27, x1)), min(H * .60, y1), t2, '#ffffff', '#ff8a00', -.05)): label(c, s, x, y, 74, col, a=a * cl((t - tt + .05) * 6), k=pop(t, tt - .05), glow=gl, rot=rot)
    p = (t * 1.7) % 1; c.arc(xs, ys, 26 + 60 * p, 0, 6.3); c.set_source_rgba(1, 1, 1, 1 - p); c.set_line_width(5); c.stroke(); tk = w('s4', 'stuck'); wr = cl((t - tk) * 5) * (1 - io((t - tF) / .4))
    if wr > 0: sh = 9 * math.sin(t * 55) * cl(1 - (t - tk) / .5); c.arc(xs + sh, ys, 92, 0, 6.3); c.set_source_rgba(*rgb(RED, wr)); c.set_line_width(12); c.stroke(); label(c, 'WRONG SIDE', max(280, min(W - 280, xs)), ys + 170, 84, '#ff6b5e', a=wr, k=pop(t, tk), glow='#300000')
    label(c, 'SAMOA', min(xs, W - 150), ys - 92, 54, k=1, glow='#1f6bff')
    ps = np.array([xs, ys])
    for (lo, la, s, dy), tt, col in (((-208.8, -33.9, 'SYDNEY', 74), ta, GOLD), ((-185.2, -36.9, 'AUCKLAND', 0), tn, '#ff9a4a')):
        if t > tt - .2: x, y, _ = GR.proj(cam, lo, la, pi, ro); arc(c, ps, np.array([x, y]), io((t - tt + .2) / .55), t, col); label(c, s, max(170, x + (190 if dy == 0 else 0)), y + dy, 50, a=cl((t - tt - .2) * 6), k=pop(t, tt + .2), glow='#ff8a00')
    c.get_target().flush(); return fr
WK = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN', 'MON']
def icon(c, kind, x, y, s, a=1.):
    c.new_path(); c.save(); c.translate(x, y); c.scale(s, s); c.set_line_width(7); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
    if kind == 'work': S.rr(c, -34, -18, 68, 48, 9); c.set_source_rgba(*rgb('#6b3d12', a)); c.fill(); S.rr(c, -14, -32, 28, 18, 6); c.set_source_rgba(*rgb('#6b3d12', a)); c.stroke(); c.rectangle(-34, 0, 68, 5); c.set_source_rgba(*rgb('#ffcf66', a)); c.fill(); c.rectangle(-6, -4, 12, 14); c.fill()
    elif kind == 'beach': c.arc(0, -4, 34, math.pi, 0); c.close_path(); c.set_source_rgba(*rgb('#ff5a4d', a)); c.fill(); c.move_to(-12, -4); c.curve_to(-12, -26, -6, -36, 0, -38); c.curve_to(6, -36, 12, -26, 12, -4); c.close_path(); c.set_source_rgba(1, 1, 1, a); c.fill(); c.move_to(0, -4); c.line_to(0, 34); c.set_source_rgba(1, 1, 1, a); c.stroke()
    else: c.rectangle(-26, -4, 52, 36); c.set_source_rgba(1, 1, 1, a); c.fill(); c.move_to(-34, -2); c.line_to(0, -30); c.line_to(34, -2); c.close_path(); c.set_source_rgba(*rgb('#ff8a4a', a)); c.fill(); c.move_to(0, -30); c.line_to(0, -54); c.move_to(-9, -44); c.line_to(9, -44); c.set_source_rgba(1, 1, 1, a); c.stroke(); c.rectangle(-7, 10, 14, 22); c.set_source_rgba(*rgb('#6b3d12', a)); c.fill()
    c.restore()
WBG = None
def Wk(t):
    """Sydney's side (tomorrow, turquoise, left) against Samoa's side (today, navy, right), exactly as on the map. Each row is one moment."""
    global WBG
    if WBG is None:
        g = np.zeros((H, W, 4), np.uint8); v = np.linspace(0, 1, H)[:, None]; g[..., 3] = 255
        for x0, x1, a, b in ((0, W // 2, (150, 138, 12), (190, 182, 26)), (W // 2, W, (104, 44, 16), (54, 22, 8))):
            for ch in range(3): g[:, x0:x1, ch] = a[ch] + (b[ch] - a[ch]) * v
        WBG = g
    tf, ts, tu, ty, t6, tl = w('s5', 'friday'), w('s5', 'saturday'), w('s5', 'sunday'), w('s5', 'back'), T0('s6'), w('s6', 'two'); fr = WBG.copy(); c = surf(fr)
    P, BH, BW = 152, 132, 404; f5 = io((t - tf + .35) / .4) * (1 - io((t - tu + .55) / .4)); f0 = io((t - tu + .35) / .4) * (1 - io((t - t6) / .4)); foc = 3 + 1.15 * f5 - .15 * f0; z = .955 + .13 * f5 + .06 * f0 + .012 * noise1(t * .8, 3) + .004 * (t - tW)
    off = (t * 46) % 152
    for k in range(-1, 14): c.move_to(0, k * 152 + off); c.line_to(W, k * 152 + off); c.set_source_rgba(1, 1, 1, .06); c.set_line_width(3); c.stroke()
    c.rectangle(W / 2 - 4, 0, 8, H); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.save(); c.translate(W / 2, H * .405); c.rotate(.010 * noise1(t * .7, 8)); c.scale(z, z); c.translate(0, -(foc - 3) * P)
    for x, s_ in ((-262, 'SYDNEY'), (262, 'SAMOA')):
        k = pop(t, tW + (.05 if x < 0 else .15))
        if k > 0: c.save(); c.translate(x, -3 * P - 118); c.scale(k, k); center(c, s_, 0, 0, 74, '#ffffff', 1 - .55 * max(f5, 0)); c.restore()
    for r in range(7):
        lost = r in (0, 5); act = f0 if r == 0 else f5 if r == 5 else 0; a = 1 - .68 * max(f5, f0) * (1 - act); y = (r - 3) * P; k = pop(t, tW + .08 + .055 * r)
        if k <= 0: continue
        fall = cl((t - tl - (.12 if r == 0 else 0)) / .7) if lost else 0
        if 0 < r < 5:                       # both open: linked
            q = out5((t - tW - .55 - .09 * r) / .35)
            if q > 0: c.move_to(-56 * q, y); c.line_to(56 * q, y); c.set_line_width(20); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(1, 1, 1, a); c.stroke()
        for side in (-1, 1):
            d = WK[r] if side < 0 else (['SUN'] + WK)[r]; op = d not in ('SAT', 'SUN'); hit = {(-1, 5): ts, (1, 5): tf, (1, 0): tu, (-1, 0): ty}.get((side, r)); on = pop(t, hit - .12, .3) if hit and (act > 0 or fall or t > hit) else 0; sc = k * (1 + .06 * act + .10 * max(0, 1 - abs(t - (hit or -9)) / .16))
            c.save(); c.translate(side * (262 + 560 * fall ** 2), y + 900 * fall ** 2.3); c.rotate(side * .9 * fall ** 1.4); c.scale(sc, sc)
            if op:
                S.rr(c, -BW / 2 + 7, -BH / 2 + 14, BW, BH, 22); c.set_source_rgba(.01, .05, .15, .30 * a); c.fill(); S.rr(c, -BW / 2, -BH / 2, BW, BH, 22); g = C.LinearGradient(0, -BH / 2, 0, BH / 2); c1, c2 = (('#ffffff', '#dff3f4') if side < 0 else ('#ffd35c', '#ffb41f')); g.add_color_stop_rgba(0, *rgb(c1, a)); g.add_color_stop_rgba(1, *rgb(c2, a)); c.set_source(g); c.fill()
            else: S.rr(c, -BW / 2 + 4, -BH / 2 + 4, BW - 8, BH - 8, 20); c.set_source_rgba(.01, .06, .18, .28 * a); c.fill_preserve(); c.set_line_width(6); c.set_source_rgba(1, 1, 1, a * (.45 + .55 * min(1, on))); c.stroke()
            ink = ('#0b6f7a' if side < 0 else '#5a3500') if op else '#ffffff'; sh = 74 * min(1, on); center(c, d, -sh, 2, 78, ink, a * (1 if op else .85))
            if on > 0: icon(c, 'work' if op else ('beach' if d == 'SAT' else 'church'), 118, 4, 1.45 * on, a)
            c.restore()
        if lost:
            tx = ts + .22 if r == 5 else ty + .18; kx = pop(t, tx, .35); aa = a * (1 - cl(fall * 4))
            if kx > 0 and aa > 0:
                c.save(); c.translate(0, y); c.scale(kx, kx); c.new_path(); c.arc(0, 8, 50, 0, 6.3); c.set_source_rgba(.01, .05, .15, .3 * aa); c.fill(); c.arc(0, 0, 50, 0, 6.3); c.set_source_rgba(*rgb('#ff4154', aa)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, aa); c.set_line_width(8); c.stroke(); c.set_line_width(13); c.set_line_cap(C.LINE_CAP_ROUND); c.move_to(-17, -17); c.line_to(17, 17); c.move_to(17, -17); c.line_to(-17, 17); c.stroke(); c.restore()
            if fall > 0:                    # the empty slot that is left behind
                b = cl(fall * 2 - .4); S.rr(c, -262 - BW / 2 + 6, y - BH / 2 + 6, 524 + BW - 12, BH - 12, 20); c.set_source_rgba(.75, .06, .12, .34 * b); c.fill_preserve(); c.set_dash([26, 18], -t * 60); c.set_line_width(7); c.set_source_rgba(*rgb('#ff6b78', b)); c.stroke(); c.set_dash([]); kk = pop(t, tl + .3 + (.12 if r == 0 else 0))
                if kk > 0: c.save(); c.translate(0, y); c.scale(kk, kk); center(c, 'LOST', 0, 0, 86, '#ffffff'); c.restore()
    c.restore(); c.get_target().flush(); return fr
tj = w('s7', 'moved') + .16
KJ = [(tJ, (-172.4, -13.7, 250, 34, -7)), (w('s7', 'only'), (-173.0, -13.3, 96, 30, 4)), (tj - .05, (-173.0, -13.5, 84, 26, 1)), (tK, (-172.4, -13.7, 150, 20, -3))]
def jump(t):
    x = (t - tj) / .55; return x, (0 if x < 0 else min(1.12, pop(t, tj, .6)))
def J(t):
    x, u = jump(t); fr, cam, pi, ro = wide(t, KJ, u, 0, 0); c = surf(fr); xs, ys, _ = GR.proj(cam, *SAM, pi, ro); j = 0 if x < 0 or x > 1.2 else math.sin(math.pi * min(1, x)); p = (t * 1.7) % 1; c.arc(xs, ys, 26 + 70 * p, 0, 6.3); c.set_source_rgba(1, 1, 1, 1 - p); c.set_line_width(5); c.stroke()
    if 0 <= x < 1.6: q = cl(x / 1.4); c.arc(xs, ys, 60 + 900 * out5(q), 0, 6.3); c.set_line_width(24 * (1 - q) + 1); c.set_source_rgba(1, .85, .45, 1 - q); c.stroke()
    label(c, 'SAMOA', xs, ys - 105 - 70 * j, 64, k=1 + .45 * j, glow='#ff8a00' if u > .5 else '#1f6bff'); s = 'TOMORROW' if u > .5 else 'TODAY'; label(c, s, xs, ys + 150 + 30 * j, 60, '#ffd83d' if u > .5 else '#ffffff', a=cl((t - tJ - .3) * 4), k=1 + .3 * j, glow='#ff8a00' if u > .5 else '#1f6bff'); c.get_target().flush(); return fr
t92, tj2 = w('s9', '1892'), w('s9', 'joining') + .1
KK = [(tK, (-172.2, -13.8, 210, 24, 3)), (T0('s8') + 1.1, (-172.0, -13.6, 120, 30, -4)), (t92, (-168., -11., 52, 30, 3)), (w('s9', 'traders'), (-150., 6., 24, 22, -4)), (tj2 - .1, (-170.6, -13.2, 92, 26, 3)), (tL, (-172.0, -13.8, 150, 20, -2))]
def ship(c, x, y, s, t, ph, fl=-1):
    c.save(); c.translate(x, y + 5 * math.sin(t * 3 + ph)); c.rotate(.06 * math.sin(t * 2.2 + ph)); c.scale(s * -fl, s); c.save(); c.scale(1, .25); c.arc(0, 190, 80, 0, 6.3); c.set_source_rgba(0, 0, 0, .28); c.fill(); c.restore()
    c.move_to(-78, 8); c.line_to(82, 2); c.curve_to(70, 44, 40, 48, -48, 46); c.close_path(); c.set_source_rgba(*rgb('#5b3216')); c.fill_preserve(); c.set_source_rgba(.12, .07, .03, 1); c.set_line_width(4); c.stroke()
    for mx, h, ww in ((-34, 104, 50), (24, 124, 58)):
        c.move_to(mx, 8); c.line_to(mx, -h); c.set_line_width(5); c.set_source_rgba(.2, .12, .05, 1); c.stroke()
        for b in (0, 1): yb = -h + 10 + b * h * .46; hh = h * .40; c.move_to(mx - ww / 2, yb); c.line_to(mx + ww / 2, yb); c.curve_to(mx + ww / 2 + 16, yb + hh / 2, mx + ww / 2 + 10, yb + hh, mx + ww / 2, yb + hh); c.line_to(mx - ww / 2, yb + hh); c.curve_to(mx - ww / 2 + 14, yb + hh / 2, mx - ww / 2 + 10, yb + 8, mx - ww / 2, yb); c.close_path(); c.set_source_rgba(*rgb('#fff6e0')); c.fill_preserve(); c.set_source_rgba(.35, .25, .12, 1); c.set_line_width(3); c.stroke()
    for i in range(7): c.rectangle(-112, -4 - 34 + i * 5.6, 36, 5.7); c.set_source_rgba(*rgb('#c8322b' if i % 2 == 0 else '#ffffff')); c.fill()
    c.rectangle(-94, -38, 18, 20); c.set_source_rgba(*rgb('#2b3f7c')); c.fill(); c.move_to(-76, -40); c.line_to(-76, 12); c.set_line_width(4); c.set_source_rgba(.2, .12, .05, 1); c.stroke(); c.restore()
def K_(t):   # rewind to 1892; traders sail in; the line swings the other way
    x = (t - tj2) / .55; u = 1 if x < 0 else max(-.1, 1 - pop(t, tj2, .6)); old = io((t - w('s8', 'samoa')) / .8); fr, cam, pi, ro = wide(t, KK, u, 0, 0); fr = sepia(fr, .92 * old); c = surf(fr); xs, ys, _ = GR.proj(cam, *SAM, pi, ro); tr = w('s8', 'samoa')
    if t < t92 + .15:
        q = cl((t - tr) / (t92 - tr)); yr = int(round(2011 - 119 * io(q))); a = cl((t - T0('s8') - .1) * 5) * (1 - cl((t - t92 - .02) * 8)); label(c, str(yr), W / 2, H * .20, 190, a=a, glow='#3a1c00'); r = cl((t - tr) * 6) * a
        for i in range(3): X = W / 2 - 70 + i * 62; c.move_to(X + 26, H * .285 - 32); c.line_to(X - 24, H * .285); c.line_to(X + 26, H * .285 + 32); c.close_path(); c.set_source_rgba(1, 1, 1, r * (.45 + .55 * ((t * 5 - (2 - i) * .3) % 1))); c.fill()
    else: label(c, '1892', W / 2, H * .18, 170, k=pop(t, t92 + .13, .3), glow='#3a1c00')
    ta = w('s9', 'american')
    if t > ta - .3:
        f = keyed(t, (ta - .3, 0.), (tj2 + .3, 1.)); 
        for i, (lo, la, ph) in enumerate(((-126, 31, 0), (-121, 25, 1.4), (-131, 24, 2.6))): L = lo + (-168.4 + i * .9 - lo) * f; B_ = la + (-13.0 - i * .9 + (i == 2) * 2.4 - la) * f; X, Y, sc = GR.proj(cam, L, B_, pi, ro); ship(c, X, Y, (.95 - .12 * i) * min(1.3, .75 + .008 * cam[2]), t, ph)
        X, Y, _ = GR.proj(cam, -121, 37.5, pi, ro); label(c, 'CALIFORNIA', min(W - 220, X), Y, 58, a=cl((t - ta) * 5) * (1 - io((t - tj2 + .5) / .3)), k=pop(t, ta), glow='#7a1d10')
    j = 0 if x < 0 or x > 1.2 else math.sin(math.pi * min(1, x)); label(c, 'SAMOA', xs, ys - 100 - 60 * j, 58, k=1 + .4 * j, glow='#7a3d00')
    if x > 0: q = cl(x / 1.4); c.arc(xs, ys, 60 + 800 * out5(q), 0, 6.3); c.set_line_width(20 * (1 - q) + 1); c.set_source_rgba(1, .95, .8, 1 - q); c.stroke()
    c.get_target().flush(); return fr
_q = random.Random(8); tJu = w('s10', 'fourth')
FW = [(tJu - .15 + i * .21, _q.uniform(110, W - 110), _q.uniform(180, 700) if i % 3 else _q.uniform(1150, 1300), _q.choice(['#ff4f5e', '#ffffff', '#5a9bff', GOLD])) for i in range(12)]
NIGHT = None
def night(t):
    global NIGHT
    if NIGHT is None:
        g = np.zeros((H + 300, W + 300, 4), np.uint8); v = np.linspace(0, 1, H + 300)[:, None]; g[..., 0] = 60 + 60 * v; g[..., 1] = 20 + 30 * v; g[..., 2] = 14 + 46 * v; g[..., 3] = 255; r = np.random.default_rng(3)
        for _ in range(260): cv2.circle(g, (int(r.integers(W + 300)), int(r.integers(H + 300))), int(r.integers(1, 3)), (235, 235, 245, 255), -1, cv2.LINE_AA)
        NIGHT = g
    return np.ascontiguousarray(cv2.warpAffine(NIGHT, np.float32([[1.03, 0, -150 + 50 * noise1(t * .7, 1)], [0, 1.03, -150 + 50 * noise1(t * .7, 5)]]), (W, H)))
def fire(c, t):
    c.save(); c.set_operator(C.OPERATOR_ADD); c.set_line_cap(C.LINE_CAP_ROUND)
    for i, (f0, X, Y, col) in enumerate(FW):
        q = t - f0
        if 0 < q < 1.3:
            u = q / 1.3; r = 330 * out5(u * .8); rn = random.Random(i)
            for j in range(38): an = j * 6.283 / 38 + rn.random() * .15; m = r * (.5 + .5 * (j % 2)); x, y = X + math.cos(an) * m, Y + math.sin(an) * m + 110 * u * u; c.move_to(x, y); c.line_to(x - math.cos(an) * 54 * (1 - u), y - math.sin(an) * 54 * (1 - u)); c.set_line_width(12 * (1 - u) + 2); c.set_source_rgba(*rgb(col, (1 - u) ** 1.2)); c.stroke()
    c.restore()
def L_(t):   # the same page, twice
    fr = night(t); c = surf(fr); fire(c, t); ts, tw = w('s9', 'same'), w('s9', 'twice'); z = keyed(t, (tL, 1.75), (ts, 1.95), (tw + .3, 1.42), (tM, 1.62)); c.translate(W / 2, H * .43); c.rotate(-.04 + .035 * noise1(t, 2)); c.scale(z, z); d = pop(t, tw - .06, .4); r = t > tJu - .1; top, big, sub = 'JULY', '4' if r else '?', '1892'
    if t < tL + .5 or not r: pass
    c.save(); c.translate(82 * d, -62 * d); c.rotate(.10 * d); page(c, top if r else '', big, .92, '#2b4fa8', sub=sub); c.restore(); kk = 1 + .10 * max(0, 1 - abs(t - tJu) / .18); c.save(); c.translate(-66 * d, 66 * d); c.rotate(-.07 * d); page(c, top if r else '', big, .92 * kk, RED, sub=sub); c.restore()
    if d > 0: c.save(); c.translate(150, 250); c.scale(d, d); c.new_path(); c.arc(0, 0, 74, 0, 6.3); c.set_source_rgba(*rgb('#ffcf1a')); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(8); c.stroke(); center(c, 'x2', 0, 0, 72, '#1b1f2e'); c.restore()
    c.get_target().flush(); return fr
def M(t):   # the borrowed day flies 119 years and drops into the hole
    tb, ty, tg, te = w('s11', 'borrowed'), w('s11', '119'), w('s11', 'gave'), w('s11', 'back'); go = keyed(t, (ty - .1, 0.), (w('s11', '2011') + .02, 1.)); fr, k, ro = board(t); n = night(t); a = 1 - io((t - ty) / .7)
    if a > .01: fr = np.ascontiguousarray(cv2.addWeighted(fr, 1 - a, n, a, 0))
    c = surf(fr); hx, hy = cell(30); hx += CW_ / 2; hy += CH_ / 2; z = keyed(t, (ty, 1.0), (tg, 1.35), (te + .5, 1.42), (END, 1.30)); off = (1 - out5((t - ty + .1) / .9)) * 1700; land = tg + .16
    c.save(); c.translate(W / 2, H * .42 + off); c.rotate(ro); c.scale(z, z); f = keyed(t, (ty, .55), (tg, .8), (END, .62)); c.translate(-hx * f, -hy * f + 60 * (1 - f)); month(c, hole=1 if t < land else 0, t=t)
    if t >= land:
        q = cl((t - land) / .7); g = C.RadialGradient(hx, hy, 0, hx, hy, 300); g.add_color_stop_rgba(0, 1, .85, .35, .9 * (1 - q) + .25); g.add_color_stop_rgba(1, 1, .8, .3, 0); c.set_source(g); c.arc(hx, hy, 300, 0, 6.3); c.fill(); kk = 1 + .35 * (1 - out5(q)); c.save(); c.translate(hx, hy); c.scale(kk, kk); page(c, 'JULY', '4', .285, '#2b4fa8', sub='1892'); c.restore(); c.arc(hx, hy, 80 + 420 * out5(q), 0, 6.3); c.set_line_width(14 * (1 - q) + .5); c.set_source_rgba(1, .8, .25, 1 - q); c.stroke()
    sx, sy = c.user_to_device(hx, hy); c.restore()
    if go > 0 or t < ty: # timeline of years
        al = cl((t - ty - .3) * 5) * (1 - cl((t - te) * 4)); yr = int(round(1892 + 119 * go)); label(c, str(yr), W / 2, H * .655, 140, '#ffd83d' if yr == 2011 else '#ffffff', a=al, glow='#ff8a00', k=1 + .15 * max(0, 1 - abs(t - land) / .2))
    if t < land:
        lift = pop(t, tb - .05, .5); x0, y0 = W / 2 + 40, H * .43; x = x0 + (sx - x0) * go; y = y0 + (sy - y0) * go - 330 * math.sin(math.pi * go) - 70 * lift * (1 - go); s = keyed(t, (tM, 1.30), (tb, 1.42), (ty, 1.55), (land, .285 * z))
        if go < .4: c.save(); c.translate(W / 2 - 66, H * .43 + 90 + 1500 * io(go * 2.5)); c.rotate(-.10); page(c, 'JULY', '4', 1.28, RED, sub='1892'); c.restore()
        for i in range(1, 6):
            if go > 0: c.save(); g2 = max(0, go - i * .035); xx = x0 + (sx - x0) * g2; yy = y0 + (sy - y0) * g2 - 330 * math.sin(math.pi * g2); c.translate(xx, yy); page(c, None, None, s * .96, '#2b4fa8', -6.28 * g2 * 1., sh=0, a=.10); c.restore()
        c.save(); c.translate(x, y); c.rotate(.10 * (1 - go) + 6.283 * io(go)); page(c, 'JULY', '4', s, '#2b4fa8', sub='1892'); c.restore()
    if t > te: label(c, 'PAID BACK', W / 2, H * .655, 100, '#ffd83d', a=cl((t - te) * 6), k=pop(t, te), glow='#ff8a00', rot=-.03)
    c.get_target().flush(); return fr
SC = [(0, A), (tB, B), (tC, Cc), (tG, G), (tD, Dk), (tE, E), (tW, Wk), (tJ, J), (tK, K_), (tL, L_), (tM, M)]
CUTS = [Cut(tB, 'in', y=H * .47), Cut(tC, 'in', y=H * .3), Cut(tG, 'out', y=H * .43), Cut(tD, 'in', y=H * .42), Cut(tE, 'out', y=H * .47), Cut(tW, 'in', y=H * .5), Cut(tJ, 'out'), Cut(tK, 'in', y=H * .5), Cut(tL, 'in', y=H * .48), Cut(tM, 'out', b=.45)]
CAP = captions.build(D['lines']); KEYW = set('thursday friday saturday sunday deleted lose line samoa tomorrow today wrong nothing twice fourth july borrowed back moved crazy'.split())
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
