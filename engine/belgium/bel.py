# "The invisible line that splits Belgium in two" — storyboard as code (template: engine/turkey/tur.py, engine/austria/aut.py)
import sys, math, json, subprocess, os, numpy as np, cv2, soundfile as sf
sys.path.insert(0, '/home/claude/bel')
from eng import *
from shapely.geometry import Polygon
load_map()
R = json.load(open(f'{ROOT}/map_close_rings.json'))
def big(code, minA=.01): return [np.asarray(r) for r in R.get(code, []) if Polygon(r).area > minA]
exec(open(f'{ROOT}/lib_bits.py').read())
B = json.load(open(f'{ROOT}/bel_rings.json'))
FLA, WAL, BRU, GER = ([np.asarray(r) for r in B[k]] for k in ('FLA', 'WAL', 'BRU', 'GER'))
BEL = big('BEL', .001)
LINE = np.asarray(json.load(open(f'{ROOT}/langline.json')))
YEL, RED, PUR, TEAL, BELC = '#f2c230', '#d1453b', '#8a5cc2', '#2f8fa8', '#c98a4a'
C_FLA, C_WAL, C_BRU, C_GER = (3.95, 51.05), (4.75, 50.15), (4.37, 50.84), (6.2, 50.62)
def borders(c, cam, a=.35):
    if a <= 0: return
    c.save(); c.set_source_rgba(.25, .18, .1, a); c.set_line_width(2); c.set_dash([8, 6])
    for code in ('NLD', 'DEU', 'FRA', 'LUX', 'BEL'): path_rings(c, cam, big(code, .05))
    c.stroke(); c.restore()
def langline(c, cam, prog, a=1., w=9):
    dashed_line(c, Sv(cam, LINE), prog, col='#fff3a0', w=w, dash=(24, 14), a=a, glow=True)
def belgium(c, cam, split=0., colours=0., a=1., bru=0., ger=0., lift=.6):
    """split: pixels the halves move apart; colours: 0 plain -> 1 yellow/red"""
    if colours < .999:
        c.save(); region(c, cam, BEL, BELC, a=a * (1 - colours), lift=lift); c.restore()
    if colours > .001 or split > 0:
        c.save(); c.translate(0, -split); region(c, cam, FLA, YEL, a=a * colours, lift=lift, outline='#6b4a08'); c.restore()
        c.save(); c.translate(0, split); region(c, cam, WAL, RED, a=a * colours, lift=lift, outline='#5a1410')
        region(c, cam, GER, TEAL if ger > 0 else RED, a=a * colours * (1 if ger <= 0 else 1), lift=lift + .5 * ger, outline='#0e3a48' if ger > 0 else '#5a1410'); c.restore()
        c.save(); c.translate(0, -split); region(c, cam, BRU, PUR if bru > 0 else YEL, a=a * max(colours, bru), lift=lift + .6 * bru, outline='#ffffff' if bru > 0 else '#6b4a08', ow=3 + 3 * bru); c.restore()
T_S1, T_S2, T_S4, T_S6, T_S8 = lt0('s1'), lt0('s2'), lt0('s4'), lt0('s6'), lt0('s8')
CAMB = (4.45, 50.55, 240.)
def sc_open(t):  # globe dive -> satellite -> parchment Belgium with a face; invisible line; splits in two
    T1 = 1.3; tl, tcut, ttwo = wt('s0', 'line'), wt('s0', 'cutting'), wt('s0', 'two')
    if t < T1:
        x = ei(t / T1) * .85 + .15 * (t / T1)
        lon0, lat0, Rp = lerp(-20, 4.5, eio(t / T1)), lerp(25, 50.6, eio(t / T1)), math.exp(lerp(math.log(1000), math.log(2600), x))
        fr = render_globe(lon0, lat0, Rp); s, c = cairo_on(fr)
        gx, gy = globe_xy(4.5, 50.6, lon0, lat0, Rp); pin(c, gx, gy, t, 1.)
        text(c, 'BELGIUM', gx, gy - 70, 60, '#ffffff', eo((t - .1) / .3), fam=SERIF, shadow=.9)
        return finish(fr, vign=.2)
    z0 = 2600 * math.pi / 180
    cam = ckeys(t, [(T1, (4.5, 50.6, z0)), (2.6, (4.45, 50.6, 225.)), (T_S1 + .1, (4.45, 50.55, 240.))])
    sat = render_sat(cam); par = render_map(cam); f = eio((cam[2] - 160) / 50)
    fr = cv2.addWeighted(sat, 1 - f, par, f, 0); s, c = cairo_on(fr)
    borders(c, cam, .3 * f)
    sp = 26 * eo((t - tcut) / .5)
    belgium(c, cam, split=sp, colours=0.)
    langline(c, cam, eio((t - tl + .1) / .9))
    mood = 'neutral' if t < tcut else 'shock'
    x, y = S(cam, 4.75, 50.3); face(c, x, y, 1.0, mood, 0., pop(t, 1.45), look=-.3 if t < tl else .3)
    if t < tl: label(c, cam, 'BELGIUM', 4.5, 49.45, 80, eo((t - 1.6) / .3) * (1 - eo((t - tl) / .3)), '#ffffff')
    if t > tl - .1:
        x, y = S(cam, 3.0, 50.95); text(c, 'invisible line', x + 40, y - 40, 50, '#fff3a0', eo((t - tl) / .3), fam=SERIF, italic=True, shadow=1., rot=-.08)
    return finish(fr)
def sc_split(t):  # 1962 law; Flanders = Dutch (north), Wallonia = French (south); the regions argue
    t62, tn, tfl, tdu, tso, twa, tfr = wt('s1', '1962'), wt('s1', 'north'), wt('s1', 'flanders'), wt('s1', 'dutch'), wt('s1', 'south'), wt('s1', 'wallonia'), wt('s1', 'french')
    cam = ckeys(t, [(T_S1, (4.45, 50.55, 240.)), (tn, (4.4, 50.6, 255.)), (T_S2, (4.45, 50.62, 270.)), (T_S4, (4.45, 50.6, 285.))])
    fr, s, c = mapframe(cam); borders(c, cam, .3)
    cy = eo((t - tfl) / .4); cr = eo((t - twa) / .4)
    sp = 26 * (1 - eio((t - tn) / .6))
    c.save(); c.translate(0, -sp); region(c, cam, FLA, BELC, a=1 - cy * .999, lift=.6); region(c, cam, FLA, YEL, a=cy, lift=.6 + .4 * cy, outline='#6b4a08'); c.restore()
    c.save(); c.translate(0, sp); region(c, cam, WAL + GER, BELC, a=1 - cr * .999, lift=.6); region(c, cam, WAL + GER, RED, a=cr, lift=.6 + .4 * cr, outline='#5a1410'); c.restore()
    langline(c, cam, 1., w=9)
    if t > t62 - .1:
        k = eo((t - t62 + .1) / .25) * (1 - eo((t - tn) / .3)); stamp(c, 'LAW OF 1962', W / 2, H * .2, k, col='#ffffff', size=78, rot=-.07)
    if t > tfl - .1:
        x, y = S(cam, 4.1, 51.42); text(c, 'FLANDERS', x, y - 10, 66, '#ffffff', eo((t - tfl) / .3) * (1 - eo((t - T_S2 + .2) / .25)), fam=SERIF, stroke='#6b4a08', sw=8, shadow=.9)
    if t > tdu - .1:
        x, y = S(cam, 4.1, 51.42); nametag(c, 'Dutch', x, y + 70, pop(t, tdu) * (1 - eo((t - T_S2 + .2) / .25)))
    if t > twa - .1:
        x, y = S(cam, 4.9, 49.75); text(c, 'WALLONIA', x, y - 10, 66, '#ffffff', eo((t - twa) / .3), fam=SERIF, stroke='#5a1410', sw=8, shadow=.9)
    if t > tfr - .1:
        x, y = S(cam, 4.9, 49.75); nametag(c, 'French', x, y + 70, pop(t, tfr))
    mf = 'neutral' if t < T_S2 else ('smug' if t < lt0('s3') else 'angry')
    mw = 'neutral' if t < lt0('s3') else 'smug'
    xf, yf = S(cam, 4.05, 51.0); xw, yw = S(cam, 4.75, 50.18)
    face(c, xf, yf - sp, .75, mf, talking(t, 'FLA'), pop(t, tfl), look=.4)
    face(c, xw, yw + sp, .75, mw, talking(t, 'WAL'), pop(t, twa), look=-.4)
    p1 = char_at(c, cam, 'g_flem', 2.9, 50.98, 290, t, tdu - .2, bob=.3, dx=0)
    p2 = char_at(c, cam, 'g_wal', 5.75, 50.05, 290, t, tfr - .2, bob=.3, flip=True)
    speech(c, 'Dutch, please.', xf + 10, yf - sp - 70, t, lt0('s2'), lt1('s2') + .35, tail=(-.1, 1))
    speech(c, 'Non.', xw + 10, yw + sp - 70, t, lt0('s3'), lt1('s3') + .5, tail=(.1, 1), size=58)
    return finish(fr)
def sc_bxl(t):  # Brussels: officially bilingual, inside Flanders, mostly French-speaking
    tb, tbi, tin, tfl, tfr = wt('s4', 'brussels'), wt('s4', 'bilingual'), wt('s4', 'inside'), wt('s4', 'flanders'), wt('s4', 'french')
    cam = ckeys(t, [(T_S4, (4.45, 50.6, 285.)), (tb - .1, (4.4, 50.7, 330.)), (tb + .45, (4.37, 50.83, 1500.)), (tin - .1, (4.37, 50.84, 1550.)), (tfl + .3, (4.35, 50.86, 760.)), (T_S6, (4.36, 50.85, 820.))])
    fr, s, c = mapframe(cam); borders(c, cam, .3 * (cam[2] < 500))
    hi = eo((t - tb) / .35)
    region(c, cam, WAL + GER, RED, lift=.6, outline='#5a1410')
    pf = .5 + .5 * math.sin((t - tfl) * 9) if tin - .1 < t < tfl + .9 else 0.
    region(c, cam, FLA, YEL, lift=.6, outline='#ffffff' if pf > .5 else '#6b4a08', ow=3 + 5 * pf)
    region(c, cam, BRU, YEL, a=1 - hi, lift=.6, outline='#6b4a08')
    region(c, cam, BRU, PUR, a=hi, lift=.6 + .8 * hi, outline='#ffffff', ow=5)
    langline(c, cam, 1., w=9 if cam[2] < 600 else 14)
    xb, yb = S(cam, *C_BRU)
    if t > tb - .05: capstar(c, xb, yb - 40, 1., pop(t, tb)); nametag(c, 'Brussels', xb, yb + 70, pop(t, tb + .1))
    if t > tbi - .1:  # bilingual sign: FR | NL
        k = pop(t, tbi - .1) * (1 - eo((t - tfr) / .3) * .0)
        x0, y0 = W * .5, H * .22
        c.save(); c.translate(x0, y0); c.scale(k, k)
        rrect(c, -230, -60, 460, 120, 18); c.set_source_rgba(*rgb('#1f4fa0')); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(6); c.stroke()
        c.restore(); text(c, 'FR  |  NL', x0, y0, 64 * max(k, .01), '#ffffff', min(1, k), fam=SANS, shadow=.3)
    if t > tfl - .1 and cam[2] < 1200:
        x, y = S(cam, 4.15, 51.03); text(c, 'FLANDERS', x, y, 60, '#ffffff', eo((t - tfl) / .3), fam=SERIF, stroke='#6b4a08', sw=8, shadow=.9)
    if t > tfr - .1:
        x, y = S(cam, 4.5, 50.76); stamp(c, 'FRENCH', xb + 150, yb - 150, eo((t - tfr) / .25) * (1 - eo((t - lt0('s5') + .5) / .25)), col='#ffffff', size=64, rot=-.12)
    p = char_at(c, cam, 'g_bru', 4.6, 50.74, 330, t, lt0('s5') - .45, bob=.3)
    if p: speech(c, 'Bonjour. I mean, hallo.', p[0] + 10, p[1] - 330, t, lt0('s5'), lt1('s5') + .3, tail=(-.2, 1), size=44)
    return finish(fr)
def sc_east(t):  # far east: about 78,000 German speakers, Belgian since 1920
    te, t78, tge, t20 = wt('s6', 'east'), wt('s6', 'seventy-eight'), wt('s6', 'german'), wt('s6', '1920')
    cam = ckeys(t, [(T_S6, (4.6, 50.7, 330.)), (te, (5.6, 50.55, 380.)), (te + .9, (5.95, 50.45, 560.)), (T_S8, (5.9, 50.45, 600.))])
    fr, s, c = mapframe(cam); borders(c, cam, .35)
    g = eo((t - te) / .4)
    region(c, cam, FLA, YEL, lift=.6, outline='#6b4a08'); region(c, cam, BRU, PUR, lift=.8, outline='#ffffff')
    region(c, cam, WAL, RED, lift=.6, outline='#5a1410')
    region(c, cam, GER, RED, a=1 - g, lift=.6); region(c, cam, GER, TEAL, a=g, lift=.6 + .9 * g, outline='#ffffff', ow=5)
    langline(c, cam, 1., w=10)
    lg = eo((t - te - .1) / .3)
    if t > te: x, y = S(cam, 6.5, 50.95); text(c, 'GERMANY', x, y, 52, '#5a4630', lg * .8, fam=SERIF, shadow=0)
    if t > t78 - .1:
        p = eo((t - t78 + .1) / .8); n = int(round(78000 * p / 1000.)) * 1000
        x, y = S(cam, 5.45, 50.95); text(c, f'~{n:,}', x, y, 104, '#ffffff', eo((t - t78) / .2), fam=SERIF, stroke='#0e3a48', sw=10, shadow=.9)
    if t > tge - .1:
        x, y = S(cam, 5.45, 50.95); nametag(c, 'German', x, y + 95, pop(t, tge))
    if t > t20 - .1: stamp(c, 'BELGIAN SINCE 1920', W / 2, H * .16, eo((t - t20 + .1) / .25), col='#ffffff', size=60, rot=-.06)
    x, y = S(cam, 6.17, 50.55); face(c, x, y, .45, 'neutral' if t < lt0('s7') else 'angry', talking(t, 'GER'), pop(t, te + .2), look=-.6)
    p = char_at(c, cam, 'g_ger', 5.7, 50.3, 340, t, lt0('s7') - .45, bob=.3, flip=True)
    if p: speech(c, 'We exist too, you know.', p[0] - 10, p[1] - 330, t, lt0('s7'), lt1('s7') + .3, tail=(.25, 1), size=44)
    return finish(fr)
def sc_end(t):  # verdict: Brussels is a French-speaking city in Flanders. Agree?
    tb, tfs, tfl, tag = wt('s8', 'brussels'), wt('s8', 'french-speaking'), wt('s8', 'flanders'), wt('s8', 'agree')
    cam = ckeys(t, [(T_S8, (4.4, 50.6, 250.)), (tb, (4.42, 50.62, 270.)), (END, (4.4, 50.7, 300.))])
    fr, s, c = mapframe(cam); borders(c, cam, .3)
    region(c, cam, WAL, RED, lift=.6, outline='#5a1410'); region(c, cam, GER, TEAL, lift=.8, outline='#ffffff', ow=4)
    region(c, cam, FLA, YEL, lift=.6, outline='#ffffff' if t > tfl else '#6b4a08', ow=3 + 3 * eo((t - tfl) / .3))
    hb = 1 + .6 * eo((t - tb) / .3)
    region(c, cam, BRU, PUR, lift=.6 + .8 * eo((t - tb) / .3), outline='#ffffff', ow=5)
    langline(c, cam, 1., w=8)
    xb, yb = S(cam, *C_BRU)
    if t > tb - .1: pin(c, xb, yb, t, pop(t, tb - .1), col='#8a5cc2')
    xf, yf = S(cam, 3.75, 51.08); xw, yw = S(cam, 4.85, 50.15)
    face(c, xf, yf, .6, 'angry' if t > tfl else 'neutral', 0., 1., look=.5)
    face(c, xw, yw, .6, 'smug' if t > tfs else 'neutral', 0., 1., look=-.5)
    char_at(c, cam, 'g_flem', 2.95, 51.12, 230, t, T_S8 - .3, bob=.25)
    char_at(c, cam, 'g_wal', 5.6, 49.95, 230, t, T_S8 - .2, bob=.25, flip=True)
    char_at(c, cam, 'g_bru', 4.75, 50.95, 200, t, tb - .2, bob=.25)
    if t > tfs - .1: text(c, 'FRENCH-SPEAKING city', W / 2, H * .13, 62, '#ffffff', eo((t - tfs) / .3), fam=SERIF, shadow=1., stroke='#3a1e5c', sw=8)
    if t > tfl - .1: text(c, 'in FLANDERS', W / 2, H * .19, 62, '#fff1a8', eo((t - tfl) / .3), fam=SERIF, shadow=1., stroke='#6b4a08', sw=8)
    if t > tag - .1:
        k = pop(t, tag - .1); text(c, '?', W * .2, H * .64 + 10 * math.sin(t * 5), 240, '#ffffff', min(1, k), fam=SERIF, k=k, shadow=1., stroke='#3a1e5c', sw=12)
    return finish(fr)
TL = [(0.0, sc_open, None), (T_S1, sc_split, None), (T_S4, sc_bxl, None), (T_S6, sc_east, 'whip'), (T_S8, sc_end, 'whip')]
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
        os.makedirs(f'{ROOT}/st', exist_ok=True)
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
