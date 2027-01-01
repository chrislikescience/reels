"""Wheat: stalks that bend like cantilevers under load, contact and wind."""
from lib import *
def M_(): return dict(stem=mat('wstem', (.62, .43, .13), .5, tr=.15, col2=(.45, .36, .10), ns=.3), ear=mat('wear', (.72, .44, .12), .5, tr=.25, bump=.2, bs=6), awn=mat('wawn', (.86, .62, .25), .4, tr=.35), leaf=mat('wleaf', (.50, .42, .13), .55, tr=.35, col2=(.30, .36, .08), ns=.15))
def ear(b, base, d, L=8.5, lod=0, rng=None, mE=1, mA=2):
    """two-row ear with plump spikelets and long awns"""
    rng = rng or np.random.default_rng(0); d = nrm(d); u = nrm(np.cross(d, A(.3, 1, .1))); w = np.cross(d, u); n = (11, 7, 4)[lod]; ids = []
    for i in range(n):
        for s in (-1, 1):
            z = (i + .5 * (s > 0) + .3) / n * L * .9; k = np.interp(z / L, [0, .2, .7, 1], [.7, 1, .9, .55]) * L / 8.5; c = base + d * z + u * s * .30 * k; ax = nrm(d + u * s * .42 + w * rng.uniform(-.12, .12)); q = np.linspace(0, 1, 6 if lod == 0 else 4)[:, None]; rr = np.sin(np.clip(q[:, 0] * .93 + .05, 0, 1) * math.pi) ** .7 * .235 * k * (1 if lod < 2 else 1.4); tint = rng.uniform(.85, 1.15); b.tube(c + ax * (q - .15) * 1.25 * k * (1 if lod < 2 else 2), rr, (9, 5, 4)[lod], mE, (tint, tint, tint * .9), (1, .8))
            if lod == 0:
                for e in (-1, 1): b.tube(c + w * e * .16 * k + ax * (q - .1) * 1.05 * k, rr * .72, 7, mE, (tint * 1.1, tint * 1.08, tint))
            for e in range((2, 1, 1)[lod]): a = c + ax * 1.0 * k; dd = nrm(d + u * s * .30 + w * rng.uniform(-.25, .25)); ln = rng.uniform(4.5, 6.5) * L / 8.5; q2 = np.linspace(0, 1, (5, 3, 2)[lod])[:, None]; b.tube(a + dd * q2 * ln + u * s * q2 ** 2 * .5, np.linspace(.022, .006, len(q2)) * (1, 1.6, 3.)[lod], 3, mA)
def patch(name, sz, n, lod, c, seed, zlo=0., H=(56, 74), hole=None, green=.0):
    rng = np.random.default_rng(seed); m = M_(); b = Build()
    for i in range(n):
        x, y = rng.uniform(-sz / 2, sz / 2, 2); h = rng.uniform(*H); a = rng.uniform(0, 6.28); ln = rng.uniform(.02, .16); q = np.linspace(0, 1, (7, 4, 3)[lod])[:, None]; top = A(x, y, h); dr = A(math.cos(a), math.sin(a), 0); z = zlo + (h - zlo) * q; P = A(x, y, 0) + dr * ln * h * (z / h) ** 2.2 + A(0, 0, 1) * z; b.tube(P, np.linspace(.17, .11, len(q)) * (1, 1.1, 1.7)[lod], (6, 4, 3)[lod], 0, rng.uniform(.8, 1.2)); ear(b, P[-1], nrm(P[-1] - P[-2] + dr * .25 - A(0, 0, .05)), rng.uniform(7, 9.5), lod, rng)
        if lod < 2 and rng.random() < .8: zz = rng.uniform(max(zlo, h * .3), h * .8); aa = rng.uniform(0, 6.28); blade(b, A(x, y, zz) + dr * ln * h * (zz / h) ** 2.2, aa, rng.uniform(10, 20), rng, 3)
    return b.obj(name, [m['stem'], m['ear'], m['awn'], m['leaf']], c)
def blade(b, p, a, L, rng, m, n=7, wd=.42, droop=None):
    u = np.linspace(0, 1, n); dr = A(math.cos(a), math.sin(a), 0); sd = A(-math.sin(a), math.cos(a), 0); k = droop or rng.uniform(.6, 1.4); P = p + dr * (u * L * .7)[:, None] + A(0, 0, 1) * (L * (.75 * u - k * u ** 2.2))[:, None]; w = (wd * np.sin(np.clip(u * .9 + .12, 0, 1) * math.pi) ** .7)[:, None] * np.interp(u, [0, 1], [1, .3])[:, None]; V = np.stack([P - sd * w, P - A(0, 0, .12) * w, P + sd * w], 1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * 3; j = np.arange(2)[None]; return b.add(V, np.stack([i + j, i + j + 1, i + j + 4, i + j + 3], -1).reshape(-1, 4), None, m, rng.uniform(.8, 1.2))
class Stand:
    """many individual stalks; each has a 2-D tip state driven by springs, contact pushes and gusts -> cached verts"""
    def __init__(s, name, XY, H, c, seed=1, lod=1, leaves=2):
        rng = np.random.default_rng(seed); m = M_(); b = Build(); s.XY, s.H = np.asarray(XY, float), np.asarray(H, float); own = []
        for i, ((x, y), h) in enumerate(zip(s.XY, s.H)):
            n0 = b.n; a = rng.uniform(0, 6.28); dr = A(math.cos(a), math.sin(a), 0); q = np.linspace(0, 1, 14)[:, None]; P = A(x, y, 0) + A(0, 0, 1) * q * h + dr * .05 * h * q ** 2; b.tube(P, np.linspace(.19, .11, 14) + .03 * (np.arange(14) % 5 == 2), 7, 0, rng.uniform(.8, 1.2)); ear(b, P[-1], nrm(P[-1] - P[-2]), rng.uniform(7.5, 9.5), lod, rng)
            for _ in range(leaves): zz = rng.uniform(.03, .7) * h; blade(b, A(x, y, zz) + dr * .05 * h * (zz / h) ** 2, rng.uniform(0, 6.28), rng.uniform(7, 19), rng, 3)
            own.append(np.full(b.n - n0, i))
        s.own = np.concatenate(own); s.V = np.vstack(b.V); s.o = b.obj(name, [m['stem'], m['ear'], m['awn'], m['leaf']], c); s.rng = rng
    def bake(s, F, push, f0, path, gust=None):
        """push(i_frame) -> list of (pos3, radius, strength): bodies shoving the stalks at a height"""
        n = len(s.XY); d = np.zeros((n, 2)); v = np.zeros((n, 2)); k = (2 * math.pi * s.rng.uniform(1.1, 1.9, n)) ** 2; cz = 2 * .11 * np.sqrt(k); ph = s.rng.uniform(0, 6.28, n); V = s.V; hz = np.clip(V[:, 2] / s.H[s.own], 0, 1.25); sh = (hz ** 2 * (3 - hz) / 2)[:, None]; X = np.zeros((F, len(V), 3), np.float32); dt = 1 / FPS / 6; s.D = np.zeros((F, n, 2))
        for i in range(F):
            P = push(i)
            for q in range(6):
                t = (i + q / 6) / FPS; w = np.stack([np.sin(t * 2.1 + ph + s.XY[:, 1] * .05), .6 * np.sin(t * 1.6 + ph * 1.7)], 1) * 1.1 * k[:, None]; a = w - k[:, None] * d - cz[:, None] * v
                if gust is not None: a = a + gust(i, s.XY) * k[:, None]
                v = v + a * dt; d = d + v * dt
                for p, r, st in P:       # contact: the stalk may not pass through the body at that height
                    u = np.clip(p[2] / s.H, .02, 1); g = u ** 2 * (3 - u) / 2; c = s.XY + d * g[:, None]; e = c - p[:2]; L = np.linalg.norm(e, axis=1); pen = np.maximum(0, r - L); hit = pen > 0
                    if hit.any(): mv = (e / (L[:, None] + 1e-6) * (pen / np.maximum(g, .03))[:, None])[hit] * st; mv *= np.minimum(1, 26 / (np.linalg.norm(mv, axis=1, keepdims=True) + 1e-6)); d[hit] += mv; v[hit] += mv / dt * .04
                l = np.linalg.norm(d, axis=1, keepdims=True); d = d * np.minimum(1, .8 * s.H[:, None] / (l + 1e-9))
            s.D[i] = d; dd = d[s.own]; X[i] = V; X[i, :, :2] += dd * sh; X[i, :, 2] -= ((dd ** 2).sum(1) / s.H[s.own] * .6) * hz ** 3
        pc2(s.o, X, f0, path); return s
class Hero:
    """the stalk we climb: constant length, curvature from the mouse's weight; a real bone chain"""
    L = 82.; SE = 91.
    def __init__(s, th, sm_, c, lean=.10):
        """th (F,) bend angle at the load, sm_ (F,) load position along the stalk"""
        s.th, s.s, s.lean = th, sm_, lean; s.g = np.linspace(0, s.SE, 183); F = len(th); q = np.clip(s.g[None] / sm_[:, None], 0, 1); T = lean + th[:, None] * (2 * q - q * q) + np.clip((s.g - 64) / 27, 0, 1) ** 1.3 * np.clip(1.5 - th[:, None], .25, 1.3) * .95; s.T = T; d = s.g[1] - s.g[0]; s.Y = np.c_[np.zeros(F), np.cumsum((np.sin(T[:, 1:]) + np.sin(T[:, :-1])) / 2, 1) * d]; s.Z = np.c_[np.zeros(F), np.cumsum((np.cos(T[:, 1:]) + np.cos(T[:, :-1])) / 2, 1) * d]; m = M_(); b = Build(); z = np.linspace(0, s.L, 60); node = np.isin(np.arange(60) % 15, (7,)); P = np.stack([0 * z, 0 * z, z], 1); b.tube(P, np.linspace(.30, .20, 60) + .07 * node, 14, 0); n0 = b.n; ear(b, A(0, 0, s.L), A(0, .02, 1), 9., 0, np.random.default_rng(3)); rng = np.random.default_rng(6); [blade(b, A(0, 0, zz), a, 17, rng, 3, 12, .55) for zz, a in ((52, 2.6), (64, .5), (30, 1.))]
        V = np.vstack(b.V); V2 = V; K = 26; zz = np.linspace(0, s.SE, K + 1); bones = {f's{i:02d}': (A(0, 0, zz[i]), A(0, 0, zz[i + 1])) for i in range(K)}; s.rig = Rig('StalkRig', bones, c); s.o = b.obj('HeroStalk', [m['stem'], m['ear'], m['awn'], m['leaf']], c); W = np.zeros((len(V), K)); u = np.clip(V[:, 2] / s.SE * K - .5, 0, K - 1.001); i = u.astype(int); W[np.arange(len(V)), i] = 1 - (u - i); W[np.arange(len(V)), i + 1] = u - i; s.rig.put(s.o, W); J = {}
        for i in range(K): J[f's{i:02d}'] = (s.pt(np.full(F, zz[i])), s.pt(np.full(F, zz[i + 1])))
        s.J = J
    def pt(s, q, j=None):
        j = np.arange(len(s.th)) if j is None else j; u = np.clip(np.asarray(q) / .5, 0, 181.99); i = u.astype(int); w = u - i; return np.stack([0 * w, s.Y[j, i] * (1 - w) + s.Y[j, i + 1] * w, s.Z[j, i] * (1 - w) + s.Z[j, i + 1] * w], 1)
    def ang(s, q, j=None): j = np.arange(len(s.th)) if j is None else j; u = np.clip(np.asarray(q) / .5, 0, 181.99); i = u.astype(int); w = u - i; return s.T[j, i] * (1 - w) + s.T[j, i + 1] * w
    def frame(s, q, j=None): a = s.ang(q, j); o = 0 * a; return s.pt(q, j), np.stack([o, np.sin(a), np.cos(a)], 1), np.stack([o, -np.cos(a), np.sin(a)], 1)
    def project(s, p, i): d = (s.Y[i] - p[1]) ** 2 + (s.Z[i] - p[2]) ** 2; d = d + 1e3 * (abs(s.g - s.s[i] - 2.2) > 2.5); return (s.g[np.argmin(d)], math.copysign(1, p[0]))
    def at(s, q, j): p, t, n = s.frame(np.full(len(j), q[0]), j); r = .22 + .28 * (q[0] > s.L); sd = A(q[1], 0, 0); N = nrm(n * .75 + sd * .66); return p + N * r, N
