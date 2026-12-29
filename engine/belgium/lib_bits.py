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
