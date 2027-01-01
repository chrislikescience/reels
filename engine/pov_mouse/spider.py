"""Jumping spider with a real 8-leg skeleton (4 bones a leg), gait on any surface."""
from lib import *
HIP = [(.30, .34, 1.75, 1.75), (.36, .14, 2.1, .75), (.36, -.06, 2.0, -.55), (.30, -.26, 1.9, -1.75)]; S1, S2 = 1.35, 1.75
def build(c='SPIDER', k=1.):
    m = [mat('spb', (.045, .030, .022), .55, bump=.3, bs=9, sheen=.5), mat('sps', (.34, .20, .09), .7, tr=.15), mat('spe', (.004, .004, .006), .04, coat=1., spec=.8), mat('spg', (.02, .30, .22), .25, coat=.6)]; b = Build(); bones = {'body': (A(0, -.1, 0), A(0, .5, 0)), 'abd': (A(0, -.25, .03), A(0, -1.3, .12))}; tag = []; rng = np.random.default_rng(5)
    def add(n, i): tag.append((n, len(i)))
    add('body', b.ball((0, .12, .05), (.46, .58, .36), 0, nu=24, nv=14)); add('abd', b.ball((0, -.85, .10), (.56, .74, .48), 0, (1.3, 1.1, 1), nu=24, nv=14))
    for y in (-.55, -.85, -1.15): add('abd', b.ball((0, y, .46 - .09 * abs(y + .85) * 3), (.30, .07, .11), 1, (1.9, 1.9, 1.9), 12, 7))
    for s in (-1, 1): add('body', b.ball((s * .155, .655, .13), (.15, .09, .15), 2)); add('body', b.ball((s * .36, .55, .17), (.085, .07, .085), 2)); add('body', b.ball((s * .38, .22, .32), (.07, .07, .06), 2)); add('body', b.ball((s * .12, .64, -.17), (.11, .11, .19), 3)); add('body', b.tube(np.array([(s * .30, .55, -.1), (s * .34, .85, -.02), (s * .26, 1.02, -.16), (s * .2, 1.04, -.24)]), [.07, .065, .075, .03], 8, 1, (1.5, 1.4, 1.3)))
    for s in (-1, 1):
        for i, (hx, hy, fx, fy) in enumerate(HIP):
            n = f'{"LR"[s > 0]}{i}'; h = A(s * hx, hy, 0); kn = h + A(0, 0, S1 * .55); d = nrm(A(s * fx, fy, 0)); q = [h, h + d * S1, h + d * (S1 + S2 * .55), h + d * (S1 + S2 * .85), h + d * (S1 + S2)]
            for j in range(4): bones[f'{n}{j}'] = (q[j], q[j + 1]); u = np.linspace(0, 1, 6)[:, None]; rr = [(.115, .105), (.09, .065), (.055, .045), (.045, .03)][j]; add(f'{n}{j}', b.tube(q[j] + (q[j + 1] - q[j]) * u, rr[0] + (rr[1] - rr[0]) * u[:, 0] + .018 * np.sin(u[:, 0] * math.pi), 9, 1 if j % 2 else 0, (1.2, 1.1, 1)))
            add(n + '3', b.ball(q[4], (.045, .045, .045), 0, nu=8, nv=6))
    rig = Rig('SpiderRig', bones, c); o = b.obj('Spider', m, c); W = np.zeros((b.n, len(rig.names))); i = 0
    for n, k_ in tag: W[i:i + k_, rig.names.index(n)] = 1; i += k_
    V = np.vstack(b.V)
    for n in rig.names:      # blend at the joints
        if n[0] in 'LR' and n[2] in '123': a, p = rig.names.index(n), rig.names.index(n[:2] + str(int(n[2]) - 1)); d = np.linalg.norm(V - rig.H[a], axis=1); w = np.clip(.5 - d / .28, 0, .5); ia = W[:, a] == 1; W[ia, p] = w[ia]; W[ia, a] = 1 - w[ia]; ip = (W[:, p] == 1); W[ip, a] = w[ip]; W[ip, p] = 1 - w[ip]
    rig.put(o, W); Q = np.vstack(b.Q); n = 9000; Tt = Q; p, N = scatter(V, Q, n, rng); near = np.array([np.argmin(((V[j:j + 4000, None] - 0) ** 2).sum()) for j in (0,)]); v, q, t, cc = fur(p, N, A(0, -.6, .1), rng.uniform(.06, .15, n), .006, A(1, 1, 1), rng, .35, 0.); fo = mesh('SpiderFur', v, [q, t], m[1], c, attr=cc * 1.1); from mathutils.kdtree import KDTree; kd = KDTree(len(V)); [kd.insert(x, z) for z, x in enumerate(V)]; kd.balance(); idx = np.array([kd.find(x)[1] for x in p]); rig.put(fo, np.repeat(W[idx], 5, 0)); return dict(rig=rig, objs=[o, fo])
def animate(S, P, yaw, surf, f0=1, pitch=None, rear=None, duty=.62, stride=1.5, sinkw=.62, air=None):
    """P (F,2) ground path, yaw (F,), rear 0..1 lifts the front legs. Returns foot tips (F,8,3) and loads for the cloth."""
    F = len(P); rear = np.zeros(F) if rear is None else rear; air = np.zeros(F) if air is None else air; fr = np.arange(F); fw = np.stack([-np.sin(yaw), np.cos(yaw)], 1); rt = np.stack([np.cos(yaw), np.sin(yaw)], 1); dist = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T) + np.abs(np.diff(yaw)) * 1.3)] / stride + np.linspace(0, 1e-4, F); z = surf.z(P[:, 0], P[:, 1]); z = spring(z, 3, .8); Zb = z + .95 + .05 * np.sin(dist * 4 * math.pi) + .30 * rear + air; slope = surf.nor(P[:, 0], P[:, 1]); up = nrm(slope * .25 + A(0, 0, 1) * .75); f3 = np.c_[fw, 0 * fr]; f3 = nrm(f3 - up * (f3 * up).sum(1, keepdims=True)); pt = .45 * rear; f3 = nrm(f3 * np.cos(pt)[:, None] + up * np.sin(pt)[:, None]); r3 = nrm(np.cross(f3, up)); up = np.cross(r3, f3); R = np.stack([r3, f3, up], -1); B = np.c_[P, Zb]; J = {'body': (B + np.einsum('fij,j->fi', R, A(0, -.1, 0)), B + np.einsum('fij,j->fi', R, A(0, .5, 0)), R)}; bob = spring(np.gradient(Zb) * 2, 4, .2); h = B + np.einsum('fij,j->fi', R, A(0, -.25, .03)); J['abd'] = (h, h + np.einsum('fij,fj->fi', R, np.stack([0 * fr, 0 * fr - 1.05, .09 - bob - .25 * rear], 1)), R); tips = np.zeros((F, 8, 3)); loads = np.zeros((F, 8)); n = 0
    for s in (-1, 1):
        for i, (hx, hy, fx, fy) in enumerate(HIP):
            q = dist + (.5 if (i + (s > 0)) % 2 else 0) + .06 * i; K = np.floor(q).astype(int); u = q - K; pos = np.zeros((F, 3)); load = np.zeros(F); cyc = {}
            for k in range(K.min(), K.max() + 2): fm = int(np.clip(round(np.interp(k + duty * .5, q, fr)), 0, F - 1)); xy = P[fm] + rt[fm] * s * fx + fw[fm] * fy; cyc[k] = xy
            for k in np.unique(K):
                j = K == k; w = sm((u[j] - duty) / (1 - duty))[:, None]; xy = cyc[k] * (1 - w) + cyc[k + 1] * w; ld = np.clip(np.minimum(u[j] / .08, (duty - u[j]) / .08), 0, 1); zz = surf.z(xy[:, 0], xy[:, 1]); pos[j] = np.c_[xy, zz - surf.sink(xy[:, 0], xy[:, 1], sinkw) * ld - .20 * ld + np.sin(math.pi * w[:, 0]) * .5]; load[j] = ld
            if i == 0: tgt = B + f3 * 1.5 + r3 * s * (1.25 + .25 * np.sin(fr * .9))[:, None] + up * (1.5 + .25 * np.sin(fr * .9 + s))[:, None]; pos = pos * (1 - rear[:, None]) + tgt * rear[:, None]; load = load * (1 - sm(rear, 0, .2))
            ar = sm(air, 0, .8)[:, None]; pos = pos * (1 - ar) + (B + np.einsum('fij,j->fi', R, A(s * fx * .9, fy - .7, -.9))) * ar; load = load * (air < .05); hp = B + np.einsum('fij,j->fi', R, A(s * hx, hy, 0)); kn, ft = ik2(hp, pos, S1, S2, up * 1. + r3 * s * .15 + 0 * pos); nm = f'{"LR"[s > 0]}{i}'; d = ft - kn; bow = nrm(np.cross(np.cross(d, up), d)); a1 = kn + d * .55 + bow * .10; a2 = kn + d * .85 + bow * .07; fix = lambda a, b, L: a + nrm(b - a) * L; a1 = fix(kn, a1, S2 * .55); a2 = fix(a1, a2, S2 * .30); J[nm + '0'] = (hp, kn, R); J[nm + '1'] = (kn, a1, R); J[nm + '2'] = (a1, a2, R); J[nm + '3'] = (a2, ft, R); tips[:, n] = ft; loads[:, n] = load; n += 1
    S['rig'].pose(J, R, f0); return tips, loads
