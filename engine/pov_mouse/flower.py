"""The big flower: cloth petals loaded by the mouse's paws and the spider's feet."""
from lib import *
RD = 2.55; PL = 6.6
def petals_rest(nl=12, nu=30, nv=15):
    X = []; rng = np.random.default_rng(8); u = np.linspace(0, 1, nu)[:, None]; v = np.linspace(-1, 1, nv)[None]
    for lay in range(2):
        for i in range(nl):
            a = (i + lay * .5) * 2 * math.pi / nl + rng.uniform(-.05, .05); ln = PL * rng.uniform(.92, 1.06) * (1 if lay else .97); w = 1.28 * np.interp(u, [0, .18, .5, .78, .93, 1], [.34, .55, .92, 1., .72, .30]); r = RD * .86 + u * ln - .25 * (np.abs(v) ** 2) * (u > .8) * (u - .8) * 5; x = w * v; z = -.10 - .42 * lay * 1 + .95 * np.sin(u * 1.9) * (.8 if lay else 1.) * .9 - 1.5 * u ** 3 * rng.uniform(.5, 1.1) - .16 * np.cos(v * math.pi * 1.5) * np.minimum(u * 3, 1) * .6 + .28 * np.abs(v) ** 2 * (1 - u) ; x = np.broadcast_to(x, (nu, nv)); r = np.broadcast_to(r, (nu, nv)); z = np.broadcast_to(z, (nu, nv)); X.append(np.stack([x * math.cos(a) + r * math.sin(a), r * math.cos(a) - x * math.sin(a), z], -1))
    return np.array(X)
class Surf:
    """rest surface of the flower (upper layer envelope) for planting feet; flower coordinates"""
    def __init__(s, X):
        P = X.reshape(-1, 3); g = np.linspace(-11, 11, 89); s.g = g; Z = np.full((89, 89), -9.); i = np.clip(np.round((P[:, 0] + 11) / .25).astype(int), 0, 88); j = np.clip(np.round((P[:, 1] + 11) / .25).astype(int), 0, 88); np.maximum.at(Z, (i, j), P[:, 2]); gx, gy = np.meshgrid(g, g, indexing='ij'); rr = np.hypot(gx, gy)
        for _ in range(40):
            bad = Z < -8.9; 
            if not bad.any(): break
            pad = np.pad(Z, 1, mode='edge'); nb = np.stack([pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]]); ok = nb > -8.9; Z = np.where(bad & ok.any(0), (nb * ok).sum(0) / np.maximum(ok.sum(0), 1), Z)
        dome = .55 + .55 * np.sqrt(np.clip(1 - (rr / RD) ** 2, 0, 1)); s.Z = np.where(rr < RD, dome, Z)
    def z(s, x, y):
        a = np.clip((np.asarray(x) + 11) / .25, 0, 87.99); b = np.clip((np.asarray(y) + 11) / .25, 0, 87.99); i, j = a.astype(int), b.astype(int); u, v = a - i, b - j; Z = s.Z; return Z[i, j] * (1 - u) * (1 - v) + Z[i + 1, j] * u * (1 - v) + Z[i, j + 1] * (1 - u) * v + Z[i + 1, j + 1] * u * v
    def sink(s, x, y, w=1.): r = np.hypot(x, y); return w * np.where(r < RD, .02, .18 + 1.9 * np.clip((r - RD) / PL, 0, 1) ** 1.6)
    def nor(s, x, y): e = .3; return nrm(np.stack([(s.z(x - e, y) - s.z(x + e, y)) / (2 * e), (s.z(x, y - e) - s.z(x, y + e)) / (2 * e), np.ones_like(np.asarray(x, float))], -1))
def mats():
    p = mat('petal', (.98, .22, .30), .5, tr=.48, bump=.18, bs=5, sheen=.25); p2 = mat('disc2', (.30, .13, .02), .7, bump=.3); fl = mat('floret2', (.95, .50, .05), .55, tr=.2); g = mat('gstem', (.13, .25, .05), .6, tr=.12, bump=.2); return p, p2, fl, g
def build(X, c, name='Hero'):
    p, p2, fl, g = mats(); N, nu, nv, _ = X.shape; i = np.arange(nu - 1)[:, None] * nv; j = np.arange(nv - 1)[None]; q = np.stack([i + j, i + j + 1, i + nv + j + 1, i + nv + j], -1).reshape(-1, 4); Q = np.vstack([q + k * nu * nv for k in range(N)]); u = np.linspace(0, 1, nu)[:, None]; v = np.linspace(-1, 1, nv)[None]; base = np.clip(1 - u / .30, 0, 1)[..., None]; vein = (.90 + .10 * np.cos(v * 15))[..., None]; C = (A(1, 1, 1) * (1 - base) + A(1.15, 3.6, .9) * base) * vein * (0.85 + .3 * u[..., None]); C = np.broadcast_to(C, (nu, nv, 3)).reshape(-1, 3); rn = np.random.default_rng(4); o = mesh(name + 'Petals', X.reshape(-1, 3), [Q], p, c, attr=np.vstack([C * rn.uniform(.88, 1.1) for _ in range(N)])); so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = .045; so.offset = -1; sb = o.modifiers.new('sub', 'SUBSURF'); sb.levels = 0; sb.render_levels = 1
    b = Build(); b.ball((0, 0, .42), (RD, RD, .62), 0, nu=40, nv=16); n = 620; k = np.arange(n); r = np.sqrt((k + .5) / n) * RD * .99; a = k * 2.39996; z = .42 + .62 * np.sqrt(np.clip(1 - (r / RD) ** 2, 0, 1)); rim = r / RD
    for x in range(n): d = nrm(A(math.sin(a[x]) * rim[x] * .7, math.cos(a[x]) * rim[x] * .7, 1)); h = .14 + .26 * rim[x] ** 2; q0 = A(math.sin(a[x]) * r[x], math.cos(a[x]) * r[x], z[x] - .05); s = .052 + .02 * rim[x]; b.tube(np.array([q0, q0 + d * h * .7, q0 + d * h, q0 + d * (h + .03)]), [s * .7, s * .8, s * 1.15, s * .3], 6, 1, (1, 1, 1) if rim[x] > .55 else (.72, .62, .6))
    b.ball((0, 0, -.35), (1.35, 1.35, .85), 2); d = b.obj(name + 'Disc', [p2, fl, g], c); return o, d
