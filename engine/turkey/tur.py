# "Is Turkey in Europe or Asia?" — storyboard as code (template: engine/austria/aut.py)
import sys, math, json, subprocess, os, numpy as np, cv2, soundfile as sf
sys.path.insert(0, '/home/claude/tur')
from eng import *
from shapely.geometry import Polygon
from shapely.ops import unary_union
load_map()
R = json.load(open(f'{ROOT}/map_wide_rings.json'))
def big(code, minA=.01): return [np.asarray(r) for r in R.get(code, []) if Polygon(r).area > minA]
TURall = [np.asarray(r) for r in R['TUR']]
ANAT = [r for r in TURall if r[:, 0].mean() > 29.3 or r[:, 1].mean() < 40.3]
THRACE = [r for r in TURall if r[:, 0].mean() <= 29.3 and r[:, 1].mean() >= 40.3]
GRC, BGR = big('GRC'), big('BGR')
EUROPE_N = [big(k) for k in ('GRC', 'BGR', 'MKD', 'ALB', 'SRB', 'ROU', 'KOS', 'MNE', 'BIH')]
TURKEY, GREECE, BULG, EUBLUE, ASIAY = '#d1453b', '#3d7cc9', '#c9b37a', '#2f5fa8', '#e0b84a'
C_ANAT = (34.0, 39.0); C_GRC = (22.3, 39.9); C_THR = (27.0, 41.25); IST = (28.98, 41.03); ANK = (32.85, 39.93)
BOSPH = [(29.20, 41.34), (29.1111, 41.2298), (29.0833, 41.1838), (29.0667, 41.1294), (29.0444, 41.0708), (29.0056, 41.0289), (29.0111, 40.9954), (28.95, 40.93)]
STRAIT = [(29.6, 41.9), (29.20, 41.34)] + BOSPH[1:] + [(28.5, 40.80), (27.8, 40.66), (27.2, 40.57), (26.72, 40.42), (26.45, 40.22), (26.19, 40.02), (25.6, 39.75)]
# ---------- voice envelope for talking mouths
VO, SR = sf.read(f'{ROOT}/vo.wav', dtype='float32'); ENV = np.sqrt(np.convolve(VO ** 2, np.ones(1200) / 1200, 'same'))
def talking(t, who):
    for L in D['lines']:
        if L['who'] == who and L['t0'] <= t <= L['t1']:
            return min(1., ENV[min(len(ENV) - 1, int(t * SR))] * 9)
    return 0.
def face(c, x, y, s, mood='neutral', talk=0., k=1., look=0.):
    if k <= .01: return
    c.save(); c.translate(x, y); c.scale(s * k, s * k)
    for sx in (-1, 1):
        c.save(); c.translate(sx * 34, 0)
        c.arc(0, 0, 22, 0, 6.3); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(.12, .1, .1, 1); c.set_line_width(4); c.stroke()
        c.arc(look * 8 + sx * 1, 3, 10, 0, 6.3); c.set_source_rgba(.1, .08, .08, 1); c.fill(); c.restore()
        c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(8); c.set_source_rgba(.12, .1, .1, 1)
        if mood == 'angry': c.move_to(sx * 54, -40); c.line_to(sx * 16, -26)
        elif mood == 'smug': c.move_to(sx * 54, -34 if sx < 0 else -44); c.line_to(sx * 16, -34 if sx < 0 else -30)
        elif mood == 'shock': c.move_to(sx * 52, -48); c.line_to(sx * 16, -46)
        elif mood == 'sad': c.move_to(sx * 54, -26); c.line_to(sx * 16, -40)
        else: c.move_to(sx * 52, -38); c.line_to(sx * 16, -38)
        c.stroke()
    c.set_source_rgba(.12, .1, .1, 1); c.set_line_width(7)
    if talk > .05 or mood == 'shock':
        o = 6 + 22 * talk if mood != 'shock' else 26
        c.save(); c.translate(0, 52); c.scale(1, o / 18); c.arc(0, 0, 16, 0, 6.3); c.restore(); c.set_source_rgba(.25, .05, .05, 1); c.fill_preserve(); c.set_source_rgba(.12, .1, .1, 1); c.set_line_width(5); c.stroke()
    elif mood == 'smug': c.move_to(-26, 48); c.curve_to(-8, 64, 14, 60, 30, 40); c.stroke()
    elif mood in ('angry', 'sad'): c.move_to(-24, 62); c.curve_to(-8, 46, 8, 46, 24, 62); c.stroke()
    else: c.move_to(-24, 50); c.curve_to(-8, 62, 8, 62, 24, 50); c.stroke()
    c.restore()
def face_on(c, cam, lon, lat, size, t, t0, mood, who=None, look=0.):
    x, y = S(cam, lon, lat); face(c, x, y, size, mood, talking(t, who) if who else 0., pop(t, t0), look)
def stamp(c, s_, x, y, k, col='#d0392b', rot=-.18, size=90):
    if k <= 0: return
    font(c, SERIF, size); _, _, tw, th, _ = ext(c, s_)
    c.save(); c.translate(x, y); c.rotate(rot); sc = 1 + 1.2 * (1 - k); c.scale(sc, sc)
    rrect(c, -tw / 2 - 30, -size * .8, tw + 60, size * 1.5, 14); c.set_source_rgba(*rgb(col, .95 * min(1, k * 1.5))); c.set_line_width(10); c.stroke()
    c.restore(); text(c, s_, x, y + 4, size, col, min(1, k * 1.5), fam=SERIF, k=1 + 1.2 * (1 - k), rot=rot, shadow=0)
def borders(c, cam, a=.35):
    if a <= 0: return
    c.save(); c.set_source_rgba(.25, .18, .1, a); c.set_line_width(2); c.set_dash([8, 6])
    for code in ('GRC', 'BGR', 'TUR', 'GEO', 'ARM', 'IRN', 'IRQ', 'SYR', 'MKD', 'ROU', 'SRB', 'ALB', 'AZE'):
        path_rings(c, cam, big(code, .05))
    c.stroke(); c.restore()
def label(c, cam, s_, lon, lat, size, a, col='#ffffff'):
    x, y = S(cam, lon, lat); text(c, s_, x, y, size, col, a, fam=SERIF, shadow=.9)
def pin(c, x, y, t, k, col='#d0392b'):
    if k <= 0: return
    pr = (t * 1.4) % 1; c.arc(x, y, (12 + 50 * pr) * k, 0, 6.3); c.set_source_rgba(*rgb(col, (1 - pr) * k)); c.set_line_width(6); c.stroke()
    c.arc(x, y, 13 * k, 0, 6.3); c.set_source_rgba(*rgb(col)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(4); c.stroke()
def capstar(c, x, y, s, k):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s * k, s * k)
    for i in range(10):
        r = 40 if i % 2 == 0 else 17; a = -math.pi / 2 + i * math.pi / 5
        (c.move_to if i == 0 else c.line_to)(r * math.cos(a), r * math.sin(a))
    c.close_path(); c.set_source_rgba(*rgb('#f2c230')); c.fill_preserve(); c.set_source_rgba(*rgb('#7a5a10')); c.set_line_width(4); c.stroke(); c.restore()
def ball(c, x, y, r, rot=0.):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.arc(0, 0, r, 0, 6.3); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(.1, .1, .1, 1); c.set_line_width(4); c.stroke()
    for i in range(5):
        a = i * 2 * math.pi / 5; c.arc(math.cos(a) * r * .62, math.sin(a) * r * .62, r * .2, 0, 6.3); c.fill()
    c.arc(0, 0, r * .24, 0, 6.3); c.fill(); c.restore()
def strait_line(c, cam, prog, a=1., w=8):
    pts = Sv(cam, STRAIT); dashed_line(c, pts, prog, col='#ffd54a', w=w, dash=(24, 14), a=a, glow=True)
# ---------- globe & satellite (as in the Austria reel)
EQ = cv2.imread(f'{ROOT}/world_eq.jpg'); EQ = cv2.cvtColor(EQ, cv2.COLOR_BGR2BGRA); EQH, EQW = EQ.shape[:2]
SAT = cv2.cvtColor(cv2.imread(f'{ROOT}/map_sat.png'), cv2.COLOR_BGR2BGRA); SATBOX = (-35., 62., 20., 70., 60.)
SATP = [SAT]
for i in range(2): SATP.append(cv2.pyrDown(SATP[-1]))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def render_globe(lon0, lat0, Rpx, cy=H * .5):
    x = (XX - W / 2) / Rpx; y = -(YY - cy) / Rpx; r2 = x * x + y * y; inside = r2 <= 1
    z = np.sqrt(np.clip(1 - r2, 0, 1)); la0 = math.radians(lat0)
    lat = np.arcsin(np.clip(y * math.cos(la0) + z * math.sin(la0), -1, 1))
    lon = math.radians(lon0) + np.arctan2(x, z * math.cos(la0) - y * math.sin(la0))
    mx = ((np.degrees(lon) + 180) % 360) / 360 * EQW; my_ = (90 - np.degrees(lat)) / 180 * EQH
    g = cv2.remap(EQ, mx.astype(np.float32), my_.astype(np.float32), cv2.INTER_LINEAR)
    shade = (.55 + .45 * z)[..., None]; g = (g * shade).astype(np.uint8)
    bg = np.zeros((H, W, 4), np.uint8); bg[..., 0] = 34; bg[..., 1] = 14; bg[..., 2] = 8; bg[..., 3] = 255
    rr = np.sqrt(r2); glow = np.clip(1 - (rr - 1) / .08, 0, 1) * (rr > 1)
    bg[..., 0] = np.clip(bg[..., 0] + glow * 200, 0, 255); bg[..., 1] = np.clip(bg[..., 1] + glow * 120, 0, 255); bg[..., 2] = np.clip(bg[..., 2] + glow * 60, 0, 255)
    out = np.where(inside[..., None], g, bg); out[..., 3] = 255
    return np.ascontiguousarray(out)
def globe_xy(lon, lat, lon0, lat0, Rpx, cy=H * .5):
    la, lo, la0 = math.radians(lat), math.radians(lon - lon0), math.radians(lat0)
    x = math.cos(la) * math.sin(lo); y = math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo)
    return W / 2 + x * Rpx, cy - y * Rpx
def render_sat(cam):
    clon, clat, z = cam; a0, a1, b0, b1, ppd = SATBOX; s = z / ppd; lv = 0
    while s < .55 and lv < 2: s *= 2; lv += 1
    M = np.float32([[s, 0, W / 2 - (clon - a0) * z], [0, s, H / 2 - (my(b1) - my(clat)) * z]])
    return cv2.warpAffine(SATP[lv], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def ckeys(t, K):
    if t <= K[0][0]: return K[0][1]
    for (t0, v0), (t1, v1) in zip(K, K[1:]):
        if t <= t1:
            x = eio((t - t0) / max(1e-6, t1 - t0)); z = math.exp(lerp(math.log(v0[2]), math.log(v1[2]), x))
            w = (1 / z - 1 / v0[2]) / ((1 / v1[2] - 1 / v0[2]) or 1e-9) if abs(v1[2] - v0[2]) > 1 else x
            return (lerp(v0[0], v1[0], w), lerp(v0[1], v1[1], w), z)
    return K[-1][1]
def mapframe(cam):
    fr = render_map(cam); s, c = cairo_on(fr); return fr, s, c
def finish(fr, warm=0., vign=.3): return grade(fr, warm=warm, vign=vign)
def char_at(c, cam, name, lon, lat, h, t, t0, flip=False, bob=0., ph=0., dx=0.):
    k = pop(t, t0)
    if k <= 0: return None
    x, y = S(cam, lon, lat); draw_sprite(c, name, x + dx, y, h * k, flip=flip, bob=bob, t=t, ph=ph); return x + dx, y
def speech(c, s_, x, y, t, t0, t1, tail=(-.3, 1), size=46):
    if t0 <= t < t1 + .25: bubble(c, s_, x, y, pop(t, t0, .25) * (1 - eio((t - t1) / .25)), size=size, tail=tail)
def turkey(c, cam, a=1., lift=.6, thr_col=None, an_col=None):
    region(c, cam, ANAT, an_col or TURKEY, a=a, lift=lift); region(c, cam, THRACE, thr_col or TURKEY, a=a, lift=lift)
# ================= SCENES =================
T_S1, T_S4, T_S5, T_S7, T_S8 = lt0('s1'), lt0('s4'), lt0('s5'), lt0('s7'), lt0('s8')
def sc_open(t):  # globe dive -> satellite -> parchment; Turkey with a face; Europe / Asia labels; 97%
    T1 = 1.3; te, ta, t97 = wt('s0', 'europe'), wt('s0', 'asia'), wt('s0', 'ninety-seven')
    if t < T1:
        x = ei(t / T1) * .85 + .15 * (t / T1)
        lon0, lat0, Rp = lerp(14, 32, eio(t / T1)), lerp(22, 39.5, eio(t / T1)), math.exp(lerp(math.log(1000), math.log(2400), x))
        fr = render_globe(lon0, lat0, Rp); s, c = cairo_on(fr)
        gx, gy = globe_xy(*C_ANAT, lon0, lat0, Rp); pin(c, gx, gy, t, 1.)
        text(c, 'TURKEY', gx, gy - 70, 60, '#ffffff', eo((t - .1) / .3), fam=SERIF, shadow=.9)
        return finish(fr, vign=.2)
    z0 = 2400 * math.pi / 180
    cam = ckeys(t, [(T1, (32.0, 39.5, z0)), (3.0, (31.0, 39.6, 44.)), (T_S1 + .1, (30.6, 39.9, 47.))])
    sat = render_sat(cam); par = render_map(cam); f = eio((cam[2] - 34) / 9)
    fr = cv2.addWeighted(sat, 1 - f, par, f, 0); s, c = cairo_on(fr)
    borders(c, cam, .3 * f)
    turkey(c, cam)
    region(c, cam, GRC, GREECE, a=f, lift=.4 * f)
    face_on(c, cam, *C_ANAT, 1.5, t, 1.45, 'neutral' if t < t97 else 'smug', look=-.5 if t < ta else 0)
    if t > te - .1:
        k = eo((t - te) / .3); label(c, cam, 'EUROPE', 23.6, 43.6, 74, k, '#cfe2ff')
    if t > ta - .1:
        k = eo((t - ta) / .3); label(c, cam, 'ASIA', 39.5, 41.9, 74, k, '#fff1c4')
    if t > t97 - .1:
        p = eo((t - t97 + .1) / .7); n = int(round(97 * p)); xa, ya = S(cam, 34.0, 37.4)
        text(c, f'{n}%', xa, ya, 120, '#ffffff', eo((t - t97) / .2), fam=SERIF, stroke='#7a1d14', sw=10, shadow=.9)
    return finish(fr)
def sc_thrace(t):  # East Thrace is in Europe; Greece "That doesn't count." / Turkey "It has Istanbul."
    tth, teu = wt('s1', 'thrace'), wt('s1', 'europe')
    cam = ckeys(t, [(T_S1, (30.6, 39.9, 47.)), (tth, (26.0, 40.5, 78.)), (T_S4, (26.3, 40.6, 84.))])
    fr, s, c = mapframe(cam); borders(c, cam, .3)
    region(c, cam, GRC, GREECE, lift=.5); region(c, cam, BGR, BULG, a=.55, lift=.2)
    blue = eio((t - teu) / .4)
    region(c, cam, ANAT, TURKEY, lift=.6)
    lift = .6 + .9 * eo((t - tth) / .4) * (1 - .4 * blue)
    region(c, cam, THRACE, TURKEY, a=1 - blue * .999, lift=lift); region(c, cam, THRACE, EUBLUE, a=blue, lift=lift, outline='#ffd54a', ow=5)
    if t > tth - .1:
        k = eo((t - tth) / .3); label(c, cam, 'EAST THRACE', 27.1, 42.35, 54, k)
        xs, ys = S(cam, 27.5, 40.95); stamp(c, '3%', xs, ys, eo((t - tth - .4) / .25), col='#ffffff', size=70, rot=-.1)
    if t > teu - .1: label(c, cam, 'EUROPE', 23.4, 42.9, 60, eo((t - teu) / .3), '#cfe2ff')
    face_on(c, cam, 22.2, 39.8, .62, t, lt0('s2') - .5, 'smug' if t < lt0('s3') else 'angry', 'GRE', look=.7)
    face_on(c, cam, 30.6, 39.6, .7, t, T_S1 + .2, 'neutral' if t < lt0('s3') else 'smug', 'TUR', look=-.7)
    xg, yg = S(cam, 22.2, 39.8); xt, yt = S(cam, 30.6, 39.6)
    speech(c, "That doesn't count.", xg + 30, yg - 70, t, lt0('s2'), lt1('s2') + .15, tail=(-.4, 1))
    speech(c, 'It has Istanbul.', xt - 10, yt - 75, t, lt0('s3'), lt1('s3') + .2, tail=(.4, 1))
    return finish(fr)
def sc_line(t):  # the line between continents -> crash zoom into Istanbul, Europe | Asia, commuter crosses
    tl, tist, tbo, tco, tmo = wt('s4', 'line'), wt('s4', 'istanbul'), wt('s4', 'bosphorus'), wt('s4', 'commute'), wt('s4', 'morning')
    cam = ckeys(t, [(T_S4, (26.8, 40.7, 88.)), (tl + .2, (27.6, 40.75, 120.)), (tist - .25, (28.4, 40.95, 230.)), (tist + .35, (29.03, 41.07, 2600.)), (tco, (29.035, 41.07, 2900.)), (T_S5, (29.03, 41.065, 3000.))])
    fr, s, c = mapframe(cam); borders(c, cam, .3 * (cam[2] < 300))
    if cam[2] < 600: region(c, cam, GRC, GREECE, lift=.5); region(c, cam, BGR, BULG, a=.55, lift=.2)
    turkey(c, cam, a=1, lift=.6, thr_col=EUBLUE, an_col=TURKEY)
    strait_line(c, cam, eio((t - tl + .1) / 1.1), w=8 if cam[2] < 600 else 14)
    if cam[2] > 900:
        k = eo((t - tist - .2) / .3)
        x, y = S(cam, 28.93, 41.17); text(c, 'EUROPE', x, y, 80, '#cfe2ff', k, fam=SERIF, shadow=.9)
        x, y = S(cam, 29.15, 41.12); text(c, 'ASIA', x, y, 80, '#fff1c4', k, fam=SERIF, shadow=.9)
        x, y = S(cam, 29.05, 41.0); nametag(c, 'Istanbul', x, y, pop(t, tist + .15))
        if t > tbo - .1: x, y = S(cam, 29.075, 41.2); text(c, 'Bosphorus', x + 40, y, 46, '#ffffff', eo((t - tbo) / .3), fam=SERIF, italic=True, shadow=.9, rot=-1.0)
    if t > tco - .4:  # bridge + commuter crossing from Asia to Europe at sunrise
        k = eo((t - tco + .4) / .3)
        x0, y0 = S(cam, 29.07, 41.06); x1, y1 = S(cam, 28.99, 41.06)
        c.set_source_rgba(*rgb('#8a3b2a', k)); c.set_line_width(16); c.move_to(x0 + 40, y0); c.line_to(x1 - 40, y1); c.stroke()
        for xx in (lerp(x0, x1, .3), lerp(x0, x1, .7)):
            c.move_to(xx, y0); c.line_to(xx, y0 - 70); c.set_line_width(8); c.stroke()
        c.move_to(x0 + 40, y0); c.curve_to(lerp(x0, x1, .3), y0 - 75, lerp(x0, x1, .7), y0 - 75, x1 - 40, y1); c.set_line_width(4); c.stroke()
        walk = eio((t - tco) / (T_S5 - tco - .2)); cx = lerp(x0 + 30, x1 - 10, walk)
        draw_sprite(c, 'g_turk', cx, y0 - 4, 260 * k, flip=True, bob=.8, t=t)
        if t > tmo - .2:  # sunrise
            ks = eo((t - tmo + .2) / .6); xs_, ys_ = W * .82, H * .2 + 60 * (1 - ks)
            for i in range(12):
                a = i * math.pi / 6 + t * .4; c.move_to(xs_ + 70 * math.cos(a), ys_ + 70 * math.sin(a)); c.line_to(xs_ + 100 * math.cos(a), ys_ + 100 * math.sin(a))
            c.set_source_rgba(*rgb('#ffb43a', ks)); c.set_line_width(8); c.stroke()
            c.arc(xs_, ys_, 55, 0, 6.3); c.set_source_rgba(*rgb('#ffc94a', ks)); c.fill()
    return finish(fr)
def sc_ankara(t):  # But the capital, Ankara? Asia.  Greece: "Told you."
    tan, tas = wt('s5', 'ankara'), wt('s5', 'asia')
    cam = ckeys(t, [(T_S5, (30.5, 40.1, 70.)), (tan, (31.3, 40.0, 64.)), (T_S7, (30.6, 40.1, 60.))])
    fr, s, c = mapframe(cam); borders(c, cam, .3)
    region(c, cam, GRC, GREECE, lift=.5); region(c, cam, BGR, BULG, a=.55, lift=.2)
    ya = eio((t - tas) / .35)
    region(c, cam, THRACE, EUBLUE, lift=.6)
    region(c, cam, ANAT, TURKEY, a=1 - ya * .999, lift=.6 + .5 * ya); region(c, cam, ANAT, ASIAY, a=ya, lift=1.1 * ya + .6 * (1 - ya), outline='#7a5a10')
    x, y = S(cam, *ANK); pin(c, x, y, t, pop(t, tan - .1)); capstar(c, x, y - 70, 1., pop(t, tan))
    if t > tan: nametag(c, 'Ankara', x, y + 60, pop(t, tan + .1))
    if t > tas - .1: label(c, cam, 'ASIA', 35.5, 38.0, 110, eo((t - tas) / .3), '#5a3a08')
    p = char_at(c, cam, 'g_greek', 26.3, 39.2, 300, t, lt0('s6') - .45, bob=.3)
    if p: speech(c, 'Told you.', p[0] + 20, p[1] - 300, t, lt0('s6'), lt1('s6') + .3, tail=(-.25, 1))
    return finish(fr)
def sc_football(t):  # Turkey plays football in Europe since 1962
    tfb, teu, t62 = wt('s7', 'football'), wt('s7', 'europe'), wt('s7', '1962')
    cam = ckeys(t, [(T_S7, (30.6, 40.1, 60.)), (teu, (27.5, 41.6, 44.)), (T_S8, (27.4, 41.6, 46.))])
    fr, s, c = mapframe(cam); borders(c, cam, .3)
    blue = eo((t - teu) / .5)
    for rr in EUROPE_N: region(c, cam, rr, EUBLUE, a=.25 + .75 * blue, lift=.3 + .4 * blue)
    region(c, cam, THRACE, EUBLUE, lift=.6); region(c, cam, ANAT, ASIAY, lift=.6, outline='#7a5a10')
    if t > teu: label(c, cam, 'EUROPE', 22.5, 44.3, 70, eo((t - teu) / .3), '#ffffff')
    pf = char_at(c, cam, 'g_fan', 30.6, 39.6, 330, t, tfb - .35, bob=.4)
    if pf and t > tfb - .1:  # ball flies from the fan into Europe
        p = eio((t - tfb + .1) / 1.0); x0, y0 = pf[0] - 90, pf[1] - 40; x1, y1 = S(cam, 23.5, 42.6)
        bx, by = lerp(x0, x1, p), lerp(y0, y1, p) - math.sin(p * math.pi) * 320
        ball(c, bx, by, 34, rot=t * 8)
    if t > t62 - .1:
        k = eo((t - t62 + .1) / .3); stamp(c, 'SINCE 1962', W / 2, H * .17, k, col='#ffffff', size=80, rot=-.06)
    return finish(fr)
def sc_end(t):  # humans bicker; verdict: Asian by map, European by football. Agree?
    tv, tas, teu, tag = lt0('s10'), wt('s10', 'asian'), wt('s10', 'european'), wt('s10', 'agree')
    cam = ckeys(t, [(T_S8, (27.0, 40.9, 50.)), (tv, (26.6, 40.6, 53.)), (END, (26.9, 40.3, 47.))])
    fr, s, c = mapframe(cam); borders(c, cam, .3)
    region(c, cam, GRC, GREECE, lift=.5); region(c, cam, BGR, BULG, a=.55, lift=.2)
    ka = eo((t - tas) / .35); ke = eo((t - teu) / .35)
    region(c, cam, ANAT, TURKEY, a=1 - ka * .999, lift=.6); region(c, cam, ANAT, ASIAY, a=ka, lift=.6 + .5 * ka, outline='#7a5a10')
    region(c, cam, THRACE, TURKEY, a=1 - ke * .999, lift=.6); region(c, cam, THRACE, EUBLUE, a=ke, lift=.6 + .5 * ke)
    pt = char_at(c, cam, 'g_turk', 30.6, 39.9, 380, t, T_S8 - .45, bob=.3, flip=True)
    pg = char_at(c, cam, 'g_greek', 21.9, 39.7, 380, t, T_S8 - .3, bob=.3)
    if pt: speech(c, "I'm a bridge.", pt[0] - 20, pt[1] - 380, t, lt0('s8'), lt1('s8') + .2, tail=(.2, 1))
    if pg: speech(c, "You're a traffic jam.", pg[0] + 30, pg[1] - 380, t, lt0('s9'), lt1('s9') + .3, tail=(-.35, 1), size=44)
    if t > tas - .1: text(c, 'ASIAN by map', W / 2, H * .66, 72, '#fff1c4', eo((t - tas) / .3), fam=SERIF, shadow=1., stroke='#5a3a08', sw=8)
    if t > teu - .1: text(c, 'EUROPEAN by football', W / 2, H * .13, 64, '#cfe2ff', eo((t - teu) / .3), fam=SERIF, shadow=1., stroke='#14305e', sw=8)
    if t > tag - .1:
        k = pop(t, tag - .1); text(c, '?', W * .5, H * .25 + 10 * math.sin(t * 5), 260, '#ffffff', min(1, k), fam=SERIF, k=k, shadow=1., stroke='#7a1d14', sw=12)
    return finish(fr)
TL = [(0.0, sc_open, None), (T_S1, sc_thrace, None), (T_S4, sc_line, None), (T_S5, sc_ankara, 'whip'), (T_S7, sc_football, 'whip'), (T_S8, sc_end, 'whip')]
TD = .3
def frame_at(t):
    i = max(k for k in range(len(TL)) if TL[k][0] <= t + 1e-6)
    t0, fn, tr = TL[i]; fr = fn(t)
    if tr and i > 0 and t - t0 < TD:
        x = (t - t0) / TD; prev = TL[i - 1][1](t)
        a = mblur(prev, 120 * (1 - x) + 40); b = mblur(fr, 140 * (1 - x))
        a = np.roll(a, int(-W * .25 * x), 1); b = np.roll(b, int(W * .25 * (1 - x)), 1)
        fr = cv2.addWeighted(a, 1 - eio(x), b, eio(x), 0)
    return fr
CH = []
for L in D['lines']:
    if L['who'] != 'N': continue
    cur = []
    for w in L['words']:
        cur.append(w)
        if len(cur) >= 3 or w['w'][-1] in ',.?!': CH.append(cur); cur = []
    if cur: CH.append(cur)
CAP = []
for i, ch in enumerate(CH):
    end = ch[-1]['t1'] + .25
    if i + 1 < len(CH): end = min(end + .5, CH[i + 1][0]['t0'])
    CAP.append((ch[0]['t0'], end, ' '.join(w['w'] for w in ch)))
def captions(fr, t):
    s, c = cairo_on(fr)
    for a, b, txt in CAP:
        if a <= t < b: text(c, txt, W / 2, H * .79, 50, '#ffffff', 1, fam=SANS, shadow=1.0); break
    s.flush(); return fr
def render(t): fr = frame_at(t); return captions(fr, t)
if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for tt in map(float, sys.argv[2:]):
            fr = render(tt); cv2.imwrite(f'{ROOT}/st/st_{tt:05.2f}.jpg', fr[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 85])
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], stdin=subprocess.PIPE)
        f = int(round(a * 30))
        while f / 30 < b:
            p.stdin.write(render(f / 30).tobytes()); f += 1
        p.stdin.close(); p.wait()
        if p.returncode == 0: os.replace(out + '.tmp.mp4', out)
