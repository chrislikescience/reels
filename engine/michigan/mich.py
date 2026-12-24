# "Why Michigan is split in two" — storyboard as code.
import sys, math, random, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/claude/mi')
from eng import *
from geo import STATES
from shapely.geometry import Polygon, box
load_map()
# ---------------- geometry
def big(polys, n=30): return [p for p in polys if len(p[0]) > n]
MI = big(STATES['Michigan'])
LP = [p[0] for p in MI if p[0][:, 1].mean() < 45.5]
UPfull = [p[0] for p in MI if p[0][:, 1].mean() > 45.5]
up_poly = Polygon(UPfull[0]).buffer(0)
UPW = [np.array(up_poly.intersection(box(-91, 45, -85.15, 48)).exterior.coords)]
UPE = [np.array(up_poly.intersection(box(-85.15, 45, -83, 48)).exterior.coords)]
OH = [p[0] for p in big(STATES['Ohio'])]; IN = [p[0] for p in big(STATES['Indiana'])]; IL = [p[0] for p in big(STATES['Illinois'])]
WI = [p[0] for p in big(STATES['Wisconsin'])]
STRIP = [np.array([(-84.806, 41.62), (-83.47, 41.62), (-83.45, 41.733), (-84.806, 41.696)])]
FULTON = [(-87.2, 41.62), (-83.45, 41.62)]
HARRIS = [(-87.2, 41.73), (-83.45, 41.735)]   # where people expected it (map tip too far north)
TOLEDO = (-83.54, 41.66); TIP = (-87.21, 41.62)
BLUE, RED = '#3d6fb6', '#c23b30'
OHIO_CAPTION = None
def cent(rings): r = rings[0]; return float(r[:, 0].mean()), float(r[:, 1].mean())
# ---------------- helpers per scene
def mapframe(cam): fr = render_map(cam); s, c = cairo_on(fr); return fr, s, c
def maplabel(c, cam, s_, lon, lat, size=44, col='#3b2a18', a=1., italic=False, k=1.):
    x, y = S(cam, lon, lat); text(c, s_, x, y, size, col, a, fam=SERIF, italic=italic, shadow=.0, k=k)
def char_on(c, cam, name, lon, lat, h, t, t0, flip=False, bob=0., ph=0., a=1., dx=0, dy=0, rot=0.):
    k = pop(t, t0)
    if k <= 0: return
    x, y = S(cam, lon, lat); draw_sprite(c, name, x + dx, y + dy, h * k, a=a, flip=flip, bob=bob, t=t, ph=ph, rot=rot)
def rosette(c, x, y, k):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    for sgn in (-1, 1):
        c.move_to(sgn * 14, 10); c.line_to(sgn * 40, 110); c.line_to(sgn * 22, 95); c.line_to(sgn * 8, 118); c.line_to(sgn * -6, 12); c.close_path()
        c.set_source_rgba(*rgb('#2f6fc4')); c.fill()
    for i in range(16):
        a_ = i / 16 * 6.283; c.arc(math.cos(a_) * 44, math.sin(a_) * 44, 16, 0, 6.3); c.set_source_rgba(*rgb('#e8b93a')); c.fill()
    c.arc(0, 0, 44, 0, 6.3); c.set_source_rgba(*rgb('#f6d36b')); c.fill_preserve(); c.set_source_rgba(*rgb('#a2741a')); c.set_line_width(4); c.stroke()
    text(c, '2nd', 0, 2, 34, '#7a4f0c', fam=SERIF, shadow=0)
    c.restore()
def medal(c, x, y, k, label='#1'):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.move_to(-30, -120); c.line_to(-10, -20); c.line_to(10, -20); c.line_to(30, -120); c.close_path(); c.set_source_rgba(*rgb('#c23b30')); c.fill()
    g = C.RadialGradient(-20, -20, 5, 0, 0, 70); g.add_color_stop_rgba(0, *rgb('#fff2b0')[:3], 1); g.add_color_stop_rgba(1, *rgb('#d79a1e')[:3], 1)
    c.arc(0, 0, 66, 0, 6.3); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*rgb('#8a5a0a')); c.set_line_width(6); c.stroke()
    text(c, label, 0, 4, 60, '#6b3e05', fam=SERIF, shadow=0); c.restore()
def gold_star(c, x, y, k):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k); c.move_to(0, -60)
    for i in range(1, 10): r_ = 60 if i % 2 == 0 else 25; a_ = -math.pi / 2 + i * math.pi / 5; c.line_to(math.cos(a_) * r_, math.sin(a_) * r_)
    c.close_path(); c.set_source_rgba(*rgb('#f4c430')); c.fill_preserve(); c.set_source_rgba(*rgb('#8a5a0a')); c.set_line_width(5); c.stroke(); c.restore()
def red_x(c, x, y, k, size=80):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k); c.set_line_cap(C.LINE_CAP_ROUND)
    for col, w in (('#000000', 30), ('#e23b2e', 22)):
        c.set_source_rgba(*rgb(col, .35 if col == '#000000' else 1)); c.set_line_width(w)
        c.move_to(-size, -size); c.line_to(size, size); c.move_to(size, -size); c.line_to(-size, size); c.stroke()
    c.restore()
def year(c, s_, t, t0, t1, y=H * .3, size=150):
    if not (t0 <= t < t1): return
    k = 1 + .8 * (1 - eo((t - t0) / .35)) + .06 * ((t - t0) / (t1 - t0)); a = eo((t - t0) / .3) * (1 - eio((t - (t1 - .25)) / .25))
    text(c, s_, W / 2, y, size, '#ffffff', a, fam=SERIF, k=k, shadow=.8)
def shake(t, t0, amp=14, d=.35):
    if not (t0 <= t < t0 + d): return 0, 0
    f = 1 - (t - t0) / d; return math.sin(t * 90) * amp * f, math.cos(t * 77) * amp * f
def finish(fr, warm=.0, vign=.32): return grade(fr, warm=warm, vign=vign)
# ================= SCENES (each returns BGRA frame) =================
def sc_open(t):
    tw = wt('s0', 'war')
    cam = keys(t, [(0, (-86.3, 45.0, 118.)), (2.4, (-86.0, 44.9, 132.)), (5.2, (-85.6, 44.6, 140.)), (tw + .1, (-84.6, 42.6, 120.)), (7.9, (-84.5, 42.4, 126.))])
    fr, s, c = mapframe(cam)
    split = eo((t - wt('s0', 'split')) / .6)
    region(c, cam, OH, RED, a=eo((t - tw) / .4), lift=eo((t - tw) / .4))
    lp_lift, up_lift = .4 + .3 * split, .4 + .9 * split
    c.save(); c.translate(0, -26 * split); region(c, cam, UPfull, BLUE, lift=up_lift)
    if t > wt('s0', 'top'):
        g = eio((t - wt('s0', 'top')) / .4) * (1 - eio((t - 5.5) / .5)); path_rings(c, cam, UPfull); c.set_source_rgba(1, .85, .3, .9 * g); c.set_line_width(10); c.stroke()
    c.restore()
    region(c, cam, LP, BLUE, lift=lp_lift)
    x0, y0 = S(cam, -84.75, 45.75); x1, y1 = S(cam, -84.75, 45.0)
    if split > 0: arrow(c, x1, y1 + 10, x0, y0 - 30 * split + 5, a=split * (1 - eio((t - 5.0) / .4)), w=10); arrow(c, x0, y0 - 30 * split, x1, y1 + 10, a=split * (1 - eio((t - 5.0) / .4)), w=10)
    maplabel(c, cam, 'MICHIGAN', -84.6, 43.6, 58, '#ffffff', eo(t / .4))
    ux, uy = S(cam, -87.3, 46.4); rosette(c, ux, uy - 26 * split, back((t - wt('s0', 'consolation')) / .4) * (1 - eio((t - 5.6) / .3)))
    if t > tw - .1:
        maplabel(c, cam, 'OHIO', -82.7, 40.4, 56, '#ffffff', eo((t - tw) / .4))
        char_on(c, cam, 'mimil', -84.75, 42.75, 420, t, tw, bob=.6)
        char_on(c, cam, 'ohmil', -82.75, 40.75, 420, t, tw + .15, flip=True, bob=.6, ph=1)
        tx, ty = S(cam, *TOLEDO)
        for i in range(4): sparkle(c, tx + 60 * math.cos(i * 1.6 + t * 3), ty - 260 + 40 * math.sin(i * 2.1), 28, eo((t - tw - .2) / .2) * .9)
    return finish(fr)
def sc_oldmap(t):
    t0 = 7.75; lt = (t - t0) / (10.2 - t0)
    fr = render_plate('paper', zoom=1.0 + .06 * lt) if os.path.exists(f'{ROOT}/art/paper.jpg') else np.full((H, W, 4), (130, 175, 205, 255), np.uint8)
    s, c = cairo_on(fr)
    draw_sprite(c, 'oldmap', W / 2, H * .62, 820 * (1 + .05 * lt), rot=-.04 + .03 * lt, shadow=False)
    year(c, '1787', t, wt('s1', '1787'), 10.6, y=H * .2, size=170)
    k = pop(t, wt('s1', 'congress'))
    draw_sprite(c, 'congress', W * .78, H * .93, 520 * k, bob=.3, t=t)
    return finish(fr, warm=.03)
def sc_line(t):
    td, tn, ts = wt('s1', 'drew'), wt('s2', 'north'), wt('s3', 'slid')
    cam = keys(t, [(10.2, (-85.7, 42.4, 190.)), (14.4, (-85.4, 42.2, 205.)), (18.3, (-85.0, 42.0, 260.)), (20.3, (-84.4, 41.8, 520.)), (22.0, (-83.95, 41.72, 900.)), (24.9, (-83.85, 41.72, 1050.))])
    fr, s, c = mapframe(cam)
    region(c, cam, LP, BLUE, a=.9, lift=.3); region(c, cam, OH, RED, a=.9, lift=.3)
    # tip pulse
    tx, ty = S(cam, *TIP); pa = eo((t - wt('s1', 'tip')) / .3)
    if pa > 0:
        for k in range(2):
            ph = ((t * 1.4 + k * .5) % 1); c.arc(tx, ty, 14 + 50 * ph, 0, 6.3); c.set_source_rgba(1, .9, .3, pa * (1 - ph)); c.set_line_width(5); c.stroke()
        c.arc(tx, ty, 13, 0, 6.3); c.set_source_rgba(*rgb('#ffd447', pa)); c.fill()
    # where they THOUGHT the tip was (too far north)
    nn = eo((t - wt('s2', 'way')) / .7)
    shift = .11 * nn * (1 - eio((t - ts) / .9))
    line = [(lo, la + shift) for lo, la in FULTON]
    pts = Sv(cam, line); dashed_line(c, pts, eo((t - td) / 2.2), col='#d92b20', w=9, glow=True)
    if nn > 0 and t < ts + .9:
        ax, ay = S(cam, -87.21, 41.62 + .02); bx, by = S(cam, -87.21, 41.62 + .11 + .02); arrow(c, ax, ay, bx, by - 20, a=nn * (1 - eio((t - ts) / .5)), w=10)
    if t > ts:
        g = Sv(cam, HARRIS); dashed_line(c, g, 1, col='#7a3b20', w=5, a=.55 * eo((t - ts) / .4), dash=(10, 12))
        region(c, cam, STRIP, '#e8c25a', a=.75 * eo((t - ts - .3) / .5), lift=.2, hatch=True)
    char_on(c, cam, 'surveyor', -84.3, 41.5, 300, t, wt('s3', 'surveyors'), bob=.2)
    if t > wt('s3', 'toledo') - .3:
        x, y = S(cam, *TOLEDO); k = pop(t, wt('s3', 'toledo') - .3)
        c.arc(x, y, 16 * k, 0, 6.3); c.set_source_rgba(*rgb('#ffffff')); c.fill_preserve(); c.set_source_rgba(*rgb('#3b2a18')); c.set_line_width(5); c.stroke()
        text(c, 'Toledo', x + 10, y - 60, 54 * k, '#ffffff', fam=SERIF, shadow=.9)
    maplabel(c, cam, 'Lake Michigan', -87.0, 43.2, 40, '#24485a', .8 * eo((t - 11) / .4), italic=True)
    maplabel(c, cam, 'MICHIGAN', -84.6, 42.75, 50, '#ffffff', .9); maplabel(c, cam, 'OHIO', -82.9, 40.95, 50, '#ffffff', .9)
    return finish(fr)
def sc_toledo(t):
    t0 = wt('s3', 'port') - .2; lt = (t - t0) / 3
    fr = render_plate('toledo', zoom=1.02 + .08 * lt, cx=.5 + .02 * lt); s, c = cairo_on(fr)
    nametag(c, 'Toledo, 1835', W / 2, H * .16, pop(t, t0 + .3))
    return finish(fr, warm=.03)
def sc_claim(t):
    cam = keys(t, [(24.9, (-83.78, 41.72, 1250.)), (28.4, (-83.8, 41.74, 1380.)), (29.4, (-83.95, 41.95, 1600.)), (31.0, (-83.95, 41.95, 1650.)), (31.6, (-83.9, 41.72, 900.)), (34.1, (-83.88, 41.72, 860.))])
    sx, sy = shake(t, wt('s6', 'own'), 10)
    cam = (cam[0] + sx / cam[2], cam[1], cam[2])
    fr, s, c = mapframe(cam)
    region(c, cam, LP, BLUE, a=.95, lift=.3); region(c, cam, OH, RED, a=.95, lift=.3)
    region(c, cam, STRIP, '#e8c25a', a=.85, lift=.4, hatch=True)
    x, y = S(cam, *TOLEDO); c.arc(x, y, 14, 0, 6.3); c.set_source_rgba(1, 1, 1, 1); c.fill(); text(c, 'Toledo', x + 4, y - 48, 48, '#ffffff', fam=SERIF, shadow=.9)
    maplabel(c, cam, 'MICHIGAN', -84.1, 42.2, 54, '#ffffff'); maplabel(c, cam, 'OHIO', -84.1, 41.3, 54, '#ffffff')
    tl, tm = wt('s4', 'ohio'), wt('s4', 'michigan')
    char_on(c, cam, 'lucas', -83.6, 41.45, 380, t, tl, flip=True, bob=.3, a=1 - eio((t - 31.4) / .3))
    lx, ly = S(cam, -83.6, 41.45); bubble(c, "Toledo is OURS!", lx - 20, ly - 360, back((t - tl - .3) / .3) * (1 - eio((t - 28.4) / .2)), size=42)
    char_on(c, cam, 'mason', -83.95, 41.87, 380, t, tm, bob=.3, a=1 - eio((t - 31.4) / .3))
    mx, my_ = S(cam, -83.95, 41.87); bubble(c, "No.", mx + 30, my_ - 380, back((t - wt('s4', 'no') + .05) / .3) * (1 - eio((t - 28.4) / .2)), size=52)
    # age badge
    ka = back((t - wt('s5', 'twenty-three')) / .35) * (1 - eio((t - 31.2) / .3))
    if ka > 0:
        c.save(); c.translate(mx + 150, my_ - 330); c.scale(ka, ka); c.arc(0, 0, 70, 0, 6.3); c.set_source_rgba(*rgb('#f4c430')); c.fill_preserve(); c.set_source_rgba(*rgb('#8a5a0a')); c.set_line_width(6); c.stroke()
        text(c, '23', 0, -8, 62, '#5a3605', fam=SERIF, shadow=0); text(c, 'years old', 0, 34, 20, '#5a3605', shadow=0); c.restore()
    # militias march in
    tmi, toh = wt('s5', 'sent'), wt('s6', 'sent')
    for i in range(5):
        p = eo((t - tmi - i * .12) / 1.0)
        if p > 0: char_on(c, cam, 'mimil', -84.25 + i * .15, 42.3 - .42 * p, 250, t, tmi + i * .12, bob=1.0 * (p < 1), ph=i)
        q = eo((t - toh - i * .12) / 1.0)
        if q > 0: char_on(c, cam, 'ohmil', -84.2 + i * .15, 41.1 + .4 * q, 250, t, toh + i * .12, flip=True, bob=1.0 * (q < 1), ph=i + 2)
    return finish(fr)
def sc_battle(t):
    t0 = 34.05; lt = (t - t0) / 6.8; tf = wt('s7', 'fired'); tc = wt('s7', 'captured')
    sx, sy = shake(t, tf + .35, 16)
    fr = render_plate('woods', zoom=1.05 + .07 * lt, cx=.5 + sx / 4000, cy=.5 + sy / 6000); s, c = cairo_on(fr)
    nametag(c, 'Battle of Phillips Corners, 1835', W / 2, H * .14, pop(t, t0 + .5), size=38)
    gy = H * .86
    for i, x in enumerate((.17, .34, .5)):
        draw_sprite(c, 'mimil', W * x, gy + i * 8, 470, bob=.2, t=t, ph=i, rot=-.05 if tf < t < tf + 1.4 else 0)
    for i, x in enumerate((.88,)):
        jump = 60 * math.exp(-(t - tc) * 5) * abs(math.sin((t - tc) * 18)) if t > tc else 0
        draw_sprite(c, 'surveyor', W * x - (W * .18 * eo((t - tc) / .6) if False else 0), gy + 10 - jump, 480, flip=True, t=t)
    for i, x in enumerate((.17, .34, .5)):
        mx, my_ = W * x + 70, gy - 470 * .97
        for j in range(3):
            tj = tf + .35 + i * .18 + j * .5
            flash(c, mx, my_, t, tj, 70); smoke(c, mx, my_ - 10, t, tj, n=6, scale=1.1, seed=i * 7 + j)
    if t > tc: bubble(c, '!!', W * .86, gy - 520, back((t - tc) / .25), size=60)
    return finish(fr, warm=.04)
def sc_tavern(t):
    t0 = 40.75; lt = (t - t0) / 8.7; tst, tn, to = wt('s8', 'stabbed'), wt('s8', 'two'), wt('s9', 'one')
    z = keys(t, [(t0, 1.04), (tst, 1.12), (tst + .3, 1.3), (tn - .3, 1.3), (tn, 1.12), (to, 1.18), (to + .25, 1.32), (49.4, 1.34)])
    cx = keys(t, [(t0, .5), (tst, .45), (tst + .3, .4), (tn - .3, .4), (tn, .55), (to + .25, .6)])
    sx, sy = shake(t, tst + .1, 18)
    fr = render_plate('tavern', zoom=z, cx=cx + sx / 3000, cy=.5 + sy / 5000); s, c = cairo_on(fr)
    gy = H * .9
    shx = keys(t, [(t0, -300.), (t0 + .7, W * .3)]) if t < tn else keys(t, [(tn, W * .3), (tn + .5, W * .22)])
    hit = (tst < t < tst + .6)
    draw_sprite(c, 'sheriff', shx + (math.sin(t * 60) * 10 if hit else 0), gy, 560, bob=.3, t=t, rot=-.12 * hit)
    if t > tst - .1:
        kk = back((t - tst + .1) / .25) * (1 - eio((t - tn + .4) / .3))
        if kk > 0:
            draw_sprite(c, 'knife', W * .6, H * .58, 330 * kk, rot=-.6 + .2 * math.sin((t - tst) * 12), shadow=False, anchor=(.5, .5))
            for i in range(6): sparkle(c, W * .6 + 140 * math.cos(i), H * .55 + 90 * math.sin(i * 2), 30 * kk, .8 * kk)
    if t > tn - .1:
        draw_sprite(c, 'two', W * .66, gy + 10, 560 * pop(t, tn - .1), flip=True, bob=.2, t=t)
        nametag(c, 'Two Stickney', W * .66, H * .38, pop(t, tn + .1))
    if t > to - .15:
        draw_sprite(c, 'one', W * .88, gy + 20, 560 * pop(t, to - .15), flip=True, bob=.2, t=t, ph=1)
        nametag(c, 'One Stickney', W * .86, H * .3, pop(t, to + .05))
    return finish(fr, warm=.05)
def sc_office(t):
    t0 = 49.35; lt = (t - t0) / 2.5
    fr = render_plate('office', zoom=1.04 + .08 * lt); s, c = cairo_on(fr)
    draw_sprite(c, 'jackson', W * .5, H * .9, 640 * pop(t, wt('s10', 'andrew') - .2), bob=.2, t=t)
    nametag(c, 'President Andrew Jackson', W / 2, H * .17, pop(t, wt('s10', 'jackson')), size=40)
    return finish(fr, warm=.04)
def sc_votes(t):
    t0 = 51.75; cam = keys(t, [(t0, (-86.2, 42.0, 120.)), (55.1, (-86.0, 42.1, 130.))])
    fr, s, c = mapframe(cam)
    tv, tm = wt('s10', 'votes'), wt('s10', 'michigan')
    region(c, cam, OH, RED, lift=.5); region(c, cam, IN, '#d98a2b', lift=.5); region(c, cam, IL, '#7a9a3a', lift=.5)
    grey = eio((t - tm) / .4)
    region(c, cam, LP, BLUE if grey < .5 else '#8a8f98', lift=.5)
    for i, (lo, la, nm) in enumerate(((-82.7, 40.3, 'OHIO'), (-86.2, 40.0, 'INDIANA'), (-89.2, 40.2, 'ILLINOIS'))):
        char_on(c, cam, 'ballot', lo, la, 250, t, tv + i * .2)
        maplabel(c, cam, nm, lo, la - .9, 38, '#ffffff', eo((t - tv - i * .2) / .3))
    char_on(c, cam, 'ballot', -84.6, 43.6, 250, t, tm, a=1 - .6 * grey)
    x, y = S(cam, -84.6, 43.6); red_x(c, x, y - 120, back((t - tm - .25) / .3))
    maplabel(c, cam, 'MICHIGAN TERRITORY', -84.6, 42.75, 34, '#ffffff', 1)
    return finish(fr)
def sc_congress(t):
    t0 = 55.05; lt = (t - t0) / 2.3
    fr = render_plate('congresshall', zoom=1.05 + .07 * lt); s, c = cairo_on(fr)
    draw_sprite(c, 'congress', W * .5, H * .9, 640 * pop(t, t0 + .15), bob=.2, t=t)
    bubble(c, 'Deal?', W * .62, H * .45, back((t - wt('s11', 'deal')) / .3), size=54)
    return finish(fr, warm=.04)
def sc_deal(t):
    tg, tst, tf = wt('s11', 'give'), wt('s11', 'become'), wt('s11', 'frozen')
    cam = keys(t, [(57.3, (-83.95, 41.85, 620.)), (tg + .9, (-83.95, 41.8, 650.)), (tst - .1, (-84.6, 43.0, 175.)), (tf - .3, (-84.8, 43.2, 160.)), (tf + .6, (-87.2, 46.2, 150.)), (62.4, (-87.3, 46.3, 165.)), (64.2, (-87.3, 46.3, 175.))])
    fr, s, c = mapframe(cam)
    region(c, cam, OH, RED, lift=.4); region(c, cam, LP, BLUE, lift=.4); region(c, cam, UPE, BLUE, lift=.4)
    mv = eo((t - tg) / .9)
    c.save(); c.translate(0, 40 * math.sin(mv * math.pi)); region(c, cam, STRIP, RED if mv > .5 else '#e8c25a', lift=.4 + 1.2 * math.sin(mv * math.pi), hatch=mv < .5); c.restore()
    lx, ly = S(cam, -84.6, 43.3); gold_star(c, lx, ly, back((t - tst) / .35))
    if t > tst: maplabel(c, cam, 'STATE #26', -84.6, 42.7, 40, '#ffffff', eo((t - tst - .2) / .3))
    d = eo((t - tf) / .7)
    if d > 0:
        c.save(); c.translate(0, -260 * (1 - d)); region(c, cam, UPW, '#cfe3f0', a=d, lift=.6 + .8 * (1 - d)); c.restore()
        maplabel(c, cam, 'Upper Peninsula', -87.6, 46.55, 46, '#24485a', d, italic=True)
        snow(c, t, n=120, a=.9 * d, seed=3)
    if t > 62.3:
        char_on(c, cam, 'mason', -86.9, 45.85, 420, t, 62.3, bob=.2)
        mx, my_ = S(cam, -86.9, 45.85); bubble(c, 'No.', mx + 40, my_ - 420, back((t - wt('s12', 'no')) / .3), size=60)
    return finish(fr)
def sc_broke(t):
    t0 = wt('s12', 'but') - .1; lt = (t - t0) / 3.8
    fr = render_plate('paper', zoom=1.1 + .05 * lt) if os.path.exists(f'{ROOT}/art/paper.jpg') else np.full((H, W, 4), (120, 165, 195, 255), np.uint8)
    s, c = cairo_on(fr)
    tb, tm = wt('s12', 'broke'), wt('s12', 'share')
    k = pop(t, tb - .1) * (1 - .5 * eio((t - tm) / .4))
    draw_sprite(c, 'purse', W * (.5 - .2 * eio((t - tm) / .4)), H * .62, 560 * k, anchor=(.5, .5), shadow=False, rot=.05 * math.sin(t * 3))
    draw_sprite(c, 'money', W * .62, H * .7, 620 * pop(t, tm), shadow=False, anchor=(.5, .5))
    coins(c, t, tm + .2, n=36)
    return finish(fr, warm=.03)
def sc_snow(t):
    t0 = 67.6; lt = (t - t0) / 7.75; ty = wt('s13', 'yes')
    fr = render_plate('snowtown', zoom=1.04 + .1 * lt, cy=.5 + .02 * lt); s, c = cairo_on(fr)
    snow(c, t, n=90, a=.55, seed=7, speed=.6)
    year(c, 'December 1836', t, wt('s13', 'december'), 70.7, y=H * .2, size=110)
    nametag(c, 'The Frostbitten Convention', W / 2, H * .16, pop(t, wt('s13', 'frostbitten') - .2), size=40)
    shiver = math.sin(t * 40) * 3
    draw_sprite(c, 'mason', W * .38 + shiver, H * .9, 560 * pop(t, 69.0), bob=.1, t=t)
    draw_sprite(c, 'congress', W * .72 - shiver, H * .91, 540 * pop(t, 69.3), flip=True, bob=.1, t=t, ph=1)
    bubble(c, '...fine. Yes.', W * .4, H * .58, back((t - ty + .1) / .3), size=46)
    snow(c, t, n=70, a=.95, seed=8, speed=1.2)
    return finish(fr, warm=-.03)
def sc_after(t):
    t0 = 75.25; tu, te = wt('s14', 'upper'), wt('s14', 'everyone')
    cam = keys(t, [(t0, (-84.3, 41.9, 260.)), (tu - .3, (-84.2, 42.0, 240.)), (tu + .5, (-85.6, 44.2, 112.)), (81.0, (-85.6, 44.2, 122.))])
    fr, s, c = mapframe(cam)
    region(c, cam, OH, RED, lift=.4); region(c, cam, STRIP, RED, lift=.4); region(c, cam, LP, BLUE, lift=.4)
    d = eo((t - tu) / .5); region(c, cam, UPfull, BLUE, a=max(d, .0), lift=.4 + .5 * (1 - d))
    if d > 0: maplabel(c, cam, 'Upper Peninsula', -87.3, 46.4, 44, '#ffffff', d, italic=True); snow(c, t, n=60, a=.6 * d, seed=11)
    char_on(c, cam, 'lucas', -83.1, 41.25, 380 if t < tu else 260, t, wt('s14', 'ohio') + .1, flip=True, bob=1.2)
    if t > te: lx, ly = S(cam, -83.1, 41.25); bubble(c, 'We won!', lx, ly - 270, back((t - te - .3) / .3), size=46)
    char_on(c, cam, 'mason', -87.6, 46.0, 260, t, tu + .3, a=1)
    x, y = S(cam, -83.54, 41.66); text(c, 'Toledo', x + 4, y - 40, 38 if t > tu else 52, '#ffffff', fam=SERIF, shadow=.9)
    return finish(fr)
def sc_mine(t):
    t0 = 80.95; lt = (t - t0) / 3.85; tc, ti = wt('s15', 'copper'), wt('s15', 'iron')
    fr = render_plate('mine', zoom=1.04 + .09 * lt); s, c = cairo_on(fr)
    draw_sprite(c, 'miner', W * .32, H * .9, 560 * pop(t, wt('s15', 'miners') - .1), bob=.5, t=t)
    k = pop(t, tc - .05); draw_sprite(c, 'copper', W * .68, H * .88, 380 * k * (1 + .25 * eo((t - wt('s15', 'mountains')) / .4)))
    for i in range(7): sparkle(c, W * .68 + 160 * math.cos(i * 2.3 + t), H * .78 + 80 * math.sin(i * 1.7 + t * 1.3), 26 * k, .9 * k * (.5 + .5 * math.sin(t * 6 + i)))
    ox = keys(t, [(ti - .3, W + 300.), (ti + .5, W * .8)]); draw_sprite(c, 'orecart', ox, H * .97, 300 * (t > ti - .3))
    return finish(fr, warm=.02)
def sc_copper(t):
    t0 = 84.75; tb = wt('s16', 'biggest')
    cam = keys(t, [(t0, (-88.1, 46.8, 230.)), (90.4, (-87.6, 46.4, 200.))])
    fr, s, c = mapframe(cam)
    region(c, cam, UPfull, BLUE, lift=.5); region(c, cam, LP, BLUE, lift=.5); region(c, cam, WI, '#b9a77a', a=.5, lift=.2)
    kx, ky = S(cam, -88.4, 47.15)
    g = eo((t - t0) / .6); glow = C.RadialGradient(kx, ky, 0, kx, ky, 260); glow.add_color_stop_rgba(0, 1, .55, .15, .55 * g); glow.add_color_stop_rgba(1, 1, .55, .15, 0)
    c.set_source(glow); c.arc(kx, ky, 260, 0, 6.3); c.fill()
    for i, (lo, la) in enumerate(((-88.45, 47.05), (-87.9, 46.55), (-89.4, 46.55), (-88.6, 46.4))): char_on(c, cam, 'copper', lo, la, 105, t, t0 + .3 + i * .35)
    year(c, '1847 \u2013 1887', t, wt('s16', 'forty') - .05, 88.3, y=H * .2, size=110)
    x, y = S(cam, -87.2, 46.2); medal(c, x, y + 120, back((t - tb) / .35))
    if t > tb: text(c, "America's #1 copper", W / 2, H * .21, 64, '#ffffff', eo((t - tb - .2) / .3), fam=SERIF, shadow=.9)
    return finish(fr)
def sc_end(t):
    t0 = 90.35; tw_, tt = wt('s17', 'won'), wt('s17', 'michigan')
    camA = keys(t, [(t0, (-83.6, 41.5, 300.)), (END, (-83.6, 41.5, 330.))])
    camB = keys(t, [(t0, (-88.0, 46.8, 230.)), (END, (-88.0, 46.8, 255.))])
    frA, sA, cA = mapframe(camA); region(cA, camA, OH, RED, lift=.4); region(cA, camA, STRIP, RED, lift=.4)
    char_on(cA, camA, 'lucas', -83.6, 41.15, 420, t, t0, flip=True, bob=1.0)
    x, y = S(camA, -83.54, 41.66); text(cA, 'Toledo', x, y - 40, 46, '#ffffff', fam=SERIF, shadow=.9)
    text(cA, 'Won the war', W * .3, H * .2, 64, '#ffffff', eo((t - tw_) / .3), fam=SERIF)
    frB, sB, cB = mapframe(camB); region(cB, camB, UPfull, BLUE, lift=.4)
    for i, lo in enumerate((-89.3, -88.6, -87.9)): char_on(cB, camB, 'copper', lo, 46.5, 110, t, t0 + .2 + i * .2)
    char_on(cB, camB, 'mason', -87.6, 46.55, 420, t, tt - .2, bob=.8)
    text(cB, 'Won the trade', W * .7, H * .72, 64, '#ffffff', eo((t - tt - .1) / .3), fam=SERIF)
    sA.flush(); sB.flush()
    p = eo((t - (tt - .35)) / .5)
    # diagonal split: line from top x0 to bottom x1
    xs_top, xs_bot = lerp(W * 1.4, W * .72, p), lerp(W * 1.4, W * .28, p)
    yy, xx = np.mgrid[0:H, 0:W]; m = (xx > xs_top + (xs_bot - xs_top) * yy / H)
    fr = np.where(m[..., None], frB, frA)
    s, c = cairo_on(fr); c.move_to(xs_top, 0); c.line_to(xs_bot, H); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(10); c.stroke()
    return finish(fr)
# ---------------- timeline: (start, scene, transition-in)
TL = [(0.0, sc_open, None), (7.75, sc_oldmap, 'zoomin'), (10.2, sc_line, 'zoomout'), (wt('s3', 'port') - .2, sc_toledo, 'whip'),
      (24.9, sc_claim, 'whip'), (34.05, sc_battle, 'zoomin'), (40.75, sc_tavern, 'whip'), (49.35, sc_office, 'whip'),
      (51.75, sc_votes, 'zoomout'), (55.05, sc_congress, 'whip'), (57.3, sc_deal, 'whip'), (wt('s12', 'but') - .1, sc_broke, 'whip'),
      (67.6, sc_snow, 'whip'), (75.25, sc_after, 'whip'), (80.95, sc_mine, 'zoomin'), (84.75, sc_copper, 'whip'), (90.35, sc_end, 'flash')]
TD = .3
def frame_at(t):
    i = max(k for k in range(len(TL)) if TL[k][0] <= t + 1e-6)
    t0, fn, tr = TL[i]; fr = fn(t)
    if tr and i > 0 and t - t0 < TD:
        x = (t - t0) / TD; prev = TL[i - 1][1](t)
        if tr == 'whip':
            a = mblur(prev, 120 * (1 - x) + 40); b = mblur(fr, 140 * (1 - x))
            sh = int(-W * .25 * x); a = np.roll(a, sh, 1); b = np.roll(b, int(W * .25 * (1 - x)), 1)
            fr = cv2.addWeighted(a, 1 - eio(x), b, eio(x), 0)
        elif tr in ('zoomin', 'zoomout'):
            zf = 1 + 1.2 * x if tr == 'zoomin' else 1 - .3 * x
            Mz = cv2.getRotationMatrix2D((W / 2, H / 2), 0, zf); a = cv2.warpAffine(prev, Mz, (W, H), borderMode=cv2.BORDER_REFLECT)
            zb = 1.35 - .35 * eo(x) if tr == 'zoomin' else .8 + .2 * eo(x)
            Mb = cv2.getRotationMatrix2D((W / 2, H / 2), 0, zb); b = cv2.warpAffine(fr, Mb, (W, H), borderMode=cv2.BORDER_REFLECT)
            fr = cv2.addWeighted(a, 1 - eio(x), b, eio(x), 0)
        elif tr == 'flash':
            fr = cv2.addWeighted(fr, 1, np.full_like(fr, 255), .6 * (1 - x), 0)
    return fr
# ---------------- captions (small white, lower third)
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
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        f = int(round(a * 30))
        while f / 30 < b:
            p.stdin.write(render(f / 30).tobytes()); f += 1
        p.stdin.close(); p.wait()
