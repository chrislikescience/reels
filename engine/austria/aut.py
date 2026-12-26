# "Austria speaks German, so why isn't it part of Germany?" — storyboard as code
import sys, math, json, subprocess, numpy as np, cv2, soundfile as sf
sys.path.insert(0, '/home/claude/aut')
from eng import *
import peg as PG
from shapely.geometry import shape, Polygon, MultiPolygon, box, Point
from shapely.ops import unary_union
load_map()
R = json.load(open(f'{ROOT}/map_eu_rings.json'))
def geom(code): return unary_union([Polygon(r).buffer(0) for r in R.get(code, [])])
def rings_of(g):
    out = []
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.is_empty or p.area < 1e-4: continue
        out.append(np.asarray(p.exterior.coords))
        for h in p.interiors: out.append(np.asarray(h.coords))
    return out
G = {k: geom(k) for k in ('AUT', 'DEU', 'CHE', 'CZE', 'HUN', 'SVK', 'SVN', 'HRV', 'POL', 'UKR', 'ROU', 'SRB', 'FRA', 'RUS', 'LIE', 'ITA', 'BIH')}
AUT, DEU, CHE = rings_of(G['AUT']), rings_of(G['DEU']), rings_of(G['CHE'])
HAB_G = unary_union([G['AUT'], G['CZE'], G['HUN'], G['SVK'], G['SVN'], G['HRV'], unary_union([G['POL'], G['UKR']]).intersection(Polygon([(18.9, 49.0), (19.2, 50.0), (21.0, 50.4), (22.6, 50.35), (24.1, 50.2), (24.6, 50.0), (26.2, 49.6), (26.3, 48.6), (25.3, 47.95), (24.5, 47.8), (22.9, 47.9), (21.0, 48.2)])),
                     G['ROU'].intersection(Polygon([(21.1, 46.2), (22.2, 47.9), (24.9, 47.9), (25.6, 47.8), (26.2, 47.5), (26.0, 46.4), (25.9, 45.6), (24.7, 45.5), (23.0, 45.5), (22.5, 45.0), (21.2, 45.2)])), G['SRB'].intersection(box(18.8, 44.8, 21.3, 46.2))]).buffer(.01).buffer(-.01)
HAB = rings_of(HAB_G)
PRU_LINE = [(5.8, 50.2), (7.6, 50.0), (8.6, 50.1), (9.3, 50.0), (10.2, 50.25), (11.5, 50.4), (12.3, 50.25), (13.5, 50.7), (14.8, 50.85), (15.5, 50.75), (16.3, 50.6), (17.0, 50.25), (18.0, 50.0), (18.8, 49.9),
            (19.1, 50.5), (18.6, 51.0), (18.2, 51.6), (17.8, 52.1), (18.6, 52.6), (19.4, 52.9), (20.5, 53.2), (21.8, 53.4), (22.8, 54.3), (22.9, 56.0), (5.8, 56.0)]
PRU_G = unary_union([G['DEU'], G['POL'], G['RUS'].intersection(box(19.4, 54.2, 23.0, 55.4))]).intersection(Polygon(PRU_LINE)).buffer(.01).buffer(-.01)
PRU = rings_of(PRU_G)
EMP_G = unary_union([G['DEU'], PRU_G, G['FRA'].intersection(box(6.0, 47.5, 8.3, 49.5))]).buffer(.01).buffer(-.01)
EMP = rings_of(EMP_G)
# patchwork of tiny states
rng = np.random.default_rng(7); HRE = unary_union([G['DEU'], G['AUT'], G['CZE']])
pts = []
while len(pts) < 150:
    p = (rng.uniform(5.8, 18.9), rng.uniform(45.9, 55.0))
    if HRE.contains(Point(p)): pts.append(p)
from shapely.ops import voronoi_diagram
from shapely.geometry import MultiPoint
VOR = [(c.intersection(HRE), rng.random()) for c in voronoi_diagram(MultiPoint(pts), envelope=box(4, 44, 21, 56)).geoms]
PATCH_COLS = ['#d9a441', '#c96b4a', '#7fa36b', '#6f8fb8', '#b07aa1', '#e0c25a', '#8c6d4f', '#a3b86b', '#c4574f', '#5f9e8f']
# Austria 1945 zones (approximate)
ZONES = [('#3b6fb6', 'US', box(12.1, 47.35, 15.0, 48.35)), ('#c23b30', 'SU', unary_union([box(14.95, 47.0, 17.3, 49.1), box(13.6, 48.33, 15.0, 49.1)])),
         ('#2e7d4f', 'UK', box(12.1, 46.3, 16.2, 47.45)), ('#6b4fa3', 'FR', box(9.4, 46.3, 12.15, 47.9))]
ZONES = [(col, n, rings_of(G['AUT'].intersection(b))) for col, n, b in ZONES]
def cen(g): p = g.representative_point(); return (p.x, p.y)
C_AUT = (14.1, 47.6); C_DEU = (10.3, 51.1); C_CHE = (8.2, 46.85); C_PRU = (13.6, 52.4); VIENNA = (16.37, 48.21)
AUSTRIA, GERMANY, SWISS, PRUSSIA = '#d1453b', '#e0b84a', '#f2f2f2', '#3d5f9e'
# ---------- voice envelope for talking mouths
VO, SR = sf.read(f'{ROOT}/vo.wav', dtype='float32'); ENV = np.sqrt(np.convolve(VO ** 2, np.ones(1200) / 1200, 'same'))
def talking(t, who):
    for L in D['lines']:
        if L['who'] == who and L['t0'] <= t <= L['t1']:
            return min(1., ENV[min(len(ENV) - 1, int(t * SR))] * 9)
    return 0.
def face(c, x, y, s, mood='neutral', talk=0., k=1., look=0.):
    """cartoon face drawn on a country: s = eye spacing scale"""
    if k <= .01: return
    c.save(); c.translate(x, y); c.scale(s * k, s * k)
    blink = 1.
    for sx in (-1, 1):
        c.save(); c.translate(sx * 34, 0)
        c.scale(1, blink); c.arc(0, 0, 22, 0, 6.3); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(.12, .1, .1, 1); c.set_line_width(4); c.stroke()
        c.arc(look * 8 + sx * 1, 3, 10, 0, 6.3); c.set_source_rgba(.1, .08, .08, 1); c.fill(); c.restore()
        # brows
        c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(8); c.set_source_rgba(.12, .1, .1, 1)
        if mood == 'angry': c.move_to(sx * 54, -40); c.line_to(sx * 16, -26)
        elif mood == 'smug': c.move_to(sx * 54, -34 if sx < 0 else -44); c.line_to(sx * 16, -34 if sx < 0 else -30)
        elif mood == 'shock': c.move_to(sx * 52, -48); c.line_to(sx * 16, -46)
        elif mood == 'sad': c.move_to(sx * 54, -26); c.line_to(sx * 16, -40)
        else: c.move_to(sx * 52, -38); c.line_to(sx * 16, -38)
        c.stroke()
    # mouth
    c.set_source_rgba(.12, .1, .1, 1); c.set_line_width(7)
    if talk > .05 or mood == 'shock':
        o = 6 + 22 * talk if mood != 'shock' else 26
        c.save(); c.translate(0, 52); c.scale(1, o / 18); c.arc(0, 0, 16, 0, 6.3); c.restore(); c.set_source_rgba(.25, .05, .05, 1); c.fill_preserve(); c.set_source_rgba(.12, .1, .1, 1); c.set_line_width(5); c.stroke()
    elif mood in ('smug',): c.move_to(-26, 48); c.curve_to(-8, 64, 14, 60, 30, 40); c.stroke()
    elif mood in ('angry', 'sad'): c.move_to(-24, 62); c.curve_to(-8, 46, 8, 46, 24, 62); c.stroke()
    else: c.move_to(-24, 50); c.curve_to(-8, 62, 8, 62, 24, 50); c.stroke()
    c.restore()
def qmark(c, x, y, k, t):
    if k <= 0: return
    text(c, '?', x, y + 8 * math.sin(t * 5), 150, '#ffffff', k, fam=SERIF, k=k, shadow=.9)
def year(c, s_, t, t0, t1, y=H * .2, size=150):
    if not (t0 <= t < t1): return
    k = 1 + .8 * (1 - eo((t - t0) / .35)); a = eo((t - t0) / .3) * (1 - eio((t - (t1 - .25)) / .25))
    text(c, s_, W / 2, y, size, '#ffffff', a, fam=SERIF, k=k, shadow=.8)
def crown(c, x, y, s, k, t):
    if k <= 0: return
    c.save(); c.translate(x, y + 6 * math.sin(t * 4)); c.scale(s * k, s * k)
    c.move_to(-60, 30); c.line_to(-70, -30); c.line_to(-35, 0); c.line_to(0, -45); c.line_to(35, 0); c.line_to(70, -30); c.line_to(60, 30); c.close_path()
    c.set_source_rgba(*rgb('#f2c230')); c.fill_preserve(); c.set_source_rgba(*rgb('#7a5a10')); c.set_line_width(5); c.stroke()
    for xx, yy in ((-70, -30), (0, -45), (70, -30)): c.arc(xx, yy, 9, 0, 6.3); c.set_source_rgba(*rgb('#d0392b')); c.fill()
    c.restore()
def stamp(c, s_, x, y, k, col='#d0392b', rot=-.18, size=90):
    if k <= 0: return
    font(c, SERIF, size); _, _, tw, th, _ = ext(c, s_)
    c.save(); c.translate(x, y); c.rotate(rot); sc = 1 + 1.2 * (1 - k); c.scale(sc, sc)
    rrect(c, -tw / 2 - 30, -size * .8, tw + 60, size * 1.5, 14); c.set_source_rgba(*rgb(col, .95 * min(1, k * 1.5))); c.set_line_width(10); c.stroke()
    c.restore(); text(c, s_, x, y + 4, size, col, min(1, k * 1.5), fam=SERIF, k=1 + 1.2 * (1 - k), rot=rot, shadow=0)
def borders(c, cam, a=.35):
    c.save(); c.set_source_rgba(.25, .18, .1, a); c.set_line_width(2); c.set_dash([8, 6])
    for code in ('FRA', 'ITA', 'CZE', 'POL', 'HUN', 'SVK', 'SVN', 'HRV', 'CHE', 'AUT', 'DEU', 'BIH', 'SRB', 'ROU', 'UKR'):
        path_rings(c, cam, rings_of(G[code]))
    c.stroke(); c.restore()
# ---------- globe & satellite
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
    # space background + atmosphere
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
GROUPS = {'allies': ['gi', 'tommy', 'poilu', 'soviet']}
import os as _os
def person(c, name, x, y, h, t=0., flip=False, bob=0., ph=0., k=1., talk=0.):
    g = f'g_{name}'
    if _os.path.exists(f'{ROOT}/cut/{g}.png'):   # Gemini-drawn character in the owner's reference style
        draw_sprite(c, g, x, y, h * k, flip=flip, bob=bob, t=t, ph=ph); return
    if name in GROUPS:
        n = len(GROUPS[name])
        for i, nm in enumerate(GROUPS[name]): PG.char(c, nm, x + (i - (n - 1) / 2) * h * .42, y + (i % 2) * 8, h * .82, t=t, look=-1 if flip else 1, bob=bob, ph=ph + i, k=k, blink_seed=i * 2.1)
    elif name in PG.SPECS: PG.char(c, name, x, y, h, t=t, look=-1 if flip else 1, bob=bob, ph=ph, k=k, blink_seed=len(name), talk=talk)
    else: PG.prop(c, name, x, y, h, k=k, t=t, look=-1 if flip else 1)
def char_at(c, cam, name, lon, lat, h, t, t0, flip=False, bob=0., ph=0., talk=0.):
    k = pop(t, t0)
    if k <= 0: return None
    x, y = S(cam, lon, lat); person(c, name, x, y, h, t=t, flip=flip, bob=bob, ph=ph, k=k, talk=talk); return x, y
def face_on(c, cam, lon, lat, size, t, t0, mood, who=None, look=0.):
    x, y = S(cam, lon, lat); face(c, x, y, size * cam[2] / 95, mood, talking(t, who) if who else 0., pop(t, t0), look)
def speech(c, s_, x, y, t, t0, t1, tail=(-.3, 1), size=46):
    if t0 <= t < t1 + .25: bubble(c, s_, x, y, pop(t, t0, .25) * (1 - eio((t - t1) / .25)), size=size, tail=tail)
# ================= SCENES =================
TB = wt('s0', 'borders'); TQ = wt('s0', 'so')
def sc_open(t):  # 0 - 5.05: globe dive -> satellite -> parchment; Austria, schnitzel, Germany, faces
    T1 = 1.35
    if t < T1:
        x = ei(t / T1) * .85 + .15 * (t / T1)
        lon0, lat0, Rp = lerp(-22, 12.8, eio(t / T1)), lerp(24, 48.5, eio(t / T1)), math.exp(lerp(math.log(1050), math.log(3150), x))
        fr = render_globe(lon0, lat0, Rp); s, c = cairo_on(fr)
        gx, gy = globe_xy(*C_AUT, lon0, lat0, Rp); pr = (t * 1.6) % 1
        c.arc(gx, gy, 10 + 40 * pr, 0, 6.3); c.set_source_rgba(1, .3, .25, (1 - pr)); c.set_line_width(6); c.stroke()
        c.arc(gx, gy, 9, 0, 6.3); c.set_source_rgba(*rgb(AUSTRIA)); c.fill()
        text(c, 'AUSTRIA', gx, gy - 60, 56, '#ffffff', eo((t - .1) / .3), fam=SERIF, shadow=.9)
        return finish(fr, vign=.2)
    z0 = 3150 * math.pi / 180
    cam = ckeys(t, [(T1, (12.8, 48.5, z0)), (3.3, (12.9, 49.9, 90.)), (5.1, (12.9, 50.0, 94.))])
    sat = render_sat(cam); par = render_map(cam); f = eio((cam[2] - 58) / 26)
    fr = cv2.addWeighted(sat, 1 - f, par, f, 0); s, c = cairo_on(fr)
    borders(c, cam, .3 * f)
    region(c, cam, AUT, AUSTRIA, a=1., lift=.6)
    if t > TB - .1: region(c, cam, DEU, GERMANY, a=eo((t - TB) / .35), lift=.6 * eo((t - TB) / .35))
    x, y = S(cam, *C_AUT); person(c, 'schnitzel', x + 160, y - 20, 120, t=t, k=pop(t, wt('s0', 'schnitzel') - .05))
    xg, yg = S(cam, 9.8, 52.6)
    if t > wt('s0', 'german') - .1 and t < TB:
        bubble(c, 'Hallo!', x - 60, y - 70, pop(t, wt('s0', 'german') - .05, .25), size=50)
    face_on(c, cam, *C_AUT, .9, t, TQ - .1, 'neutral'); face_on(c, cam, *C_DEU, 1.3, t, TQ, 'neutral')
    qmark(c, x, y - 230, pop(t, wt('s0', 'part')), t)
    return finish(fr)
def sc_bicker(t):  # 5.0 - 7.0: Germany teases, Austria snaps
    cam = ckeys(t, [(5.0, (12.9, 50.0, 94.)), (7.05, (12.6, 49.7, 102.))])
    fr, s, c = mapframe(cam); borders(c, cam)
    region(c, cam, DEU, GERMANY, lift=.6); region(c, cam, AUT, AUSTRIA, lift=.6)
    face_on(c, cam, *C_DEU, 1.3, t, 0, 'smug', 'GER', look=.6); face_on(c, cam, *C_AUT, .9, t, 0, 'angry' if t > wt('s2', 'start') - .3 else 'neutral', 'AUT', look=-.6)
    xg, yg = S(cam, *C_DEU); xa, ya = S(cam, *C_AUT)
    speech(c, 'Yeah, why aren\'t you?', xg + 40, yg - 120, t, lt0('s1'), lt1('s1'), tail=(-.2, 1))
    speech(c, 'Don\'t start.', xa, ya - 110, t, lt0('s2'), lt1('s2') + .1, tail=(.2, 1))
    return finish(fr)
def sc_patch(t):  # 7.05 - 14.4: no Germany, patchwork, Austria strongest, Habsburgs
    t0 = 7.05; tn, th, ta, thb = wt('s3', 'no'), wt('s3', 'hundreds'), wt('s3', 'strongest'), wt('s3', 'habsburgs')
    cam = ckeys(t, [(t0, (12.6, 49.7, 102.)), (th, (12.4, 50.2, 82.)), (ta, (15.6, 48.6, 62.)), (14.45, (16.0, 48.6, 60.))])
    fr, s, c = mapframe(cam); borders(c, cam, .15)
    kG = 1 - eio((t - tn) / .4)
    if kG > 0: region(c, cam, DEU, GERMANY, a=kG, lift=.6); face_on(c, cam, *C_DEU, 1.3, t, 0, 'shock')
    if t < ta + .3: region(c, cam, AUT, AUSTRIA, a=1 - eio((t - th) / .4), lift=.6)
    for i, (cell, r) in enumerate(VOR):
        tc = th - .1 + r * 1.2
        if t > tc and not cell.is_empty:
            k = eo((t - tc) / .25); col = PATCH_COLS[i % len(PATCH_COLS)]
            fade = 1 - .55 * eio((t - ta) / .5)
            region(c, cam, rings_of(cell), col, a=k * fade, lift=.25 * k, ow=1.5)
    if t > ta - .1:
        k = eo((t - ta) / .45); region(c, cam, HAB, AUSTRIA, a=k, lift=.8 * k)
        x, y = S(cam, 17.5, 48.4); text(c, 'AUSTRIA', x, y, 70, '#ffffff', k, fam=SERIF, shadow=.9)
    char_at(c, cam, 'franz', *VIENNA, 330, t, thb - .1, bob=.3)
    x, y = S(cam, *VIENNA); nametag(c, 'The Habsburgs', x, y + 60, pop(t, thb + .1))
    if t > th and t < ta: text(c, '300+ states', W / 2, H * .2, 80, '#ffffff', eo((t - th - .3) / .3), fam=SERIF, shadow=.9)
    return finish(fr)
def sc_prussia(t):  # 14.4 - 18.75: Prussia rises, both want the crown
    t0 = 14.4; tp, tb = wt('s4', 'prussia'), wt('s4', 'both')
    cam = ckeys(t, [(t0, (16.0, 48.6, 60.)), (tp + .2, (15.8, 50.3, 57.)), (18.8, (15.8, 50.3, 59.))])
    fr, s, c = mapframe(cam); borders(c, cam, .15)
    region(c, cam, HAB, AUSTRIA, lift=.6)
    if t > tp - .15: region(c, cam, PRU, PRUSSIA, a=eo((t - tp) / .4), lift=.8 * eo((t - tp) / .4))
    if t > tp: x, y = S(cam, 15.5, 53.6); text(c, 'PRUSSIA', x, y, 70, '#ffffff', eo((t - tp) / .3), fam=SERIF, shadow=.9)
    char_at(c, cam, 'franz', *VIENNA, 300, t, 0, bob=.3)
    char_at(c, cam, 'bismarck', 13.4, 52.5, 320, t, tp + .3, bob=.3, flip=True)
    x, y = S(cam, 11.0, 50.9); crown(c, x, y, 1.0, pop(t, tb), t)
    if t > tb + .2: text(c, 'GERMANY', x, y + 80, 52, '#fff3c4', eo((t - tb - .2) / .3), fam=SERIF, shadow=.9)
    for (sx, sy) in ((13.4, 52.5), VIENNA):
        if t > tb + .4:
            p = eo((t - tb - .4) / .5); a0, b0 = S(cam, sx, sy); a1, b1 = S(cam, 11.0, 50.9)
            arrow(c, a0, b0 - 200, lerp(a0, a1 + (60 if sx > 12 else -60), p), lerp(b0 - 200, b1, p), w=10, a=.9)
    return finish(fr)
def sc_catch(t):  # 18.75 - 26.3: multi-ethnic empire + Prussia "Yeah, no."
    t0 = 18.75; thu, tcz, tcr, tal = wt('s5', 'hungarians'), wt('s5', 'czechs'), wt('s5', 'croats'), wt('s5', 'along')
    cam = ckeys(t, [(t0, (15.8, 50.0, 60.)), (thu - .2, (17.3, 47.6, 74.)), (25.2, (16.5, 49.3, 58.)), (26.35, (15.6, 51.0, 68.))])
    fr, s, c = mapframe(cam); borders(c, cam, .25)
    region(c, cam, HAB, AUSTRIA, lift=.6); region(c, cam, PRU, PRUSSIA, lift=.6)
    for nm, (lo, la), tt in (('folk_hu', (19.3, 47.0), thu), ('folk_cz', (15.2, 49.7), tcz), ('folk_hr', (16.0, 45.6), tcr)):
        char_at(c, cam, nm, lo, la, 250, t, tt - .05, bob=.5)
    char_at(c, cam, 'franz', *VIENNA, 280, t, 0, bob=.3)
    if t > tal - .2:
        x, y = S(cam, 11.0, 50.9); crown(c, x, y, .9, 1, t)
    face_on(c, cam, *C_PRU, 1.1, t, lt0('s6') - .15, 'smug' if t < lt0('s6') else 'angry', 'PRU', look=.4)
    xp, yp = S(cam, *C_PRU); speech(c, 'Yeah, no.', xp, yp - 100, t, lt0('s6'), lt1('s6') + .15)
    return finish(fr)
def sc_war(t):  # 26.3 - 32.95: 1866 war, railways, rifles, seven weeks
    t0 = 26.3; tw_, trw, trf, tsw = wt('s7', 'war'), wt('s7', 'railways'), wt('s7', 'rifles'), wt('s7', 'seven')
    cam = ckeys(t, [(t0, (15.0, 50.6, 86.)), (33.0, (15.4, 50.4, 96.))])
    fr, s, c = mapframe(cam); borders(c, cam, .2)
    region(c, cam, HAB, AUSTRIA, lift=.6); region(c, cam, PRU, PRUSSIA, lift=.6)
    year(c, '1866', t, wt('s7', '1866') - .05, tw_ + .6)
    char_at(c, cam, 'prusoldier', 15.3, 51.0, 330, t, tw_ - .1, bob=.4, flip=True)
    char_at(c, cam, 'ausoldier', 15.9, 49.6, 330, t, tw_ + .05, bob=.4)
    x0, y0 = S(cam, 15.85, 50.25)  # Königgrätz
    if t > tw_:
        smoke(c, x0, y0, t, tw_, n=9, scale=1.4); flash(c, x0 - 40, y0 - 30, t, trf); flash(c, x0 + 50, y0 - 10, t, trf + .25)
    if t > trw - .3:
        p = eio((t - trw + .3) / 2.2); ax, ay = S(cam, lerp(10.5, 15.0, p), lerp(52.4, 51.2, p)); person(c, 'train', ax, ay, 110, t=t, k=pop(t, trw - .3))
        smoke(c, ax - 50, ay - 140, t, trw, n=4, scale=.6)
    if t > tsw - .1: stamp(c, '7 WEEKS', W / 2, H * .68, eo((t - tsw + .1) / .25))
    return finish(fr)
def sc_1871(t):  # 32.95 - 39.6: Austria pushed out, German Empire formed without Austria; "Wait, what?"
    t0 = 32.95; tpu, t71, tun, two = wt('s8', 'pushed'), wt('s8', '1871'), wt('s8', 'united'), wt('s8', 'without')
    cam = ckeys(t, [(t0, (14.5, 50.0, 64.)), (tun, (13.0, 50.2, 60.)), (39.65, (14.0, 49.5, 66.))])
    fr, s, c = mapframe(cam); borders(c, cam, .2)
    push = eio((t - tpu) / .6); c.save(); c.translate(40 * push, 60 * push)
    region(c, cam, HAB, AUSTRIA, lift=.6); c.restore()
    if t < tun + .2: region(c, cam, PRU, PRUSSIA, a=1 - eio((t - tun) / .4), lift=.6)
    if t > tun - .2:
        k = eo((t - tun + .2) / .5); region(c, cam, EMP, GERMANY, a=k, lift=.8 * k)
        face_on(c, cam, *C_DEU, 1.3, t, tun + .1, 'smug', look=-.5)
        x, y = S(cam, 10.3, 53.4); text(c, 'GERMANY', x, y, 70, '#ffffff', k, fam=SERIF, shadow=.9)
    if t > tpu:
        p = eo((t - tpu) / .5); xa, ya = S(cam, 14.5, 51.0); arrow(c, xa, ya, xa + 120 * p, ya + 190 * p, w=12)
    year(c, '1871', t, t71 - .05, tun + .5)
    xa, ya = S(cam, 16.0, 48.0)
    face(c, xa + 40 * push, ya + 60 * push, .75, 'shock' if t > lt0('s9') - .1 else 'sad', talking(t, 'AUT'), pop(t, two - .1))
    speech(c, 'Wait, what?', xa + 40, ya - 50, t, lt0('s9'), lt1('s9') + .1)
    return finish(fr)
def sc_ww1(t):  # 39.6 - 44.35: empire breaks, Austria asks to join, winners say no
    t0 = 39.6; taj, tno = wt('s10', 'asked'), wt('s10', 'no')
    cam = ckeys(t, [(t0, (15.5, 48.8, 62.)), (44.4, (12.9, 49.3, 80.))])
    fr, s, c = mapframe(cam); borders(c, cam, .25)
    region(c, cam, DEU, GERMANY, lift=.6)
    brk = eio((t - t0 - .2) / .8)
    if brk < 1:
        for code, d in (('HUN', (60, 40)), ('CZE', (0, -70)), ('SVK', (40, -50)), ('SVN', (-20, 60)), ('HRV', (0, 90))):
            c.save(); c.translate(d[0] * brk, d[1] * brk); region(c, cam, rings_of(G[code]), AUSTRIA, a=1 - brk, lift=.6); c.restore()
    region(c, cam, AUT, AUSTRIA, lift=.6)
    year(c, '1918', t, t0 + .05, taj - .2)
    xa, ya = S(cam, *C_AUT); xg, yg = S(cam, *C_DEU)
    face(c, xa, ya, .8, 'neutral', 0, 1, look=-.5); face(c, xg, yg, 1.1, 'neutral', 0, 1, look=.5)
    if t > taj:
        p = eo((t - taj) / .5); arrow(c, xa - 40, ya - 60, lerp(xa - 40, xg + 40, p), lerp(ya - 60, yg + 90, p), w=12, col='#ffd54a')
        text(c, 'Can I join?', xa, ya - 160, 52, '#ffffff', p, fam=SANS, shadow=.9)
    person(c, 'treaty', W / 2, H * .985, 300, t=t, k=pop(t, tno - .45))
    nametag(c, 'Treaty of Saint-Germain, 1919', W / 2, H * .1, pop(t, tno - .45))
    if t > tno: stamp(c, 'NO', W / 2, H * .9, eo((t - tno) / .2), size=110)
    return finish(fr)
def sc_1938(t):  # 44.35 - 49.8: 1938 annexed; Allies split them, 4 zones
    t0 = 44.35; tal, tsp = wt('s11', 'allies'), wt('s11', 'split')
    cam = ckeys(t, [(t0, (12.0, 49.9, 82.)), (tal - .2, (12.5, 49.2, 82.)), (tal + .6, (13.4, 47.75, 138.)), (49.85, (13.4, 47.75, 145.))])
    fr, s, c = mapframe(cam); borders(c, cam, .25)
    gr = eo((t - wt('s11', 'hitler')) / .6) * (1 - eo((t - tsp) / .4))
    region(c, cam, DEU, '#8f8a82' if gr > .5 else GERMANY, lift=.6)
    region(c, cam, AUT, AUSTRIA, a=1 - gr * .999, lift=.6); region(c, cam, AUT, '#8f8a82', a=gr, lift=.6)
    if gr > .02:
        xg, yg = S(cam, *C_DEU); xa, ya = S(cam, *C_AUT); arrow(c, xg + 60, yg + 80, lerp(xg + 60, xa, gr), lerp(yg + 80, ya - 30, gr), w=14, col='#2b2b2b', a=.8)
    year(c, '1938', t, wt('s11', '1938') - .05, wt('s11', 'anyway') + .4)
    if t > tsp - .1:
        p = eo((t - tsp + .1) / .5)
        for i, (col, n, rr) in enumerate(ZONES):
            c.save(); dx, dy = ((0, -14), (14, -6), (0, 14), (-14, 0))[i]; c.translate(dx * p, dy * p); region(c, cam, rr, col, a=p, lift=.6); c.restore()
        for (col, n, rr), (lo, la) in zip(ZONES, ((13.4, 47.95), (16.1, 48.25), (14.2, 46.9), (11.0, 47.15))):
            x, y = S(cam, lo, la); text(c, n, x, y, 54, '#ffffff', p, fam=SERIF, shadow=.9)
    char_at(c, cam, 'allies', 13.8, 49.15 if cam[2] > 250 else 49.6, 300, t, tal - .1, bob=.3)
    return finish(fr)
def sc_1955(t):  # 49.8 - 56.4: independent & neutral, very clear
    t0 = 49.8; tin, tne, tcl = wt('s12', 'independent'), wt('s12', 'neutral'), wt('s12', 'clear')
    cam = ckeys(t, [(t0, (13.4, 47.75, 145.)), (tin, (13.3, 48.0, 128.)), (56.45, (12.8, 49.4, 92.))])
    fr, s, c = mapframe(cam); borders(c, cam, .25)
    region(c, cam, DEU, GERMANY, lift=.6)
    m = eio((t - wt('s12', '1955')) / .6)
    if m < 1:
        for (col, n, rr) in ZONES: region(c, cam, rr, col, a=1 - m, lift=.6)
    region(c, cam, AUT, AUSTRIA, a=m, lift=.6 + .4 * m)
    year(c, '1955', t, wt('s12', '1955') - .05, tin + .3)
    xa, ya = S(cam, *C_AUT)
    face(c, xa, ya, 1.1 * cam[2] / 128, 'smug' if t > tcl - .2 else 'neutral', 0, pop(t, tin - .1), look=0)
    if t > tne - .1: stamp(c, 'NEUTRAL', W / 2, H * .22, eo((t - tne + .1) / .25), col='#2e6fbf', size=80, rot=.1)
    xg, yg = S(cam, *C_DEU); face(c, xg, yg, 1.3 * cam[2] / 95, 'neutral', 0, pop(t, tcl - .3), look=.6)
    return finish(fr)
def sc_end(t):  # 56.4 - END: humans on the map bicker; Switzerland wants out
    t0 = 56.4; ts = lt0('s15'); tw_ = lt0('s16')
    cam = ckeys(t, [(t0, (12.8, 49.4, 92.)), (ts + .3, (11.4, 48.4, 100.)), (END, (10.9, 48.1, 104.))])
    fr, s, c = mapframe(cam); borders(c, cam, .25)
    region(c, cam, DEU, GERMANY, lift=.6); region(c, cam, AUT, AUSTRIA, lift=.6)
    region(c, cam, CHE, SWISS, a=eo((t - ts) / .35), lift=.7 * eo((t - ts) / .35), outline='#c23b30')
    pa = char_at(c, cam, 'austrian', 14.6, 47.15, 430, t, t0 - .1, bob=.3, flip=True, talk=talking(t, 'AUT'))
    pg = char_at(c, cam, 'german', 10.6, 50.6, 430, t, t0 + .1, bob=.3, talk=talking(t, 'GER'))
    pw = None
    if t > tw_ - .3:
        walk = eio((t - tw_ - .6) / 1.0); pw = char_at(c, cam, 'swiss', lerp(8.2, 6.4, walk), 46.75, 380, t, tw_ - .3, bob=.8 * (walk > 0), flip=walk > 0, talk=talking(t, 'SWI'))
    xa, ya = S(cam, 14.6, 47.15); xg, yg = S(cam, 10.6, 50.6); xs, ys = S(cam, 8.2, 46.75)
    speech(c, 'We are NOT German.', xa, ya - 450, t, lt0('s13'), lt1('s13') + .1, tail=(.2, 1))
    speech(c, 'You literally speak German.', xg + 40, yg - 450, t, lt0('s14'), lt1('s14') + .1, tail=(-.2, 1), size=42)
    speech(c, 'So does Switzerland!', xa - 40, ya - 450, t, lt0('s15'), lt1('s15') + .1, tail=(.3, 1))
    speech(c, 'Leave me out of this.', xs + 40, ys - 400, t, lt0('s16'), lt1('s16') + .4, tail=(-.2, 1), size=42)
    return finish(fr)
def sc_rise(t):  # 7.0 - 13.1: centuries of states; Austria strongest; Prussia wants to lead
    t0 = 7.0; tc, ta, tst, tp, tg = wt('s3', 'centuries'), wt('s3', 'austria'), wt('s3', 'strongest'), wt('s3', 'prussia'), wt('s3', 'germany')
    cam = ckeys(t, [(t0, (12.6, 49.7, 102.)), (ta, (13.0, 50.0, 80.)), (tst + .4, (15.6, 48.8, 62.)), (tp, (15.8, 50.2, 58.)), (13.15, (15.8, 50.3, 60.))])
    fr, s, c = mapframe(cam); borders(c, cam, .15)
    kG = 1 - eio((t - tc) / .4)
    if kG > 0: region(c, cam, DEU, GERMANY, a=kG, lift=.6); region(c, cam, AUT, AUSTRIA, a=kG, lift=.6)
    for i, (cell, r) in enumerate(VOR):
        tci = tc + r * .7
        if t > tci and not cell.is_empty:
            k = eo((t - tci) / .2); fade = 1 - eio((t - ta) / .6)
            region(c, cam, rings_of(cell), PATCH_COLS[i % len(PATCH_COLS)], a=k * fade, lift=.25 * k, ow=1.5)
    if t > ta - .1:
        k = eo((t - ta) / .45); region(c, cam, HAB, AUSTRIA, a=k, lift=.8 * k)
        x, y = S(cam, 19.6, 47.1); text(c, 'AUSTRIA', x, y, 70, '#ffffff', k, fam=SERIF, shadow=.9)
    char_at(c, cam, 'franz', *VIENNA, 300, t, tst - .05, bob=.3)
    if t > tp - .15:
        k = eo((t - tp) / .4); region(c, cam, PRU, PRUSSIA, a=k, lift=.8 * k)
        x, y = S(cam, 18.2, 53.3); text(c, 'PRUSSIA', x, y, 70, '#ffffff', k, fam=SERIF, shadow=.9)
    char_at(c, cam, 'bismarck', 13.4, 52.5, 300, t, tp + .2, bob=.3, flip=True)
    x, y = S(cam, 11.0, 50.9); crown(c, x, y, .95, pop(t, tg - .1), t)
    if t > tg: text(c, 'GERMANY', x, y + 80, 50, '#fff3c4', eo((t - tg) / .3), fam=SERIF, shadow=.9)
    for (sx, sy) in ((13.4, 52.5), VIENNA):
        if t > tg + .1:
            p = eo((t - tg - .1) / .45); a0, b0 = S(cam, sx, sy); a1, b1 = S(cam, 11.0, 50.9)
            arrow(c, a0, b0 - 190, lerp(a0, a1 + (60 if sx > 12 else -60), p), lerp(b0 - 190, b1, p), w=10, a=.9)
    return finish(fr)
def sc_war(t):  # 13.1 - 17.95: 1866, seven weeks
    t0 = 13.1; tw_, tpw, tsw = wt('s4', 'war'), wt('s4', 'won'), wt('s4', 'seven')
    cam = ckeys(t, [(t0, (15.2, 50.5, 80.)), (17.95, (15.5, 50.4, 96.))])
    fr, s, c = mapframe(cam); borders(c, cam, .2)
    region(c, cam, HAB, AUSTRIA, lift=.6); region(c, cam, PRU, PRUSSIA, lift=.6)
    year(c, '1866', t, wt('s4', '1866') - .05, tw_ + .3)
    char_at(c, cam, 'prusoldier', 14.6, 51.9, 330, t, tw_ - .3, bob=.4, flip=True)
    char_at(c, cam, 'ausoldier', 16.9, 48.5, 330, t, tw_ - .15, bob=.4)
    x0, y0 = S(cam, 15.85, 50.25)
    if t > tw_ - .1:
        smoke(c, x0, y0, t, tw_, n=9, scale=1.4); flash(c, x0 - 40, y0 - 30, t, tw_ + .1); flash(c, x0 + 50, y0 - 10, t, tw_ + .45); flash(c, x0, y0 - 60, t, tpw)
    if t > tsw - .1: stamp(c, '7 WEEKS', W / 2, H * .68, eo((t - tsw + .1) / .25))
    return finish(fr)
def sc_1871(t):  # 17.95 - 23.75: Germany united without Austria; "Wait, what?"
    t0 = 17.95; tun, two = wt('s5', 'united'), wt('s5', 'without')
    cam = ckeys(t, [(t0, (14.5, 50.0, 64.)), (tun, (13.0, 50.2, 60.)), (23.8, (14.0, 49.5, 66.))])
    fr, s, c = mapframe(cam); borders(c, cam, .2)
    push = eio((t - tun) / .6); c.save(); c.translate(40 * push, 60 * push); region(c, cam, HAB, AUSTRIA, lift=.6); c.restore()
    if t < tun + .2: region(c, cam, PRU, PRUSSIA, a=1 - eio((t - tun) / .4), lift=.6)
    if t > tun - .2:
        k = eo((t - tun + .2) / .5); region(c, cam, EMP, GERMANY, a=k, lift=.8 * k)
        face_on(c, cam, *C_DEU, 1.3, t, tun + .1, 'smug', look=-.5)
        x, y = S(cam, 10.3, 53.4); text(c, 'GERMANY', x, y, 70, '#ffffff', k, fam=SERIF, shadow=.9)
        xa, ya = S(cam, 14.5, 51.0); arrow(c, xa, ya, xa + 120 * push, ya + 190 * push, w=12, a=push)
    year(c, '1871', t, wt('s5', '1871') - .05, tun + .4)
    xa, ya = S(cam, 16.0, 48.0)
    face(c, xa + 40 * push, ya + 60 * push, .75, 'shock' if t > lt0('s6') - .1 else 'sad', talking(t, 'AUT'), pop(t, two - .1))
    speech(c, 'Wait, what?', xa + 40, ya - 50, t, lt0('s6'), lt1('s6') + .1)
    return finish(fr)
def sc_split(t):  # 23.75 - 28.5: forced together in 1938, split for good after WW2
    t0 = 23.75; tf, tsp = wt('s7', 'forced'), wt('s7', 'split')
    cam = ckeys(t, [(t0, (12.6, 49.6, 82.)), (28.5, (12.9, 49.4, 90.))])
    fr, s, c = mapframe(cam); borders(c, cam, .25)
    gr = eo((t - tf) / .6) * (1 - eo((t - tsp) / .4))
    sep = eo((t - tsp) / .5)
    region(c, cam, DEU, GERMANY, a=1, lift=.6); region(c, cam, DEU, '#8f8a82', a=gr, lift=.6)
    c.save(); c.translate(26 * sep, 34 * sep); region(c, cam, AUT, AUSTRIA, lift=.6 + .4 * sep); region(c, cam, AUT, '#8f8a82', a=gr, lift=.6); c.restore()
    if gr > .02:
        xg, yg = S(cam, *C_DEU); xa, ya = S(cam, *C_AUT); arrow(c, xg + 60, yg + 80, lerp(xg + 60, xa, gr), lerp(yg + 80, ya - 30, gr), w=14, col='#2b2b2b', a=.8 * gr)
    year(c, '1938', t, wt('s7', '1938') - .05, wt('s7', 'after'))
    year(c, '1945', t, wt('s7', 'after') - .05, tsp + .6)
    if t > tsp:
        xa, ya = S(cam, *C_AUT); xg, yg = S(cam, *C_DEU)
        face(c, xa + 26 * sep, ya + 34 * sep, .85, 'smug', 0, pop(t, tsp + .1)); face(c, xg, yg, 1.25, 'neutral', 0, pop(t, tsp + .2), look=.6)
    return finish(fr)
def sc_end(t):  # 28.5 - END: humans on the map bicker; Switzerland wants out
    t0 = 28.45; ts = lt0('s10'); tw_ = lt0('s11')
    cam = ckeys(t, [(t0, (12.8, 49.4, 92.)), (ts + .3, (11.4, 48.4, 100.)), (END, (10.9, 48.1, 104.))])
    fr, s, c = mapframe(cam); borders(c, cam, .25)
    region(c, cam, DEU, GERMANY, lift=.6); region(c, cam, AUT, AUSTRIA, lift=.6)
    region(c, cam, CHE, SWISS, a=eo((t - ts) / .35), lift=.7 * eo((t - ts) / .35), outline='#c23b30')
    char_at(c, cam, 'austrian', 14.6, 47.15, 430, t, t0 - .1, bob=.3, flip=True, talk=talking(t, 'AUT'))
    char_at(c, cam, 'german', 10.6, 50.6, 430, t, t0 + .05, bob=.3, talk=talking(t, 'GER'))
    if t > tw_ - .3:
        walk = eio((t - tw_ - .6) / 1.0); char_at(c, cam, 'swiss', lerp(8.2, 6.6, walk), 46.75, 380, t, tw_ - .3, bob=.8 * (walk > 0), flip=walk > 0, talk=talking(t, 'SWI'))
    xa, ya = S(cam, 14.6, 47.15); xg, yg = S(cam, 10.6, 50.6); xs, ys = S(cam, 8.2, 46.75)
    speech(c, 'We are NOT German.', xa, ya - 450, t, lt0('s8'), lt1('s8') + .1, tail=(.2, 1))
    speech(c, 'You literally speak German.', xg + 40, yg - 450, t, lt0('s9'), lt1('s9') + .1, tail=(-.2, 1), size=42)
    speech(c, 'So does Switzerland!', xa - 40, ya - 450, t, lt0('s10'), lt1('s10') + .1, tail=(.3, 1))
    speech(c, 'Leave me out of this.', xs + 40, ys - 400, t, lt0('s11'), lt1('s11') + .4, tail=(-.2, 1), size=42)
    return finish(fr)
TL = [(0.0, sc_open, None), (5.0, sc_bicker, None), (7.0, sc_rise, None), (13.1, sc_war, 'whip'), (17.95, sc_1871, 'whip'), (23.75, sc_split, 'whip'), (28.45, sc_end, None)]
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
    if L['who'] != 'N': continue   # dialogue lines are shown in speech bubbles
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
