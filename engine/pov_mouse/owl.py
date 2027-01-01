"""Barn owl: skeleton for wings (3 bones + fan), body, head, legs and 8 talons; feathers are real cards on those bones."""
from lib import *
def M_(): return dict(w=mat('owh', (.86, .82, .74), .7, tr=.12, sheen=.3), g=mat('ogold', (.55, .30, .10), .7, tr=.18, col2=(.34, .20, .10), ns=.5), e=mat('oeye', (.004, .003, .003), .03, coat=1., spec=.9), b=mat('obeak', (.70, .55, .42), .3, coat=.5), s=mat('oskin', (.46, .36, .25), .55, bump=.5, bs=9), c=mat('oclaw', (.02, .017, .015), .18, coat=.8))
def feather(b, p, d, n, L, W, m, col, k=6):
    """curved vane with a shaft"""
    d = nrm(d); n = nrm(n - d * (n @ d)); s = np.cross(d, n); u = np.linspace(0, 1, k); w = W * np.interp(u, [0, .15, .5, .85, 1], [.25, .8, 1, .8, .15]); P = p + d * (u * L)[:, None] - n * (u ** 2 * L * .07)[:, None]; V = np.stack([P - s * w[:, None] - n * .05 * W, P, P + s * w[:, None] - n * .05 * W], 1).reshape(-1, 3); i = np.arange(k - 1)[:, None] * 3; j = np.arange(2)[None]; u3 = np.repeat(u, 3)[:, None]; bar = 1 - .35 * (np.sin(u3 * 19) > .55); return b.add(V, np.stack([i + j, i + j + 1, i + j + 4, i + j + 3], -1).reshape(-1, 4), None, m, np.asarray(col) * bar * (1 - .25 * u3))
def foot(b, bones, t, o, sc=1.):
    """talon foot hanging down from the ankle at o"""
    tag = []
    for i, a in enumerate((-.55, 0., .55, math.pi)):
        d = A(math.sin(a), math.cos(a), 0); q = [o, o + (d * .9 + A(0, 0, -.55)) * sc * 1.1, o + (d * 2.0 + A(0, 0, -1.0)) * sc * 1.1, o + (d * 2.9 + A(0, 0, -1.25)) * sc * 1.1]; e = q[3]; tip = e + (d * .75 + A(0, 0, -1.55)) * sc * 1.15
        for k in range(3): bones[f'{t}t{i}{k}'] = (q[k], q[k + 1]); u = np.linspace(0, 1, 7)[:, None]; ids = b.tube(q[k] + (q[k + 1] - q[k]) * u, (.40 - .06 * k + .025 * np.sin(u[:, 0] * math.pi * 3)) * sc, 10, 4); tag.append((f'{t}t{i}{k}', len(ids))); ids = b.ball(q[k + 1] + A(0, 0, -.16 * sc), (.30 - .03 * k) * sc, 4, (1.2, 1.1, 1), 10, 7); tag.append((f'{t}t{i}{k}', len(ids)))
        bones[f'{t}t{i}3'] = (e, tip); u = np.linspace(0, 1, 10)[:, None]; C = e * (1 - u) ** 2 + 2 * u * (1 - u) * (e + d * 1.05 * sc + A(0, 0, -.2) * sc) + tip * u ** 2; tag.append((f'{t}t{i}3', len(b.tube(C, np.linspace(.27, .015, 10) * sc, 9, 5))))
    return tag
def build(c='OWL'):
    m = M_(); b = Build(); bones = {'body': (A(0, -6, 0), A(0, 9, 2)), 'head': (A(0, 11, 4), A(0, 19, 5)), 'tail': (A(0, -9, 0), A(0, -20, 0))}; tag = []; rng = np.random.default_rng(7); add = lambda n, ids: tag.append((n, len(ids)))
    add('body', b.ball((0, 0, 0), (6.2, 12, 6.4), 0, nu=24, nv=16)); add('head', b.ball((0, 14.5, 4.5), (5.6, 4.8, 5.4), 0, nu=24, nv=16))
    for n in range(900):        # body contour feathers
        th, ph = rng.uniform(0, 6.28), rng.uniform(.25, 2.9); N = A(math.sin(ph) * math.cos(th), math.cos(ph), math.sin(ph) * math.sin(th)); p = N * A(6.2, 12, 6.4); top = N[2] > .1; add('body', feather(b, p, nrm(A(0, -1, 0) + N * .15 + rng.normal(0, .08, 3)), N, 3.4, .95, 1 if top else 0, rng.uniform(.85, 1.15), 4))
    fc = A(0, 18.0, 4.6)                                       # heart shaped face
    for s in (-1, 1):
        for r in np.linspace(.6, 3.7, 6):
            for a in np.linspace(0, 6.28, 26, False): q = fc + A(s * 2.0 + math.cos(a) * r * .88, .55 - r * r * .085 - abs(s * 2 + math.cos(a) * r * .88) * .06, math.sin(a) * r); add('head', feather(b, q, A(math.cos(a), -.25, math.sin(a)), A(0, 1, 0), 1.15, .42, 0, (1, .99, .97) if r < 3.3 else (.62, .42, .26), 4))
        add('head', b.ball(fc + A(s * 2.05, .62, .35), (.95, .62, 1.0), 2, nu=20, nv=14))
    add('head', b.tube(np.array([fc + A(0, .3, 1.5), fc + A(0, 1.5, -.4), fc + A(0, 2.1, -1.6), fc + A(0, 1.9, -2.7)]), [.35, .55, .48, .06], 12, 3))
    for n in range(420): th, ph = rng.uniform(0, 6.28), rng.uniform(1.0, 3.0); N = A(math.sin(ph) * math.cos(th), math.cos(ph), math.sin(ph) * math.sin(th)); add('head', feather(b, A(0, 14.5, 4.5) + N * A(5.6, 4.8, 5.4), nrm(A(0, -1, 0) + N * .1), N, 2.4, .8, 1, rng.uniform(.9, 1.2), 4))
    for i in range(11): a = (i - 5) * .10; add('tail', feather(b, A(a * 12, -9, 0), A(a * 1.3, -1, 0), A(0, 0, 1), 15, 1.8, 1, 1.1, 7))
    for s in (-1, 1):
        t = 'LR'[s > 0]; S, E, Wr, T = A(s * 5, 5, 3), A(s * 16, 1, 3), A(s * 28, 6, 3), A(s * 39, 4, 3); bones[t + 'hu'] = (S, E); bones[t + 'ra'] = (E, Wr); bones[t + 'ha'] = (Wr, T); add(t + 'hu', b.tube(np.array([S, E]), [1.7, 1.2], 10, 0)); add(t + 'ra', b.tube(np.array([E, Wr]), [1.2, .9], 10, 0)); add(t + 'ha', b.tube(np.array([Wr, T]), [.9, .3], 10, 0))
        for bn, p0, p1, n, a0, a1, L0, L1_ in ((t + 'hu', S, E, 7, 0, .05, 16, 18), (t + 'ra', E, Wr, 11, .05, .15, 18, 20), (t + 'ha', Wr, T, 11, .15, 1.25, 21, 20)):
            for i in range(n):
                q = (i + .5) / n; a = a0 + (a1 - a0) * q; p = p0 + (p1 - p0) * q; d = A(s * math.sin(a), -math.cos(a), 0); add(bn, feather(b, p, d, A(0, 0, 1), L0 + (L1_ - L0) * q, 1.9, 1, rng.uniform(1.0, 1.35), 8)); add(bn, feather(b, p + A(0, 0, -.25), d, A(0, 0, -1), (L0 + (L1_ - L0) * q) * .96, 1.8, 0, rng.uniform(.85, 1.0), 8))
                for lay, (ll, zz) in enumerate(((10, .45), (6, .8), (3.5, 1.1))): add(bn, feather(b, p + A(0, 1 - lay * .2, zz * .8), d, A(0, 0, 1), ll, 1.5, 1, rng.uniform(.7, 1.1), 5)); add(bn, feather(b, p + A(0, 1 - lay * .2, -zz * .8), d, A(0, 0, -1), ll, 1.5, 0, rng.uniform(.9, 1.1), 5))
        H, K, An = A(s * 3, -3, -4), A(s * 3.3, 1, -9), A(s * 3.3, 0, -16); bones[t + 'th'] = (H, K); bones[t + 'sh'] = (K, An); add(t + 'th', b.tube(np.array([H, K]), [3.0, 2.0], 12, 0)); add(t + 'sh', b.tube(np.linspace(K, An, 6), [2.0, 1.5, 1.05, .8, .65, .6], 12, 0))
        for n in range(170): q = rng.random(); a = rng.uniform(0, 6.28); N = A(math.cos(a), math.sin(a), 0); add(t + 'sh', feather(b, K + (An - K) * q + N * (1.9 - 1.3 * q), nrm(A(0, 0, -1) + N * .25), N, 2.2, .5, 0, rng.uniform(.9, 1.1), 4))
        tag += foot(b, bones, t, An)
    rig = Rig('OwlRig', bones, c); o = b.obj('Owl', list(m.values()), c); W = np.zeros((b.n, len(rig.names))); i = 0
    for n, k in tag: W[i:i + k, rig.names.index(n)] = 1; i += k
    rig.put(o, W); return dict(rig=rig, objs=[o])
def animate(O, P, R, flap, legf, open_, f0=1, foot_tgt=None, head=None, pin=None):
    """flap: wing angle (rad) per frame, legf 0..1 legs thrust forward, open_ 0..1 toes spread, foot_tgt: {t:(pos, blend)}"""
    rg = O['rig']; F = len(P); H = {n: rg.H[i] for i, n in enumerate(rg.names)}; T = {n: rg.T[i] for i, n in enumerate(rg.names)}; w = lambda v: P + np.einsum('fij,...j->fi', R, np.asarray(v, float)) if np.ndim(v) == 1 else P + np.einsum('fij,fj->fi', R, v); J = {n: (w(H[n]), w(T[n]), R) for n in ('body', 'tail')}; hd = H['head']; J['head'] = (w(hd), w(T['head']) if head is None else head, R); rt, fw, up = R[:, :, 0], R[:, :, 1], R[:, :, 2]; fl2 = np.roll(flap, 2); fl2[:2] = flap[0]; fl3 = np.roll(flap, 4); fl3[:4] = flap[0]
    for s in (-1, 1):
        t = 'LR'[s > 0]; h = w(H[t + 'hu']); fr = []
        for a, n in ((flap * .8, 'hu'), (flap * .5 + fl2 * .6, 'ra'), (flap * .25 + fl3 * 1.05, 'ha')): d = T[t + n] - H[t + n]; c, q = np.cos(a), np.sin(a); dl = np.stack([d[0] * c, np.full(F, d[1]), abs(d[0]) * q], 1); e = h + np.einsum('fij,fj->fi', R, dl); Rb = np.stack([rt * c[:, None] + up * (q * s)[:, None], fw, up * c[:, None] - rt * (q * s)[:, None]], -1); J[t + n] = (h, e, Rb); h = e
        hp = w(H[t + 'th']); an = w(H[t + 'sh'] * 0 + A(s * 3.3, 0, -16) * 0 + A(s * 3.3, -8, -9)); af = w(A(s * 3.4, 9., -10.)); tg = an * (1 - legf[:, None]) + af * legf[:, None]
        if foot_tgt and t in foot_tgt: q, bl = foot_tgt[t]; tg = tg * (1 - bl[:, None]) + q * bl[:, None]
        l1, l2 = np.linalg.norm(T[t + 'th'] - H[t + 'th']), 7.1; kn, an = ik2(hp, tg, l1, l2, fw - up * .3); 
        if foot_tgt and t in foot_tgt: kn = tg + nrm(kn - tg) * 7.1; an = tg
        J[t + 'th'] = (hp, hp + nrm(kn - hp) * l1, R); J[t + 'sh'] = (kn, an, R); dn = nrm(an - kn); fx = nrm(fw + 0 * dn - dn * (fw * dn).sum(1, keepdims=True)); BR = np.stack([np.cross(fx, -dn), fx, -dn], -1); gr = (1 - open_)
        for i, a in enumerate((-.55, 0., .55, math.pi)):
            h = an; sp = A(math.sin(a), math.cos(a), 0)
            for k in range(4): n = f'{t}t{i}{k}'; L = np.linalg.norm(T[n] - H[n]); an_ = (-.12 - .38 * k) * 1 - gr * (.28 + .22 * k) + open_ * .32; d = sp * np.cos(an_)[:, None] + A(0, 0, 1) * np.sin(an_)[:, None]; e = h + np.einsum('fij,fj->fi', BR, d) * L; J[n] = (h, e, BR); h = e
    rg.pose(J, R, f0); return J
