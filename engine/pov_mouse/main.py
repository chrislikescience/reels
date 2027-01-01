"""1 minute in the life of a harvest mouse. Everything that is touched is simulated from where the feet are."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from env import *; import mouse, flower, spider, wheat, owl, mice
def make(bee, out, parts=None):
    t0 = time.time(); log = lambda *a: print('##', round(time.time() - t0), *a, flush=True); s, cam = start(bee); SUN = (.50, -.42); sn = sun('Sun', *SUN, 5.5, (1, .76, .47)); dS = A(math.sin(SUN[1]) * math.cos(SUN[0]), math.cos(SUN[1]) * math.cos(SUN[0]), math.sin(SUN[0])); f = np.arange(NF); P = np.zeros((NF, 3)); FW = np.tile(A(0, 1., 0), (NF, 1)); RL = np.zeros(NF); paw = {t: [np.zeros((NF, 3)), np.tile(A(0, 0, 1.), (NF, 1)), np.zeros(NF), np.tile(A(0, 1., 0), (NF, 1)), np.full(NF, .2)] for t in 'LR'}; UP = np.tile(A(0, 0, 1.), (NF, 1)); touch = {-1: np.zeros(NF), 1: np.zeros(NF)}; Z = lambda a, b: slice(a, b); rng = np.random.default_rng(11); M = mouse.build('MOUSE'); pc = lambda n: os.path.join(out, n + '.pc2')
    def setp(a, b, pw):
        for t in 'LR':
            for k in range(5): paw[t][k][a:b] = pw[t][k]
    def air(a, b, fwd=2.5, sp=.75, dn=.9):      # paws stretched out while flying
        R = look(FW[a:b], RL[a:b], UP[a:b])
        for sg, t in ((-1, 'L'), (1, 'R')): n = b - a; q = P[a:b] + R[:, :, 1] * fwd + R[:, :, 0] * sg * sp - R[:, :, 2] * (dn + .12 * np.sin(np.arange(n) * .9 + sg))[:, None]; paw[t][0][a:b] = q; paw[t][1][a:b] = R[:, :, 2]; paw[t][2][a:b] = 0; paw[t][3][a:b] = R[:, :, 1]; paw[t][4][a:b] = .12
    class Flat:
        def __init__(s, zf, off=(0, 0, 0)): s.zf, s.off = zf, A(*off)
        def project(s, p, i): return p[:2].copy()
        def at(s, q, j): n = len(j); return np.tile(A(q[0], q[1], s.zf(q[0], q[1])), (n, 1)), np.tile(A(0, 0, 1.), (n, 1))
    def dent(V, hits, pw, a, F, dep, rad, freq=4., z=.3):
        """soft ground: every footfall presses a bowl with a raised rim, then it slowly recovers"""
        D = np.zeros((F, len(V)), np.float32)
        for t, k, q0, q1, c in hits:
            if q1 <= q0: continue
            d2 = ((V[:, :2] - c[:2] - A(0, .15)) ** 2).sum(1) / rad ** 2
            if d2.min() > 9: continue
            g = (-np.exp(-d2) + .28 * np.exp(-(np.sqrt(d2) - 1.75) ** 2 * 5)) * dep; e = np.zeros(F); e[q0:q1] = pw[t][2][q0:q1]; e = spring(e, freq, z); D += np.float32(e[:, None] * g[None])
        return D
    # ------------------------------------------------ nest
    N0 = A(3000, 0, 0); FL = 2.35; c = 'NEST'; straw = mat('straw', (.66, .47, .18), .55, tr=.25, col2=(.48, .33, .11), ns=.6); dk = mat('strawd', (.30, .20, .08), .7, tr=.15); b = Build(); CZ = 1.9; RN = A(6.3, 6.6, 4.9)
    hole = nrm(A(0, 1, .02))
    for i in range(2300):
        a = nrm(rng.normal(0, 1, 3)); t = nrm(np.cross(a, rng.normal(0, 1, 3))); ln = rng.uniform(.35, .95); q = np.linspace(-ln, ln, 9)[:, None]; D = nrm(a * np.cos(q) + t * np.sin(q)); D = nrm(D + .05 * np.sin(q * 9 + i) * np.cross(a, t)); lay = rng.random(); R_ = RN * (1 + .16 * lay); pt = D * R_ + A(0, 0, CZ); e = np.linalg.norm(pt[:, [0, 2]] - A(0, CZ + .2), axis=1); in_ = (pt[:, 1] > 3.) & (e < 1.75)
        if in_.any(): push = np.where(pt[:, 1:2] > 3., np.maximum(0, 1.85 - e)[:, None], 0) * nrm(np.c_[pt[:, 0], 0 * e, pt[:, 2] - CZ - .2]); pt = pt + push
        b.tube(pt + N0, rng.uniform(.045, .085), 4, 0 if lay < .75 else 1, rng.uniform(.75, 1.25), (1, .55))
    nest = b.obj('NestBall', [straw, dk], c)
    x = np.linspace(-6.2, 6.2, 91); gx, gy = np.meshgrid(x, x * 1.15, indexing='ij'); fz = lambda x, y: .05 * np.sin(np.asarray(x) * 2.1) + .05 * np.cos(np.asarray(y) * 1.7) + .030 * (np.asarray(x) ** 2) + .012 * np.asarray(y) ** 2; G = np.stack([gx, gy, fz(gx, gy)], -1).reshape(-1, 3); i = np.arange(90)[:, None] * 91; j = np.arange(90)[None]; GQ = np.stack([i + j, i + 91 + j, i + 92 + j, i + j + 1], -1).reshape(-1, 4); n = 7000; rt = np.c_[rng.uniform(-5.9, 5.9, n), rng.uniform(-6, 6, n), np.zeros(n)]; rt[:, 2] = fz(rt[:, 0], rt[:, 1]); SV, SQ, ST, SC = fur(rt, np.tile(A(0, 0, 1.), (n, 1)), nrm(rng.normal(0, 1, (n, 3)) * A(1, 1, .1)), rng.uniform(.5, 1.5, n), .035, A(1.15, 1.1, .9), rng, .90, .02); BV = np.vstack([G, SV]); bed = mesh('NestBed', BV + N0, [np.vstack([GQ, SQ + len(G)]), ST + len(G)], straw, c, attr=np.vstack([np.full((len(G), 3), .55), SC]))
    b = Build(); loose = []                                     # fringe over the way out, pushed aside by the head
    for i in range(150): a = rng.uniform(0, 6.28); r0 = rng.uniform(1.5, 2.0); p0 = A(math.cos(a) * r0, 5.5 + rng.uniform(-.5, .5), CZ + .2 + math.sin(a) * r0); d = nrm(A(-math.cos(a) + rng.uniform(-.7, .7), rng.uniform(-.25, .25), -math.sin(a) + rng.uniform(-.7, .7))); q = np.linspace(0, 1, 12)[:, None]; b.tube(p0 + d * q * rng.uniform(1.3, 2.6) + A(0, .25, 0) * q ** 2, .05 * (1 - .6 * q[:, 0]), 4, 0, rng.uniform(.8, 1.3), (1, .5)); loose.append(np.r_[np.repeat(q[:, 0], 4), 0, 1])
    fr = b.obj('NestFringe', [straw], c); FrV = np.vstack(b.V); loose = np.concatenate(loose)
    def nestshot(a, e, yk, fwk, xk=None):
        n = e - a; g = np.arange(n); y = key(g, yk); xx = key(g, xk) if xk else 0 * y; P[a:e] = np.stack([xx, y, fz(xx, y) + FL + .05 * np.sin(g / FPS * 7)], 1) + N0; FW[a:e] = nrm(key(g, fwk)); pw, hits = mouse.gait(P[a:e], look(FW[a:e]), Flat(lambda x, y: fz(x - N0[0], y)), stride=2.1); hits = [(t, k, q0, q1, cc - N0[:2]) for t, k, q0, q1, cc in hits]
        for t in 'LR': pw[t][0][:, 2] -= .30 * pw[t][2]
        setp(a, e, pw); return pw, hits
    E1 = 126; pw, hits = nestshot(0, E1, [(0, -3.2), (30, -3.0), (74, .2), (108, 4.3), (126, 7.2)], [(0, (.42, 1, -.14)), (22, (.40, 1, -.14)), (44, (-.25, 1, -.22)), (70, (0, 1, -.05)), (126, (0, 1, .04))], [(0, -.9), (40, -1.2), (75, -.9), (100, 0), (126, 0)]); D = dent(BV, hits, pw, 0, E1, .42, .55, 3.2, .45); X = np.repeat((BV + N0)[None].astype(np.float32), E1, 0); X[:, :, 2] += D; pc2(bed, X, 1, pc('bed1')); head = P[:E1] - N0 + FW[:E1] * .9 - A(0, 0, .35); Xf = np.zeros((E1, len(FrV), 3))
    for i in range(E1): d = FrV - head[i]; dx = d[:, [0, 2]]; r = np.linalg.norm(dx, axis=1) + 1e-6; w = np.exp(-np.maximum(0, d[:, 1]) ** 2 / .5) * (d[:, 1] > -2.5 * 1); m_ = np.maximum(0, 1.55 - r) * w * loose ** .6; Xf[i, :, 0] = dx[:, 0] / r * m_; Xf[i, :, 2] = dx[:, 1] / r * m_; Xf[i, :, 1] = m_ * .6
    Xf = spring(Xf, 5., .3); pc2(fr, (Xf + FrV + N0).astype(np.float32), 1, pc('fringe')); touch[-1][84:124] = touch[1][84:124] = key(np.arange(84, 124), [(84, 0), (100, .8), (118, .7), (123, 0)])
    sibs = [mice.build('NEST', 'SibA', 3), mice.build('NEST', 'SibB', 9)]; n1 = NF - 1062; ff = np.r_[np.arange(0, E1), np.arange(1062, NF)]; log('nest')
    # ------------------------------------------------ stalk climb
    a, J1, e = E1, 297, 400; n = e - a; g = np.arange(a, e); sl = key(g, [(a, 47), (150, 49.), (190, 58), (240, 72), (275, 82.5), (290, 85.2), (297, 86.5), (e, 86.5)]); tg = .22 + 1.08 * (sl / 86.) ** 3; tg = np.where(g >= J1, .05, tg); step = .020 * np.sin(np.cumsum(np.gradient(sl)) / 2.3 * 2 * math.pi) * (g < J1); HT = spring(tg + step, 1.15, .13); HT[g >= J1] = spring(np.r_[HT[g < J1][-1], np.full((g >= J1).sum() - 1, .05)], 1.9, .09); hero = wheat.Hero(np.clip(HT, .0, 1.6), sl, 'TOP'); hero.rig.pose(hero.J, None, a + 1); k = J1 - a; jj = np.arange(k); p0, t_, n_ = hero.frame(sl[:k], jj); ah = hero.ang(sl[:k], jj); P[a:J1] = p0 + n_ * 1.95 - t_ * .2; mix = key(g[:k], [(a, .62), (200, .40), (262, .12), (J1, .05)])[:, None]; FW[a:J1] = nrm(t_ * (1 - mix) + A(0, 1, -.05) * mix - n_ * .26 + np.stack([key(g[:k], [(a, .0), (165, .30), (205, -.30), (245, .22), (280, 0), (J1, 0)]), 0 * ah, 0 * ah], 1)); RL[a:J1] = .10 * np.sin(np.cumsum(np.gradient(sl[:k])) / 2.3 * math.pi)
    pw, _ = mouse.gait(P[a:J1], look(FW[a:J1]), hero, stride=2.6, ahead=1.9, wide=.3, lift=.45)
    for t in 'LR': pw[t][3] = t_ + 0; pw[t][4] = pw[t][4] + .30
    setp(a, J1, pw); E = hero.pt(np.full(1, 90.), np.array([J1 - a - 2]))[0]; log('hero', E, 'end angle', HT[k - 1])
    # ------------------------------------------------ flower
    X0 = flower.petals_rest(); SF = flower.Surf(X0); C = A(0, E[1] + 8.6, E[2] - 2.6); L0, L1_ = 312, 744; a, e = 300, 790; n = e - a; g = np.arange(a, e); ld = ((g >= L0) & (g < L1_)).astype(float); q = spring(ld, 1.25, .17); drop, tilt = -2.6 * q, .15 * q; sw = .012 * np.sin(g / FPS * 2.2); ct, st = np.cos(tilt), np.sin(tilt); O = np.zeros((n, 3, 3)); O[:, 0, 0] = 1; O[:, 1, 1] = ct; O[:, 1, 2] = -st; O[:, 2, 1] = st; O[:, 2, 2] = ct; Ot = C + np.stack([sw * 20, -.9 * q, drop], 1); gl = key(g, [(a, 0), (e, 0)]); cy = key(g, [(a, -10.5), (L0, -9.0), (345, -7.2), (440, -7.1), (464, -7.5), (505, -7.5), (530, -7.1), (670, -7.1), (700, -7.3), (e, -7.3)]); cx = key(g, [(a, .2), (L0, 0), (400, .1), (470, -.3), (530, -.35), (e, -.2)]); sag = -.45 * q; loc = np.stack([cx, cy, SF.z(cx, cy * 0 - 5.5) + FL + .25 + sag + .05 * np.sin(g / FPS * 8) + key(g, [(a, 0), (370, 0), (400, .75), (495, .75), (520, 0), (e, 0)])], 1); W3 = lambda v, j=slice(None): Ot[j] + np.einsum('fij,fj->fi', O[j], v); PF = W3(loc); lf = key(g, [(a, (0, 1, -.5)), (L0 + 6, (0, 1, -.50)), (350, (.15, 1, -.22)), (380, (.60, 1, -.42)), (435, (.56, 1, -.72)), (458, (.48, 1, -.66)), (480, (.48, 1, -.42)), (500, (.75, 1, -.22)), (528, (-.55, 1, -.25)), (650, (-.42, 1, -.25)), (668, (-.3, 1, -.05)), (682, (-.42, 1, .42)), (720, (-.42, 1, .46)), (e, (-.42, 1, .3))]); FF = np.einsum('fij,fj->fi', O, lf); m = slice(L0, L1_); k = slice(L0 - a, L1_ - a); P[m] = PF[k]; FW[m] = FF[k]
    class FS:
        def project(s, p, i): return p[:2].copy()
        def at(s, c_, j): nn = len(j); xx, yy = np.full(nn, c_[0]), np.full(nn, c_[1]); return np.c_[xx, yy, SF.z(xx, yy)], SF.nor(xx, yy)
    yawloc = np.tile(A(0, 1, -.35), (n, 1)); pw, hits = mouse.gait(loc, look(yawloc), FS(), stride=2.2, ahead=2.5, wide=.9); alive = ((g >= L0) & (g < L1_)).astype(float); H_on = sm(g, 528, 540) * (1 - sm(g, 664, 674))
    for t in 'LR': pw[t][2] = pw[t][2] * alive * (1 - H_on); o_ = pw[t][0]; imp = 1 + .9 * np.exp(-np.maximum(0, g - L0) / 5.) * (g >= L0); o_[:, 2] -= SF.sink(o_[:, 0], o_[:, 1]) * pw[t][2] * 1.15 * imp
    SP = spider.build('SPIDER'); sp = np.stack([key(g, [(a, 9.2), (345, 8.2), (372, 6.6), (400, 5.0), (430, 3.3), (455, 2.45), (490, 2.4), (502, 9.5), (516, 15), (e, 15)]), key(g, [(a, 2.2), (345, 1.0), (372, -1.2), (400, -2.9), (430, -3.7), (455, -3.75), (490, -3.75), (502, -2), (516, -1), (e, -1)])], 1); yw = key(g, [(a, 2.6), (345, 2.7), (400, 2.15), (436, 2.1), (456, 2.5), (490, 2.5), (500, 1.2), (e, 1.2)]); rear = key(g, [(a, 0), (462, 0), (470, 1), (484, 1), (490, .2), (494, 0), (e, 0)]); ar = key(g, [(a, 0), (490, 0), (497, 2.6), (506, 3.5), (516, -3), (e, -30)]); tips, tl = spider.animate(SP, sp, yw, SF, a + 1, rear=rear, air=ar)
    emp = bpy.data.objects.new('FlowerRoot', None); coll('FLOWER').objects.link(emp); move(emp, Ot, O, a + 1); CL = flower.Petals(X0); out_ = np.zeros((n, X0[..., 0].size, 3), np.float32); off = np.zeros(8)
    for i in range(n):
        cols = []
        for t in 'LR':
            p = pw[t][0]
            if pw[t][2][i] > 0 or pw[t][2][max(0, i - 1)] > 0:
                for d, r in ((A(0, 0, .25), .36), (A(0, .42, .1), .24), (A(.2, .3, .1), .2), (A(-.2, .3, .1), .2)): cols.append((p[max(0, i - 1)] + d, p[i] + d, r))
        for z in range(8):
            if g[i] < 505: cols.append((tips[max(0, i - 1), z] + A(0, 0, .03), tips[i, z] + A(0, 0, .03), .12))
        gust = None
        if g[i] > 705: gust = A(0, -1, -.35) * 260 * sm(g[i], 705, 738) * (1 - .7 * sm(g[i], 752, 765)) * (1 + .5 * math.sin(i * 2.1)) * np.linspace(0, 1, X0.shape[1])[None, :, None, None]
        out_[i] = CL.step(cols, wind=gust).reshape(-1, 3)
    pet, disc = flower.build(X0, 'FLOWER'); pc2(pet, out_, a + 1, pc('petals')); dr = (X0.reshape(-1, 3)[None, :, 2] - out_[..., 2]); log('petal sag cm: max', dr.max(), 'under spider', dr[455 - a].max())
    for ob in (pet, disc, SP['rig'].o, *SP['objs']): ob.parent = emp
    b = Build(); gz = np.linspace(0, 1, 30)[:, None]; b.tube(np.array([A(0, 0, -1)]) * (gz * C[2]) + A(0, 1, 0) * gz ** 2 * 6, .36 + .1 * gz[:, 0], 12, 0); stem = b.obj('FlowerStem', [flower.mats()[3]], 'FLOWER'); stem.parent = emp
    R_ = look(FW[m]); PP = P[m]
    for sg, t in ((-1, 'L'), (1, 'R')):      # hands reach for the ear, pull a grain, hold it at the mouth
        w_ = W3(pw[t][0])[k]; Nn = np.einsum('fij,fj->fi', O[k], pw[t][1][k]); u_ = key(g[k], [(L0, (-.15, 2.35, -.55)), (541, (-.15, 2.35, -.55)), (553, (-.15, 2.15, -.62)), (562, (-.02, 1.62, -1.22)), (e, (-.02, 1.62, -1.22))]); nib = np.sin(g[k] / FPS * 2 * math.pi * 5) * .045 * (g[k] > 565); tr_ = PP + R_[:, :, 0] * (u_[:, 0] + sg * .17)[:, None] + R_[:, :, 1] * (u_[:, 1])[:, None] + R_[:, :, 2] * (u_[:, 2] + nib)[:, None]; h_ = H_on[k][:, None]; pos = w_ * (1 - h_) + tr_ * h_ + R_[:, :, 2] * (np.sin(np.pi * h_) * .5); paw[t][0][m] = pos; paw[t][1][m] = nrm(Nn * (1 - h_) + (R_[:, :, 0] * sg * .9 + R_[:, :, 2] * .35 - R_[:, :, 1] * .35) * h_); paw[t][2][m] = pw[t][2][k]; paw[t][3][m] = nrm(np.einsum('fij,fj->fi', O[k], np.tile(A(0, 1, 0), (k.stop - k.start, 1))) * (1 - h_) + (R_[:, :, 1] * .55 + R_[:, :, 2] * .75 - R_[:, :, 0] * sg * .30) * h_); paw[t][4][m] = pw[t][4][k] * (1 - h_[:, 0]) + .62 * h_[:, 0]
    mw = wheat.M_(); b = Build(); q = np.linspace(0, 1, 30)[:, None]; i0 = 548 - L0; tipw = PP[i0] + R_[i0] @ A(-.30, 2.55, -.15); base = tipw + R_[i0] @ A(-7.5, 7.0, 6.5); mid = tipw + R_[i0] @ A(-2.6, 3.6, 6.3); cv = base * (1 - q) ** 2 + 2 * q * (1 - q) * mid + tipw * q ** 2; dv = nrm(tipw - mid); stp = tipw - dv * 6.; cv = base * (1 - q) ** 2 + 2 * q * (1 - q) * (mid - dv * 3) + stp * q ** 2; b.tube(cv - base, np.linspace(.17, .12, 30), 10, 0); wheat.ear(b, stp - base, dv, 8., 0, np.random.default_rng(12)); sn_ = b.obj('SnackEar', [mw['stem'], mw['ear'], mw['awn'], mw['leaf']], 'FLOWER'); gg = np.arange(L0 - 12, e); pull = spring(np.where((gg >= 541) & (gg < 556), .085, 0) + .010 * np.sin(gg / FPS * 3), 2.1, .07) + .0; ax = nrm(R_[i0][:, 0]); K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); RS = np.eye(3) + np.sin(pull)[:, None, None] * K_ + (1 - np.cos(pull))[:, None, None] * (K_ @ K_); fol = np.zeros((len(gg), 3)); ix = np.clip(gg - a, 0, n - 1); fol = Ot[ix] - Ot[i0 + L0 - a]; move(sn_, base + fol * .0 + A(0, 0, 9) * (1 - sm(gg, 500, 530))[:, None] * 1.2 + A(-9, 0, 0) * (1 - sm(gg, 500, 530))[:, None] + A(-10, 7, 9) * sm(gg, 572, 612)[:, None], RS, L0 - 12 + 1); show(sn_, 498, 625)
    b = Build(); u = np.linspace(0, 1, 9); b.tube(np.stack([0 * u, 0 * u, (u - .5) * .72], 1), .17 * np.sin(np.clip(u * .96 + .02, 0, 1) * math.pi) ** .6, 12, 0); grain = b.obj('Grain', [mat('grain', (.80, .50, .16), .35, sss=.15, coat=.2)], 'MOUSE'); hm = lambda i: (paw['L'][0][i] + paw['R'][0][i]) / 2; GP = np.zeros((NF, 3)); gi = np.arange(553, 744); GP[gi] = np.array([hm(i) for i in gi]) + FW[gi] * .12; GP[690:760] = GP[690] + A(0, 0, -1) * (np.arange(70)[:, None] * .05) ** 2 * 9; log('flower')
    # ------------------------------------------------ owl out of the sun, fall
    a, e = L1_, 790; n = e - a; g = np.arange(a, e); pA = P[L1_ - 1]; G0 = A(C[0] - 9, C[1] + 9, FL); P[a:e] = key(g, [(a - 1, pA), (a + 4, pA + A(-2.5, 2.0, 1.4)), (a + 10, pA + A(-6, 5.5, -2.5)), (776, G0 * A(1, 1, 0) + A(0, -4, 17)), (784, G0 * A(1, 1, 0) + A(0, 0, 1.6)), (e, G0 + A(0, 2.2, 0))]); P[a:e, 2] = np.where(g < 784, np.interp(g, [a, a + 5, 784], [pA[2], pA[2] + 1.2, 1.5]) - 0 + (key(g, [(a, 0), (a + 12, 4), (770, 7), (784, 0), (e, 0)])), P[a:e, 2]); FW[a:e] = nrm(key(g, [(a, FW[a - 1]), (a + 5, (-.9, .8, .1)), (a + 12, (-.55, .7, -1.0)), (772, (-.1, .8, -1.1)), (784, (0, 1, -.55)), (e, (0, 1, -.12))])); RL[a:e] = key(g, [(a, 0), (a + 9, -.55), (772, .3), (784, .05), (e, 0)])
    # jump from the ear to the flower
    a, e = J1, L0; g = np.arange(a, e); u = ((g - a) / (e - a))[:, None]; P[a:e] = P[a - 1] * (1 - u) + P[e] * u + A(0, 0, 1) * (4 * u * (1 - u)) * 2.0; FW[a:e] = nrm(FW[a - 1] * (1 - sm(u)) + FW[e] * sm(u) + A(0, 0, .15) * 4 * u * (1 - u))
    # ------------------------------------------------ ground run
    a, e = 790, 986; g = np.arange(a, e); n = e - a; x0, y0 = P[a - 1, 0], P[a - 1, 1]; kx = [(a - 1, 0), (815, 2.2), (840, -2.0), (858, .2), (869, 1.0), (880, -4.8), (890, -7.0), (908, -3.0), (928, -5.0), (938, -6.2), (950, -9.5), (968, -8.0), (e, -8.)]; ky = [(a - 1, 0), (800, 6), (840, 41), (862, 61), (868, 63.5), (876, 68), (895, 86), (935, 125), (968, 160), (980, 173), (e, 179)]; px = lambda g_: x0 + key(g_, kx); py = lambda g_: y0 + key(g_, ky); gd = np.r_[0, np.cumsum(np.hypot(np.diff(px(g)), np.diff(py(g))))]; bob = np.abs(np.sin(gd / 6.5 * math.pi)) * .55; P[a:e] = np.stack([px(g), py(g), FL - .25 + bob + .05 * np.sin(g)], 1); v = np.stack([np.gradient(px(g)), np.gradient(py(g))], 1); v = np.stack([spring(v[:, 0], 4, .8), spring(v[:, 1], 4, .9)], 1); pit = key(g, [(a, -.12), (845, -.10), (858, .22), (866, .05), (874, -.18), (925, -.08), (936, .12), (946, -.05), (e, -.06)]); FW[a:e] = nrm(np.c_[v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-6), pit - .05 * np.cos(gd / 6.5 * 2 * math.pi)]); RL[a:e] = np.clip(-np.gradient(np.arctan2(v[:, 0], v[:, 1])) * 3.5, -.45, .45); ROFF = .0
    pw, hits = mouse.gait(P[a:e], look(nrm(FW[a:e] * A(1, 1, 0))), Flat(lambda x, y: 0.), stride=6.5, ahead=3.1, wide=.62, duty=.42, lift=1.0, phase=.3)
    for t in 'LR': pw[t][0][:, 2] -= .10 * pw[t][2]
    setp(a, e, pw); S1 = A(px([870])[0] + 1.9, py([870])[0] + 6.6); S2_ = A(px([941])[0] + 2.6, py([941])[0] + 6.2); soilm = mat('soil2', (.105, .060, .033), .95, bump=1., bs=2.2, col2=(.20, .122, .068), ns=.35, attr=False); x = np.arange(x0 - 30, x0 + 30.01, .55); y = np.arange(y0 - 12, y0 + 195, .55); gx, gy = np.meshgrid(x, y, indexing='ij'); nz = lambda x, y: .22 * np.sin(x * .9 + 1.3 * np.sin(y * .5)) * np.sin(y * .8) + .11 * np.sin(x * 2.3 + y * 1.1) * np.sin(y * 2.9 - x * .7); pd = np.min(np.hypot(gx[..., None] - px(g)[None, None, ::4], gy[..., None] - py(g)[None, None, ::4]), -1); base = nz(gx, gy) * np.clip((pd - .6) / 2.5, .18, 1) + rng.normal(0, .035, gx.shape); V = np.stack([gx, gy, base], -1).reshape(-1, 3); nx, ny = gx.shape; i = np.arange(nx - 1)[:, None] * ny; j = np.arange(ny - 1)[None]; so = mesh('Soil', V, [np.stack([i + j, i + ny + j, i + ny + j + 1, i + j + 1], -1).reshape(-1, 4)], soilm, 'GROUND'); so.shape_key_add(name='Basis')
    def sk(name, dz, fr_, ramp=2):
        kb = so.shape_key_add(name=name); W_ = V.copy(); W_[:, 2] += dz; kb.data.foreach_set('co', W_.astype(np.float32).ravel()); vals = np.interp(np.arange(1, NF + 1), [fr_, fr_ + ramp], [0, 1]); curves(so.data.shape_keys, [(f'key_blocks["{name}"].value', 0, vals)])
    def crater(c_):       # four toes dig in, the middle heaves up
        dz = np.zeros(len(V)); d = V[:, :2] - c_
        for an in (-.55, 0, .55, math.pi): q = A(math.sin(an), -math.cos(an)); u = np.clip(d @ q, .2, 3.9); r = np.linalg.norm(d - u[:, None] * q, axis=1); dz += -.75 * np.exp(-(r / .55) ** 2) + .24 * np.exp(-((r - 1.25) / .45) ** 2)
        return dz
    for c_, f0 in ((S1, 869), (S2_, 940)): w_ = .62 * np.clip(np.minimum((g - f0 + 8) / 7., (f0 + 9 - g) / 8.), 0, 1)[:, None]; w_ = sm(w_) * .62; FW[a:e] = nrm(FW[a:e] * (1 - w_) + nrm(A(*c_, .8) - P[a:e]) * w_)
    sk('claw1', crater(S1), 871); sk('claw2', crater(S2_), 942); vis = [h for h in hits if h[3] > h[2]]
    for z in range(0, len(vis), 5):
        dz = np.zeros(len(V))
        for h in vis[z:z + 5]: r2 = ((V[:, :2] - h[4] - A(0, .2)) ** 2).sum(1); dz += -.20 * np.exp(-r2 / .32) + .06 * np.exp(-(np.sqrt(r2) - 1.) ** 2 / .1)
        sk(f'paw{z}', dz, a + 1 + vis[z][2], 2)
    pl = mesh('SoilFar', A((-2500, -2500, -.5), (2500, -2500, -.5), (2500, 2500, -.5), (-2500, 2500, -.5)), [A((0, 1, 2, 3)).astype(int).reshape(1, 4)], soilm, 'FAR'); cl = Build(); cl.ball((0, 0, 0), (1, .8, .7), 0, nu=8, nv=6); cm = cl.obj('Clod', [soilm], 'GROUND'); cm.data.vertices.foreach_get; co = np.array([v.co for v in cm.data.vertices]); co *= rng.uniform(.8, 1.2, (len(co), 1)); cm.data.vertices.foreach_set('co', co.astype(np.float32).ravel()); cm.hide_render = True
    for (c_, f0) in ((S1, 870), (S2_, 941)):      # thrown dirt: ballistic, one bounce
        for z in range(75):
            o = bpy.data.objects.new('clod', cm.data); coll('GROUND').objects.link(o); an = rng.uniform(0, 6.28); sp_ = rng.uniform(8, 42); v0 = A(math.cos(an) * sp_, math.sin(an) * sp_, rng.uniform(25, 95)); p = A(*(c_ + rng.normal(0, 1.1, 2)), .1); T_ = 46; Q = np.zeros((T_, 3)); w0 = nrm(rng.normal(0, 1, 3)); rr = rng.uniform(.06, .34) ** 1.0
            for i in range(T_):
                Q[i] = p; v0 = v0 + A(0, 0, -260) / FPS; p = p + v0 / FPS
                if p[2] < rr * .5: p[2] = rr * .5; v0 = v0 * A(.35, .35, -.25)
            o.scale = (rr,) * 3; move(o, Q, np.array([Quaternion(w0, i * rng.uniform(.5, .52)).to_matrix() for i in range(T_)]), f0 + 1); show(o, f0 + 1, 990)
    # stalks around the run
    N_ = 520; cand = np.c_[rng.uniform(x0 - 30, x0 + 26, 9000), rng.uniform(y0 - 14, y0 + 192, 9000)]; gp = np.stack([px(g), py(g)], 1); dd = np.array([np.min(np.hypot(*(gp - q).T)) for q in cand]); near = np.minimum(np.hypot(*(cand - S1).T), np.hypot(*(cand - S2_).T)); ok = (dd > 1.15) & (near > 3.4) & ~((np.abs(cand[:, 0] - P[985, 0]) < 4.5) & (cand[:, 1] > P[985, 1] - 20)); cand, dd = cand[ok], dd[ok]; keep = []
    for z, q in enumerate(cand):
        if rng.random() > (.95 if dd[z] < 9 else .55): continue
        if all((q[0] - r[0]) ** 2 + (q[1] - r[1]) ** 2 > 5.2 for r in keep): keep.append(q)
        if len(keep) >= N_: break
    keep = np.array(keep); G1, G2 = 742, 988; st_ = wheat.Stand('Stand', keep, rng.uniform(54, 70, len(keep)), 'GROUND', 5, 1, 2)
    # owl path: dive out of the sun, then two strikes
    OW = owl.build('OWL'); OP = np.zeros((NF, 3)); OF = np.tile(A(0, -1., 0), (NF, 1)); g = np.arange(NF); cm_ = P[L1_ - 1]; dist = key(g, [(0, 900), (664, 900), (684, 520), (715, 235), (735, 85), (744, 34), (752, 26), (770, 130), (800, 500), (NF, 900)]); OP[:] = cm_ + dS * dist[:, None] + A(0, 0, 13) * np.clip(1 - dist / 200, 0, 1)[:, None]; OF[:] = -dS; c1, c2 = A(*S1, 0), A(*S2_, 0); s1 = slice(846, 912); s2 = slice(922, 975); gg = g[s1]; OP[s1] = key(gg, [(846, c1 + A(40, 75, 70)), (860, c1 + A(12, 26, 34)), (869, c1 + A(1, 9, 13.5)), (874, c1 + A(0, 8, 11.5)), (886, c1 + A(3, 6, 17)), (911, c1 + A(25, -20, 75))]); OF[s1] = nrm(key(gg, [(846, (-.4, -.8, -.6)), (866, (-.1, -1, -.25)), (890, (-.1, -1, .2)), (911, (.2, -1, .6))])); gg = g[s2]; OP[s2] = key(gg, [(922, c2 + A(45, 40, 65)), (934, c2 + A(14, 18, 27)), (941, c2 + A(5, 8, 13)), (947, c2 + A(4, 7.5, 11.5)), (958, c2 + A(8, 4, 18)), (974, c2 + A(25, -5, 70))]); OF[s2] = nrm(key(gg, [(922, (-.7, -.7, -.5)), (940, (-.45, -1, -.2)), (958, (-.4, -1, .2)), (974, (-.2, -1, .6))])); flap = .25 + .75 * np.sin(g / FPS * 2 * math.pi * 3.1); flap = np.where((g > 720) & (g < 760), .75, flap); legf = key(g, [(0, 0), (712, 0), (732, 1), (760, 1), (775, .3), (846, .6), (862, 1), (NF, 1)]); opn = key(g, [(0, 0), (715, 0), (732, 1), (747, 1), (753, 0), (846, .4), (862, 1), (869, 1), (876, .1), (900, .1), (925, .5), (937, 1), (941, 1), (948, .1), (1000, .1), (1008, 1), (1018, .8), (1030, .05), (NF, .1)])
    def strike(c_, f0): z = key(g, [(f0 - 12, 30), (f0, 1.75), (f0 + 1, 1.25), (f0 + 9, 1.35), (f0 + 24, 40)]); h_ = key(g, [(f0 - 12, 14), (f0, 0), (f0 + 9, .0), (f0 + 24, 3)]); return np.stack([c_[0] + 0 * z, c_[1] + h_, z], 1), ((g > f0 - 12) & (g < f0 + 24)).astype(float)
    q1, b1 = strike(S1, 870); q2, b2 = strike(S2_, 941)
    def shove(i):
        fr_ = G1 + i; L_ = [(P[min(fr_, NF - 1)] + FW[min(fr_, NF - 1)] * o - A(0, 0, .4 + h_), r, 1.) for o, h_, r in ((1.2, .2, .55), (0, .5, 1.0), (-2., .8, 1.3))]
        if 846 <= fr_ < 975: L_ += [(OP[fr_] + A(0, 0, -2), 8.5, .8)]; L_ += [(q[fr_] + A(0, 0, 3), 2., 1.) for q, bb in ((q1, b1), (q2, b2)) if bb[fr_]]
        return L_
    gustf = lambda i, XY: A(0, 0) + sum((np.stack([(XY[:, 0] - c_[0]), (XY[:, 1] - c_[1])], 1) * (math.exp(-((G1 + i - f0) / 7.) ** 2) * 9. * np.exp(-((XY - c_) ** 2).sum(1) / 700.) / np.maximum(4, np.hypot(*(XY - c_).T)))[:, None] for c_, f0 in ((S1, 868), (S2_, 939)))); st_.bake(G2 - G1, shove, G1 + 1, pc('stand'), gustf); show(st_.o, G1, G2); log('ground', len(keep), 'stalk push max', np.abs(st_.D).max())
    for sg in (-1, 1):           # whiskers fold when stalks are close
        R9 = look(FW); near_ = np.zeros(NF); 
        for i in range(790, 985): d = keep - P[i, :2]; fo_ = d @ FW[i, :2]; la = d @ R9[i, :2, 0]; z = (fo_ > .3) & (fo_ < 2.6) & (la * sg > 0) & (la * sg < 2.6); near_[i] = (1 - (la * sg)[z].min() / 2.6) if z.any() else 0
        touch[sg] = np.maximum(touch[sg], np.clip(spring(near_, 7, .5), 0, 1))
    HOLE = A(P[985, 0], P[985, 1] + 1.5, 0); b = Build(); th = np.linspace(0, 2 * math.pi, 41)[:-1]; rings = []        # earth bank with the hole
    for r, yb, zs in ((2.3, 9, 0), (2.45, 1.0, 0), (2.9, -.6, .1), (4.2, -1.0, .2), (7., .6, .5), (12, 4.5, .6), (20, 12, -1), (26, 16, -7)): rings.append(np.stack([np.cos(th) * r * 1.0, yb + .5 * np.sin(th * 5 + r), np.maximum(np.sin(th) * r * (1 if r < 5 else .8) + 2.1, -.6) + .25 * np.sin(th * 7 + r * 2)], 1))
    BV_ = np.vstack(rings) + HOLE; i = np.arange(7)[:, None] * 40; j = np.arange(40)[None]; k_ = (j + 1) % 40; bank = mesh('Bank', BV_, [np.stack([i + j, i + k_, i + 40 + k_, i + 40 + j], -1).reshape(-1, 4)], soilm, 'GROUND'); sb_ = bank.modifiers.new('s', 'SUBSURF'); sb_.levels = sb_.render_levels = 2; blk = mat('blk', (0, 0, 0), 1., spec=0, attr=False); b.ball(HOLE + A(0, 8, 2), (3.4, .4, 3.4), 0); b.obj('HoleDark', [blk], 'GROUND')
    for i in range(70): a_ = rng.uniform(.2, 2.95); r = rng.uniform(4, 12); q = np.linspace(0, 1, 8)[:, None]; b = Build() if i == 0 else b; wheat.blade(b, HOLE + A(math.cos(a_) * r, -.9 + max(0, r - 4.5) * .55, math.sin(a_) * r * .8 + 1.9), rng.uniform(3.6, 5.8), rng.uniform(3, 9), rng, 0)
    b.obj('BankGrass', [mat('bgr', (.16, .24, .05), .6, tr=.3)], 'GROUND')
    # ------------------------------------------------ burrow
    B0 = A(3000, 400, 0); a, e = 986, 1062; n = e - a; g_ = np.arange(a, e); th = np.arange(36) * 2 * math.pi / 36; yy = np.linspace(-26, 13, 90); rg_ = []
    for y in yy: r = 2.75 + .9 * np.clip((y - 9) / 4, 0, 1) ** 2 + .25 * np.sin(y * .7); w_ = .22 * np.sin(th * 3 + y * .8) + .14 * np.sin(th * 7 - y * 1.9) + .09 * np.sin(th * 13 + y * 3.1); rg_.append(np.stack([np.cos(th) * (r + w_) * 1.15 + .5 * np.sin(y * .25), y + .25 * np.sin(th * 4), np.maximum(np.sin(th) * (r + w_) + 2.1, .02 * np.sin(th * 20 + y * 5))], 1))
    TV = np.vstack(rg_); i = np.arange(89)[:, None] * 36; j = np.arange(36)[None]; k_ = (j + 1) % 36; tun = mesh('Tunnel', TV + B0, [np.stack([i + j, i + 36 + j, i + 36 + k_, i + k_], -1).reshape(-1, 4)], soilm, 'BURROW'); sb_ = tun.modifiers.new('s', 'SUBSURF'); sb_.levels = sb_.render_levels = 2; tun.shape_key_add(name='Basis'); kb = tun.shape_key_add(name='scrape'); W_ = TV + B0; fl_ = TV[:, 2] < .6; W_[:, 2] -= fl_ * .55 * np.exp(-((np.abs(TV[:, 0]) - .9) / .5) ** 2) * sm(TV[:, 1], 3.2, 4.2) * (1 - sm(TV[:, 1], 9, 11)); kb.data.foreach_set('co', W_.astype(np.float32).ravel()); curves(tun.data.shape_keys, [('key_blocks["scrape"].value', 0, sm(np.arange(1, NF + 1), 1017, 1034))]); pk = mesh('Outside', np.array([(-400, 13.2, -.3), (400, 13.2, -.3), (400, 600, -.3), (-400, 600, -.3)]) + B0, [A(0, 1, 2, 3).astype(int).reshape(1, 4)], soilm, 'BURROW'); b = Build()
    for i in range(46): a_ = rng.uniform(.25, 2.9); y_ = rng.uniform(-4, 12); p_ = B0 + A(math.cos(a_) * 3.1, y_, math.sin(a_) * 2.8 + 2.1); q = np.linspace(0, 1, 9)[:, None]; b.tube(p_ + (A(-math.cos(a_), rng.uniform(-.5, .5), -.8 - math.sin(a_)) * q + A(rng.uniform(-.4, .4), 0, -.5) * q ** 2) * rng.uniform(.3, 1.1), .045 * (1 - .8 * q[:, 0]), 5, 0)
    b.obj('Roots', [mat('root', (.36, .25, .14), .8)], 'BURROW'); yw = key(g_, [(a, 0), (992, 0), (1006, math.pi), (e, math.pi)]); cyb = key(g_, [(a, -.2), (994, -2.6), (1012, -2.2), (1017, -2.9), (1022, -4.3), (1040, -4.6), (e, -4.5)]); pant = np.sin(g_ / FPS * 2 * math.pi * 3.2) * .06; P[a:e] = B0 + np.stack([.25 * np.sin(yw), cyb, FL - .15 + pant], 1); FW[a:e] = nrm(np.stack([np.sin(yw), -np.cos(yw), -.10 + .25 * pant], 1)); pw, hb = mouse.gait(P[a:e], look(FW[a:e]), Flat(lambda x, y: .02), stride=2.4); setp(a, e, pw)
    OP[a:e] = B0 + key(g_, [(a, (3, 60, 30)), (1004, (2, 34, 12)), (1012, (-2, 23, 11)), (1034, (-2, 24, 11)), (1040, (0, 36, 4)), (1046, (2.0, 32.2, -2.2)), (1054, (1.7, 31.6, -2.1)), (e, (6, 50, 20))]); OF[a:e] = nrm(key(g_, [(a, (0, -1, -.2)), (1036, (0, -1, -.1)), (1046, (0, -1, .1)), (e, (0, -1, .1))])); q3 = np.zeros((NF, 3)); q3[a:e] = B0 + key(g_, [(a, (0, 22, 6)), (1008, (.3, 15, 3.4)), (1013, (.1, 6.4, 2.7)), (1016, (.05, 5.6, 1.45)), (1020, (.05, 5.3, 1.3)), (1031, (.25, 8.8, 1.3)), (1036, (.4, 19, 5)), (e, (1, 40, 20))]); b3 = ((g >= 1000) & (g < 1040)).astype(float)
    bR, pR = b1 + b2, b3; tR = (q1 * b1[:, None] + q2 * b2[:, None] + q3 * b3[:, None]); flap = np.where(g >= 1000, .9, flap); OR = look(OF); owl.animate(OW, OP, OR, flap, legf, opn, 1, {'R': (tR, np.clip(bR + b3, 0, 1))}); 
    for ob in OW['objs']: show(ob, 666, 800); 
    hid = np.ones(NF); hid[664:800] = 0; hid[845:912] = 0; hid[921:975] = 0; hid[1002:1060] = 0
    for ob in OW['objs']: ob.animation_data_clear(); curves(ob, [('hide_render', 0, hid), ('hide_viewport', 0, hid)], 1, 'CONSTANT')
    bl = bpy.data.lights.new('burrowfill', 'POINT'); bl.energy = 2000; bl.color = (1, .72, .5); bl.shadow_soft_size = 2.; bo = bpy.data.objects.new('burrowfill', bl); coll('BURROW').objects.link(bo); bo.location = B0 + A(.5, -5.5, 4.0); log('burrow')
    # ------------------------------------------------ home
    a, e = 1062, NF; pw, hits = nestshot(a, e, [(0, -4.1), (26, -2.7), (90, -2.6)], [(0, (0, 1, -.1)), (24, (.30, 1, -.28)), (90, (.30, 1, -.30))]); D = dent(BV, hits, pw, a, e - a, .42, .55, 3.2, .45); b2_ = bed.copy(); b2_.data = bed.data.copy(); coll('NEST2').objects.link(b2_); b2_.modifiers.clear(); b2_.animation_data_clear(); X = np.repeat((BV + N0)[None].astype(np.float32), e - a, 0); X[:, :, 2] += D; pc2(b2_, X, a + 1, pc('bed2')); g_ = np.arange(a, e); R_ = look(FW[a:e]); h = (sm(g_, 1086, 1098))[:, None]
    for sg, t in ((-1, 'L'), (1, 'R')): out__ = key(g_, [(a, 1.75), (1100, 1.8), (1112, 2.5), (1126, 2.5), (1136, 1.9), (e, 1.9)]); tr_ = P[a:e] + R_[:, :, 0] * sg * .19 + R_[:, :, 1] * out__[:, None] - R_[:, :, 2] * key(g_, [(a, 1.15), (1100, 1.1), (1112, 1.05), (e, 1.3)])[:, None]; paw[t][0][a:e] = paw[t][0][a:e] * (1 - h) + tr_ * h; paw[t][1][a:e] = nrm(paw[t][1][a:e] * (1 - h) + (R_[:, :, 0] * sg * .9 + R_[:, :, 2] * .35 - R_[:, :, 1] * .35) * h); paw[t][3][a:e] = nrm(paw[t][3][a:e] * (1 - h) + (R_[:, :, 1] * .7 + R_[:, :, 2] * .5 - R_[:, :, 0] * sg * .3) * h); paw[t][4][a:e] = paw[t][4][a:e] * (1 - h[:, 0]) + .6 * h[:, 0]
    GP[1086:NF] = np.array([hm(i) for i in range(1086, NF)]) + FW[1086:NF] * .12; take = 1122; sz = np.ones(NF); hid = np.ones(NF); hid[553:745] = 0; hid[1086:] = 0; az = g / FPS * 3.; GR_ = np.zeros((NF, 3, 3)); R9 = look(FW); GR_[:] = np.stack([R9[:, :, 2], R9[:, :, 1], -R9[:, :, 0]], -1); sA = np.tile(N0 + A(1.15, 3.3, fz(1.15, 3.3) - .1), (NF, 1)); sA[:200] = N0 + A(3.7, 2.3, .3); sA[1062:] = N0 + key(g[1062:], [(1062, (1.9, 4.2, .1)), (1090, (1.9, 4.2, .1)), (1108, (1.35, 3.75, .05)), (NF, (1.35, 3.75, .05))]); yA = np.full(NF, 2.65); yA[:200] = key(g[:200], [(0, 2.55), (60, 2.55), (199, 2.5)]); hdA = sA[take] * 1; mouthA = sA + np.stack([-np.sin(yA) * 3.4, np.cos(yA) * 3.4, 0 * yA + 1.25], 1); tk = sm(g, 1118, 1128)[:, None]; GP[1086:] = (GP * (1 - tk) + mouthA * tk)[1086:]; move(grain, GP, GR_, 1); curves(grain, [('hide_render', 0, hid), ('hide_viewport', 0, hid)], 1, 'CONSTANT'); mice.animate(sibs[0], sA, yA, hp=np.where(g < 200, .05 + .12 * np.sin(g * .12), key(g, [(0, 0), (1108, .05), (1118, .22), (1130, -.05), (NF, -.1)])), hy=.18 * np.sin(g * .07), seed=1, hands=(mouthA, (g >= 1112).astype(float) * sm(g, 1112, 1122))); mice.animate(sibs[1], np.tile(N0 + A(-4.3, .6, .35), (NF, 1)), np.full(NF, -.9), curl=np.full(NF, .85), hp=np.full(NF, -.25), crouch=np.full(NF, .35), seed=4, breathe=1.6)
    b = Build(); b.ball(N0 + A(0, 0, 2), (9, 10, 8), 0, nu=40, nv=24); dome = b.obj('Dome', [soilm], 'NEST2'); nl = bpy.data.lights.new('nestlamp', 'POINT'); nl.energy = 2600; nl.color = (1, .62, .32); nl.shadow_soft_size = 1.5; no = bpy.data.objects.new('nestlamp', nl); coll('NEST2').objects.link(no); no.location = N0 + A(-1.5, -3.8, 5.0); nl2 = bpy.data.lights.new('nestfill', 'POINT'); nl2.energy = 500; nl2.color = (1, .75, .5); nl2.shadow_soft_size = 2.; no2 = bpy.data.objects.new('nestfill', nl2); coll('NEST').objects.link(no2); no2.location = N0 + A(.5, -3.4, 4.6); show(no2, 1, E1 + 1)
    for o in (bed, fr): show(o, 1, E1 + 4)
    for o in (b2_, dome, no): show(o, 1060, NF + 1)
    air(J1, L0); air(L1_, 790); 
    for t in 'LR':       # no pops where shots meet inside one continuous move
        for q0 in (J1, L0, L1_, 790):
            for c_ in (0, 1, 3): w_ = np.linspace(0, 1, 9)[:, None]; x_ = paw[t][c_]; rel = (x_ - P) if c_ == 0 else x_; seg = rel[q0 - 4] * (1 - w_) + rel[q0 + 4] * w_; x_[q0 - 4:q0 + 5] = seg + (P[q0 - 4:q0 + 5] if c_ == 0 else 0)
    sh = np.zeros(NF); 
    for f0, am in ((L0, .5), (784, 1.), (870, 1.6), (941, 1.5), (1015, 1.3)): sh += am * np.exp(-np.maximum(0, g - f0) / 5.) * (g >= f0)
    wob = lambda k_, r_: noise(g, r_, 20 + k_); PC = P + .035 * np.stack([wob(0, 1.3), wob(1, 1.1), wob(2, 1.7)], 1) + sh[:, None] * .11 * np.stack([wob(3, 11), 0 * sh, wob(4, 12)], 1); R = look(FW + .022 * np.stack([wob(5, 1.2), 0 * sh, wob(6, 1.4)], 1) + sh[:, None] * .035 * np.stack([wob(7, 10), 0 * sh, wob(8, 11)], 1), RL); move(cam, PC, cam_rot(R)); mouse.animate(M, PC, R, paw, touch); log('mouse')
    cam.data.dof.focus_distance = 6; curves(cam.data, [('dof.focus_distance', 0, key(g, [(0, 5), (110, 9), (130, 7), (300, 9), (380, 9), (440, 4.2), (500, 5), (535, 2.9), (660, 2.6), (676, 60), (745, 30), (790, 8), (985, 8), (1000, 8), (1014, 7), (1036, 9), (1044, 16), (1062, 4), (NF, 3.6)]))])
    s.view_settings.exposure = .45; bpy.context.view_layer.update(); curves(s, [('view_settings.exposure', 0, key(g, [(0, 1.05), (108, 1.0), (128, .45), (744, .45), (780, .85), (980, .95), (990, .9), (1060, .9), (1066, .25), (NF, .2)]))])
    gf = bpy.data.lights.new('groundfill', 'POINT'); gf.color = (1, .80, .58); gf.shadow_soft_size = 4.; gfo = bpy.data.objects.new('groundfill', gf); coll('GROUND').objects.link(gfo); move(gfo, P - FW * 7 + A(0, 0, 9)); curves(gf, [('energy', 0, 4500 * sm(g, 768, 784) * (g < 986))])
    # ------------------------------------------------ the field
    seedp = {}; 
    for lod, sz_, cnt, nv_ in ((0, 30, 46, 2), (1, 60, 165, 3), (2, 160, 900, 2)): seedp[lod] = [wheat.patch(f'Pat{lod}{v}', sz_, cnt, lod, 'LIBP', v * 7 + lod, 0. if lod < 2 else 20.) for v in range(nv_)]
    for l_ in seedp.values():
        for o in l_: o.hide_render = True; o.hide_viewport = True
    cn = A(0, C[1]); pn = 0
    def put(lod, x, y, sw=True):
        nonlocal pn; o = bpy.data.objects.new('field', seedp[lod][rng.integers(len(seedp[lod]))].data); coll(f'FIELD{lod}').objects.link(o); th_ = rng.integers(4) * math.pi / 2; ph = x * .02 + y * .03; sa = .022 * np.sin(g / FPS * 2.3 + ph) + .010 * np.sin(g / FPS * 3.7 + ph * 2); gb = 0
        if lod < 2: gb = .30 * sm(g, 712, 742) * (1 - sm(g, 756, 775)) * math.exp(-((x - cn[0]) ** 2 + (y - cn[1]) ** 2) / 9000) * (1 + .4 * np.sin(g * 1.3 + ph))
        R0_ = np.array(Matrix.Rotation(th_, 3, 'Z')); ry, rx = sa, sa * .6 + gb; Rr = np.zeros((NF, 3, 3)); Rr[:, 0, 0] = 1; Rr[:, 1, 1] = 1; Rr[:, 2, 2] = 1; Rr[:, 0, 2] = ry; Rr[:, 2, 0] = -ry; Rr[:, 1, 2] = -rx; Rr[:, 2, 1] = rx; Rr = nrm(Rr, 1)
        if lod < 2: move(o, np.tile(A(x, y, 0), (NF, 1)), Rr @ R0_)
        else: o.location = (x, y, 0); o.rotation_euler[2] = th_
        pn += 1; o.visible_shadow = lod == 0 and not (x0 - 75 < x < x0 + 75 and y > y0 - 45); return o
    for x in np.arange(-90, 91, 30):
        for y in np.arange(-15, 200, 30):
            inrun = x0 - 42 < x < x0 + 40 and y > y0 - 26; spot = abs(x) < 20 and y < C[1] + 20
            if spot: continue
            o = put(0, x + rng.uniform(-4, 4), y); 
            if inrun: show(o, 1, 748)
    for x in np.arange(-330, 331, 60):
        for y in np.arange(-30, 460, 60):
            if abs(x) <= 100 and y < 215: continue
            put(1, x, y)
    for x in np.arange(-1200, 1201, 160):
        for y in np.arange(40, 1700, 160):
            if abs(x) < 370 and y < 500: continue
            put(2, x, y)
    lib = {o.name: o for o in bpy.data.objects if o.name in ('poppy', 'corn', 'daisy')}
    for z in range(190):
        x, y = rng.uniform(-170, 170), rng.uniform(20, 420)
        if (abs(x) < 15 and y < C[1] + 28) or (x0 - 12 < x < x0 + 10 and y > y0 - 10): continue
        k_ = ('poppy', 'poppy', 'corn', 'daisy')[rng.integers(4)]; L_ = lib[k_]; o = L_.copy(); coll('FLOWERS').objects.link(o); sxy = rng.uniform(1.7, 2.3); o.location = (x, y, 0); o.scale = (sxy, sxy, rng.uniform(56, 68) / L_.dimensions[2]); o.rotation_euler = (rng.uniform(-.06, .06), rng.uniform(-.06, .06), rng.uniform(0, 6.28))
    tr_ = [o for o in bpy.data.objects if o.name in ('btree', 'btree2')]
    for z in range(46): o = tr_[z % 2].copy(); coll('TREES').objects.link(o); an = (z / 45 - .5) * 2.5; r = rng.uniform(1900, 2300); k_ = rng.uniform(3.2, 5.); o.location = (math.sin(an) * r, math.cos(an) * r, -8); o.scale = (k_,) * 3; o.rotation_euler = (0, 0, rng.uniform(0, 6.28))
    for o in list(s.collection.objects):
        if o.name in ('btree', 'btree2', 'poppy', 'corn', 'daisy'): o.hide_render = True
    gl_ = Build()
    for z in range(1500):
        x, y = rng.uniform(x0 - 22, x0 + 20), rng.uniform(y0 - 8, y0 + 190); d_ = np.min(np.hypot(px(np.arange(790, 986, 3)) - x, py(np.arange(790, 986, 3)) - y))
        if d_ < 1.: continue
        an = rng.uniform(0, 6.28); ln = rng.uniform(1, 6); q = np.linspace(-.5, .5, 4)[:, None]; gl_.tube(A(x, y, .12 + rng.uniform(0, .1)) + A(math.cos(an), math.sin(an), rng.uniform(-.06, .06)) * q * ln, rng.uniform(.05, .13), 5, 0, rng.uniform(.6, 1.1))
    for z in range(420):
        x, y = rng.uniform(x0 - 20, x0 + 18), rng.uniform(y0 - 8, y0 + 188); d_ = np.min(np.hypot(px(np.arange(790, 986, 3)) - x, py(np.arange(790, 986, 3)) - y))
        if d_ > 1.6: [wheat.blade(gl_, A(x, y, 0), rng.uniform(0, 6.28), rng.uniform(4, 11), rng, 1, 6, .28) for _ in range(4)]
    lit = gl_.obj('Litter', [straw, mat('weed', (.15, .25, .05), .6, tr=.3)], 'GROUND'); show(lit, 740, 990); log('field objects', pn, len(bpy.data.objects))
    FR = dict(P=PC, FW=FW, tips=tips); np.savez(os.path.join(out, 'path.npz'), **FR); return s, cam
