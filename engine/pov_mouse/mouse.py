"""Mouse body seen from its own eyes: two arms with a full skeleton (upper arm, forearm, palm, 4 fingers x 2), snout, nose, whiskers."""
from lib import *
L1, L2, LP = 1.25, 1.3, .42
def M_():
    return dict(skin=mat('mskin', (.62, .27, .22), .48, sss=.35, bump=.25, bs=14), claw=mat('mclaw', (.75, .55, .42), .3, coat=.3), fur=mat('mfur', (.50, .235, .085), .75, tr=.28, sheen=.3), nose=mat('mnose', (.55, .20, .19), .28, sss=.4, bump=.2, bs=22, coat=.5), whisk=mat('mwhisk', (.10, .07, .055), .35, spec=.6))
def hand(b, sx, bones, tag, m_skin=0, m_claw=1):
    """arm along +Y from the shoulder at the origin, palm down"""
    o = A(sx * .8, 0, 0); S, Eb, Wr, Pm = o, o + A(0, L1, 0), o + A(0, L1 + L2, 0), o + A(0, L1 + L2 + LP, 0)
    bones[tag + 'up'] = (S, Eb); bones[tag + 'fo'] = (Eb, Wr); bones[tag + 'pa'] = (Wr, Pm)
    y = np.linspace(-.4, L1 + L2 + .1, 26); r = np.interp(y, [-.4, .4, 1.0, 1.35, 1.9, 2.5, 2.7], [.46, .44, .33, .31, .24, .155, .16]); b.tube(o + np.stack([0 * y, y, 0 * y], 1), r, 14, m_skin, (.8, .75, .7))
    b.ball(Wr + A(0, .24, .0), (.235, .30, .125), m_skin); 
    for dx, dy in ((-.11, .16), (.11, .16), (-.12, .38), (.0, .42), (.12, .38)): b.ball(Wr + A(dx, dy, -.085), (.085, .095, .06), m_skin, (1.15, .95, .95), 8, 6)
    for i, (dx, a, ln) in enumerate(((-.20, -.42, .46), (-.075, -.13, .60), (.075, .12, .60), (.20, .40, .48))):
        d = A(math.sin(a), math.cos(a), 0); p0 = Pm + A(dx, -.07, 0); p1 = p0 + d * ln * .5; p2 = p0 + d * ln; bones[f'{tag}f{i}a'] = (p0, p1); bones[f'{tag}f{i}b'] = (p1, p2); q = np.linspace(0, 1, 9)[:, None]; b.tube(p0 - d * .08 + (p2 - p0 + d * .08) * q, np.interp(q[:, 0], [0, .25, .45, .6, .85, 1], [.085, .07, .075, .062, .072, .035]), 9, m_skin, (1.05, .95, .93)); b.ball(p2 - d * .07 + A(0, 0, -.03), (.065, .08, .05), m_skin, (1.2, .95, .95), 8, 6); cl = p2 + np.stack([d * u + A(0, 0, .035 - .16 * u) for u in (-.03, .04, .11, .17)]); b.tube(cl, [.032, .026, .015, .002], 6, m_claw)
def build(c='MOUSE'):
    m = M_(); rng = np.random.default_rng(2); b = Build(); bones = {}
    for sx, t in ((-1, 'L'), (1, 'R')): hand(b, sx, bones, t)
    hd = A(0, 0, 6.); bones['head'] = (hd, hd + A(0, 1, 0)); W = {}
    for s in (-1, 1):
        for i in range(6):
            a = .15 + i * .17; root = hd + A(s * (.16 + .02 * (i % 3)), 1.10 - .05 * (i % 4), -1.00 + .045 * (i % 3) + .03 * (i // 3)); ln = 2.3 + .7 * math.sin(i * 1.9); d = nrm(A(s * (1.0 - .07 * i), .62 - .06 * i, -.22 + .17 * i)); P = [root + d * ln * q + A(0, -.15, .22 * 0 - .20) * q * q * ln * .5 for q in np.linspace(0, 1, 6)]; W[(s, i)] = np.array(P)
            for k in range(5): bones[f'w{"LR"[s > 0]}{i}{k}'] = (P[k], P[k + 1])
    rig = Rig('MouseRig', bones, c); V = np.vstack(b.V); o = b.obj('MouseArms', [m['skin'], m['claw']], c); n = len(rig.names); only = np.zeros((len(V), n)); left = V[:, 0] < 0
    for i, nm in enumerate(rig.names): only[:, i] = (left if nm[0] == 'L' else ~left) if nm[0] in 'LR' else 0
    for i, nm in enumerate(rig.names):
        if nm[1:2] == 'f' and nm[0] in 'LR' and nm[2:3].isdigit(): only[:, i] *= V[:, 1] > L1 + L2 + LP - .18
    rig.skin(o, V, 5, 3, only)
    FV, FQ, FT, FC, FW = [], [], [], [], []; k = 0         # arm fur, skinned to the same bones
    for s, t in ((-1, 'L'), (1, 'R')):
        y = np.linspace(-.5, L1 + L2 + .02, 40); r = np.interp(y, [-.5, .4, 1.0, 1.35, 1.9, 2.5, 2.7], [.44, .42, .32, .30, .23, .15, .15]); tv, tq, _ = tube(A(s * .8, 0, 0) + np.stack([0 * y, y, 0 * y], 1), r, 20, False); p, N = scatter(tv, tq, 15000, rng); N = nrm(p - np.stack([np.full(len(p), s * .8), p[:, 1], 0 * p[:, 0]], 1)); under = np.clip(-N[:, 2], 0, 1)[:, None]; col = A(1, 1, 1) * (1 - under) + A(1.75, 2.9, 5.5) * under; fade = np.interp(p[:, 1], [0, 2.1, 2.55], [1, .8, .38]); v, q, tt, cc = fur(p, N, A(0, 1, 0), .34 * fade * rng.uniform(.7, 1.2, len(p)), .0055, col, rng, .72, .08); FV.append(v); FQ.append(q + k); FT.append(tt + k); FC.append(cc); k += len(v)
    FV = np.vstack(FV); f = mesh('MouseFur', FV, [np.vstack(FQ), np.vstack(FT)], m['fur'], c, attr=np.vstack(FC)); rt = np.repeat(FV.reshape(-1, 5, 3)[:, :2].mean(1), 5, 0); on = np.zeros((len(FV), n)); lf = FV[:, 0] < 0
    for i, nm in enumerate(rig.names): on[:, i] = (lf if nm[0] == 'L' else ~lf) if nm[1:] in ('up', 'fo') else 0
    rig.skin(f, rt, 5, 2, on)
    h = Build(); sn = hd + np.array([(0, .15, -1.55), (0, .55, -1.30), (0, .85, -1.13), (0, 1.10, -1.03), (0, 1.26, -.99)]); h.tube(sn, [.40, .33, .25, .175, .11], 18, 0, (.9, .6, .4)); npos = hd + A(0, 1.30, -.965); h.ball(npos, (.125, .09, .10), 1)
    for s in (-1, 1): h.ball(npos + A(s * .062, .03, -.012), (.062, .07, .07), 1); h.ball(npos + A(s * .07, .088, -.01), (.026, .02, .034), 2, (.2, .1, .1))
    ho = h.obj('MouseSnout', [m['fur'], m['nose'], m['whisk']], c); tv, tq, _ = tube(np.array([sn[0] + (sn[-1] - sn[0]) * u + A(0, 0, .12 * math.sin(u * math.pi)) for u in np.linspace(0, 1, 20)]), np.linspace(.385, .10, 20), 24, False); p, N = scatter(tv, tq, 15000, rng, lambda q: 1 + 2 * (q[:, 1] > .6)); v, q, t, cc = fur(p, N, nrm(A(0, -1, -.35)), np.interp(p[:, 1], [.2, 1.25], [.24, .07]), .0042, np.where((np.abs(p[:, :1]) > .17) & (p[:, 2:] < 4.98), A(1.9, 2.9, 5.5), A(1, 1, 1)), rng, .78, .05); hf = mesh('MouseSnoutFur', v, [q, t], m['fur'], c, attr=cc); wb = Build(); wi = []
    for (s, i), P in W.items():
        u = np.linspace(0, 1, 11); Q = np.stack([np.interp(u, np.linspace(0, 1, 6), P[:, j]) for j in range(3)], 1); ids = wb.tube(Q, .0095 * (1 - .9 * u), 6, 0); w = np.zeros((len(ids), n)); uu = np.r_[np.repeat(u, 6), 0, 1] * 5 - .5
        for z, x in enumerate(uu): x = min(max(x, 0), 4); a = int(min(x, 3)); nm = f'w{"LR"[s > 0]}{i}'; w[z, rig.names.index(nm + str(a))] = 1 - (x - a); w[z, rig.names.index(nm + str(a + 1))] = x - a
        wi.append(w)
    wo = wb.obj('MouseWhiskers', [m['whisk']], c); rig.put(wo, np.vstack(wi))
    for ob in (ho, hf): w = np.zeros((len(ob.data.vertices), n)); w[:, rig.names.index('head')] = 1; rig.put(ob, w)
    return dict(rig=rig, W=W, hd=hd, objs=[o, f, ho, hf, wo])
def animate(M, P, R, paws, touch=None, f0=1, reach=None):
    """P,R camera path/frames (columns right, forward, up). paws[t] = (pos, normal, load, fwd, curl). Arms by IK, whiskers by spring."""
    rig = M['rig']; F = len(P); J = {}; rt, fw, up = R[:, :, 0], R[:, :, 1], R[:, :, 2]; f = np.arange(F)
    for s, t in ((-1, 'L'), (1, 'R')):
        pos, N, load, hf, curl = paws[t]; N = nrm(N); hf = nrm(hf - N * (hf * N).sum(1, keepdims=True)); S = P + rt * s * .78 - up * 1.55 - fw * .05; Wr = pos + N * .135 - hf * .24; E, Wr = ik2(S, Wr, L1, L2, rt * s * .55 - up * .25 + fw * .1 + 0 * P + np.array([0, 0, .0])); Pm = Wr + hf * LP; BR = np.stack([np.cross(hf, N), hf, N], -1); J[t + 'up'] = (S, E, R); J[t + 'fo'] = (E, Wr, R); J[t + 'pa'] = (Wr, Pm, BR); H, T = {n: rig.H[rig.names.index(n)] for n in rig.names}, {n: rig.T[rig.names.index(n)] for n in rig.names}; w0 = H[t + 'pa']
        for i in range(4):
            a, b = f'{t}f{i}a', f'{t}f{i}b'; h0 = Wr + np.einsum('fij,j->fi', BR, H[a] - w0); d = nrm(T[a] - H[a]); ln = np.linalg.norm(T[a] - H[a]); sp = 1 + .35 * load[:, None]; d = nrm(np.stack([d[0] * sp[:, 0], np.full(F, d[1]), 0 * f], 1)); c1 = (.10 + curl)[:, None]; c2 = (-.10 - 1.15 * curl)[:, None]; d1 = nrm(d * np.cos(c1 * .9) + A(0, 0, 1) * np.sin(-curl * .9 + .22 * (1 - load) )[:, None]); d2 = nrm(d * np.cos(1.7 * curl)[:, None] + A(0, 0, -1) * np.sin(1.7 * curl + .05)[:, None]); m1 = h0 + np.einsum('fij,fj->fi', BR, d1) * ln; J[a] = (h0, m1, BR); J[b] = (m1, m1 + np.einsum('fij,fj->fi', BR, d2) * ln, BR)
    sn = .035 * np.sin(f / FPS * 2 * math.pi * 6.2) * np.clip(.35 + noise(f, .8, 5), .1, 1); J['head'] = (P + up * sn[:, None] * .35, P + fw + up * sn[:, None] * 1.35, R); hv = np.gradient(P, axis=0); av = np.stack([(np.gradient(fw, axis=0) * rt).sum(1), (np.gradient(fw, axis=0) * up).sum(1)], 1); lag = spring(np.stack([-(hv * rt).sum(1) * .10 - av[:, 0] * 2.2, -(hv * fw).sum(1) * .05, -(hv * up).sum(1) * .12 - av[:, 1] * 2.2], 1), 5.5, .16)
    for (s, i), W in M['W'].items():
        off = W - M['hd']; u = np.linspace(0, 1, 6); tw = .10 * np.sin(f / FPS * 2 * math.pi * 6.2 + i * .3)[:, None] * u ** 1.3 * np.clip(.4 + noise(f, .8, 5), .15, 1)[:, None]; X = np.repeat(off[None], F, 0).copy(); X[:, :, 1] += tw * 1.6; X[:, :, 0] += np.clip(lag[:, :1], -.6, .6) * u ** 1.8 * 1.6; X[:, :, 1] += np.clip(lag[:, 1:2], -.6, .6) * u ** 1.8 * 1.2; X[:, :, 2] += np.clip(lag[:, 2:], -.6, .6) * u ** 1.8 * 1.6
        if touch is not None: tt = touch[s][:, None]; X[:, :, 0] -= s * tt * u ** 1.6 * 1.5; X[:, :, 1] -= tt * u ** 1.6 * .9
        seg = np.linalg.norm(np.diff(off, axis=0), axis=1)
        for k in range(1, 6): X[:, k] = X[:, k - 1] + nrm(X[:, k] - X[:, k - 1]) * seg[k - 1]
        G = P[:, None] + np.einsum('fij,fkj->fki', R, X) + (up * sn[:, None] * .6)[:, None]
        for k in range(5): J[f'w{"LR"[s > 0]}{i}{k}'] = (G[:, k], G[:, k + 1], R)
    rig.pose(J, R, f0)
def gait(P, R, surf, f0=1, stride=2.3, ahead=2.15, wide=.72, duty=.6, lift=.55, phase=0., extra=None):
    """Plants each paw on a surface. surf.project(point, frame)->param, surf.at(param, frames)->pos,normal. Returns paws dict and footfalls."""
    F = len(P); ph = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] / stride + phase; ph = ph + np.linspace(0, 1e-4, F); out, hits = {}, []
    for s, t, o in ((-1, 'L', 0.), (1, 'R', .5)):
        q = ph + o; k0, k1 = int(np.floor(q[0])) - 1, int(np.ceil(q[-1])) + 2; cyc = {}
        for k in range(k0, k1 + 1):
            fm = float(np.interp(k + duty * .5, q, np.arange(F))); i = int(round(fm)); p = P[i] + R[i, :, 1] * ahead + R[i, :, 0] * s * wide - R[i, :, 2] * 1.6; cyc[k] = surf.project(p, i); a, b = np.searchsorted(q, k), np.searchsorted(q, k + duty); hits.append((t, k, max(0, a), min(F, b), cyc[k]))
        pos = np.zeros((F, 3)); N = np.zeros((F, 3)); load = np.zeros(F); fr = np.arange(F); K = np.floor(q).astype(int); u = q - K
        for k in np.unique(K):
            j = np.where(K == k)[0]; p0, n0 = surf.at(cyc[k], j); p1, n1 = surf.at(cyc[min(k + 1, k1)], j); w = sm((u[j] - duty) / (1 - duty))[:, None]; pos[j] = p0 * (1 - w) + p1 * w + nrm(n0 * (1 - w) + n1 * w) * (np.sin(np.pi * w) * lift); N[j] = n0 * (1 - w) + n1 * w; load[j] = np.clip(np.minimum(u[j] / .08, (duty - u[j]) / .10), 0, 1) if len(j) else 0
        out[t] = [pos, N, load, R[:, :, 1].copy(), .12 + .35 * (1 - load)]
    return out, hits
