"""The cat: full skeleton (spine, neck, head, jaw, ears, four legs, toes, claws, tail), smooth-blended body, tabby fur."""
from lib import *
def M_():
    f = mat('catfur', (.46, .36, .265), .8, tr=.12, sheen=.4); u = mat('catunder', (.20, .15, .11), .85); n = mat('catnose', (.42, .16, .14), .35, sss=.3, coat=.3); p = mat('catpad', (.10, .06, .055), .5, bump=.4, bs=6); cl = mat('catclaw', (.80, .72, .62), .18, coat=.8, sss=.2); e = mat('cateye', (1, 1, 1), .05, coat=1., emit=.9, spec=.6); mo = mat('catmouth', (.33, .07, .07), .35, coat=.4); w = mat('catwhisk', (.9, .9, .88), .3); return [u, f, n, p, cl, e, mo, w]
def blob(name, els, res=.55):
    """smooth union of spheres -> (verts, faces)"""
    mb = bpy.data.metaballs.new(name); mb.resolution = mb.render_resolution = res; mb.threshold = .05
    for c, r in els: e = mb.elements.new(); e.co = c; e.radius = r * 1.32; e.stiffness = 2.
    o = bpy.data.objects.new(name, mb); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); V = np.array([v.co for v in me.vertices]); Q = np.array([list(p.vertices) for p in me.polygons if len(p.vertices) == 4]).reshape(-1, 4); T = np.array([list(p.vertices) for p in me.polygons if len(p.vertices) == 3]).reshape(-1, 3); bpy.data.objects.remove(o); return V, Q, T
HC = A(0, 32, 30)                     # head centre in rest pose (cat faces +Y, feet on z=0)
def build(c='CAT'):
    m = M_(); b = Build(); tag = []; rng = np.random.default_rng(3); add = lambda n, ids: tag.append((n, len(ids))); sp = [A(0, -20, 22), A(0, -9, 23.5), A(0, 3, 23.5), A(0, 14, 23), A(0, 23, 27)]; bones = {f's{i}': (sp[i], sp[i + 1]) for i in range(4)}; bones['head'] = (HC - A(0, 5, 1), HC + A(0, 5, -.5)); bones['jaw'] = (HC + A(0, .5, -3.2), HC + A(0, 5.5, -3.9)); skins = []
    V, Q, T = blob('cb', [(A(0, -20, 21), 7.), (A(0, -14, 21.5), 7.4), (A(0, -7, 21.5), 7.6), (A(0, 0, 21.5), 7.6), (A(0, 7, 21.5), 7.6), (A(0, 13, 21.5), 7.4), (A(0, 18, 23.5), 6.4), (A(0, 22.5, 26), 5.4), (A(0, 26, 28), 5.)], 1.3); ids = b.add(V, Q, T, 0); skins.append(('body', ids[0], ids[-1] + 1, V, Q, T))
    H = lambda x, y, z: HC + A(x, y, z); V, Q, T = blob('ch', [(H(0, 0, .6), 5.0), (H(-1.9, .9, 1.4), 3.4), (H(1.9, .9, 1.4), 3.4), (H(-2.9, .6, -1.2), 3.0), (H(2.9, .6, -1.2), 3.0), (H(0, 3.1, .4), 2.5), (H(0, 4.6, -.9), 1.75), (H(-1.05, 5.1, -1.95), 1.45), (H(1.05, 5.1, -1.95), 1.45)], .42); ids = b.add(V, Q, T, 0); skins.append(('head', ids[0], ids[-1] + 1, V, Q, T))
    V, Q, T = blob('cj', [(H(0, 2.2, -3.0), 1.9), (H(0, 4.3, -3.35), 1.3)], .4); ids = b.add(V, Q, T, 0); skins.append(('jaw', ids[0], ids[-1] + 1, V, Q, T))
    for n, a, z, *_ in skins: tag.append((n, z - a))
    add('head', b.ball(H(0, 3.1, -2.35), (2.1, 2.4, .5), 6)); add('jaw', b.ball(H(0, 4.0, -2.75), (1.35, 2.2, .35), 6, (1.4, 1.2, 1.2))); add('head', b.ball(H(0, 6.45, -1.0), (.62, .34, .42), 2)); add('head', b.tube(np.array([H(0, 6.55, -1.25), H(0, 6.45, -2.0)]), .07, 6, 6))
    for s in (-1, 1):
        ex, nu, nv = H(s * 2.15, 4.05, 1.25), 44, 31; d = nrm(A(s * .34, 1, .06)); X = nrm(np.cross(d, A(0, 0, 1))); Y = np.cross(X, d); th = np.linspace(0, math.pi * .62, nv); ph = np.arange(nu) * 2 * math.pi / nu; D = np.stack([np.outer(np.sin(th), np.cos(ph)), np.outer(np.sin(th), np.sin(ph)), np.outer(np.cos(th), np.ones(nu))], -1).reshape(-1, 3); W = D[:, :1] * X + D[:, 1:2] * Y + D[:, 2:] * d; px, pz = D[:, 0], D[:, 1]; rr = np.hypot(px, pz); pupil = (px / .30) ** 2 + (pz / .62) ** 2 < 1; iris = rr < .80; col = np.where(pupil[:, None], A(.002, .002, .002), np.where(iris[:, None], A(.62, .66, .06) * (.55 + .6 * rr[:, None] + .25 * np.sin(np.arctan2(pz, px) * 23)[:, None]), A(.03, .02, .015))); i = np.arange(nv - 1)[:, None] * nu; j = np.arange(nu)[None]; k = (j + 1) % nu; add('head', b.add(ex + W * 1.42, np.stack([i + j, i + nu + j, i + nu + k, i + k], -1).reshape(-1, 4), None, 5, col))
        for up, a0 in ((1, .62), (-1, -.60)):                 # eyelid rims
            q = np.linspace(-1, 1, 15); add('head', b.tube(np.stack([ex + (X * u * .98 + Y * (a0 * (1 - u * u) + .10 * u * s) + d * (1.0 - .42 * u * u)) * 1.42 for u in q]), .20, 7, 2, (.12, .12, .12)))
        e = 'LR'[s > 0]; eb = H(s * 2.9, -.5, 4.2); et = H(s * 4.4, -.4, 9.2); bones[e + 'ear'] = (eb, et); V = []; n = 11
        for w_ in range(2):
            for i in range(n):
                u = i / (n - 1); wd = 2.5 * (1 - u) ** .75 + .05
                for j in range(9): a = (j / 8 - .5) * 2; V.append(eb + (et - eb) * u + nrm(A(1, s * .25, 0)) * a * wd + A(0, 1, 0) * (abs(a) ** 2 * wd * .55 - .25 * w_ * (1 - u) - .2))
        V = np.array(V); i = np.arange(n - 1)[:, None] * 9; j = np.arange(8)[None]; q = np.stack([i + j, i + j + 1, i + 10 + j, i + 9 + j], -1).reshape(-1, 4); ids = b.add(V[:n * 9], q, None, 2, (.9, .8, .75)); add(e + 'ear', ids); ids = b.add(V[n * 9:], q[:, ::-1], None, 0); add(e + 'ear', ids); skins.append((e + 'ear', ids[0], ids[-1] + 1, V[n * 9:], q[:, ::-1], np.zeros((0, 3), int)))
        for i in range(9): r0 = H(s * (1.3 + .2 * (i % 3)), 5.9 - .25 * (i % 3), -1.6 - .3 * (i // 3)); dd = nrm(A(s, .18 - .10 * (i % 3), .25 - .22 * (i // 3))); q = np.linspace(0, 1, 9)[:, None]; add('head', b.tube(r0 + dd * q * rng.uniform(7, 9.5) - A(0, .6, 1.3) * q ** 2, .035 * (1 - .9 * q[:, 0]), 5, 7))
        add('head', b.tube(np.array([H(s * 1.0, 5.3, -2.5), H(s * 1.0, 5.45, -3.2), H(s * .95, 5.35, -3.75)]), [.24, .17, .02], 8, 4)); add('jaw', b.tube(np.array([H(s * .8, 5.0, -2.9), H(s * .8, 5.05, -2.35), H(s * .8, 5.0, -2.05)]), [.18, .12, .02], 8, 4))
        for g, p in (('f', [A(s * 4.2, 14, 20), A(s * 4.4, 11.5, 11), A(s * 4.2, 13.5, 2.6), A(s * 4.2, 16.5, 1.3)]), ('h', [A(s * 4.2, -18, 20), A(s * 4.8, -13.5, 11.5), A(s * 4.6, -21, 6.5), A(s * 4.6, -18, 1.3)])):
            rr = ((3.6, 2.5), (2.35, 1.5), (1.65, .8))
            for k in range(3): n_ = e + g + str(k); bones[n_] = (p[k], p[k + 1]); u = np.linspace(0, 1, 14)[:, None]; V, Q, T = tube(p[k] + (p[k + 1] - p[k]) * u, rr[k][0] + (rr[k][1] - rr[k][0]) * u[:, 0], 18); ids = b.add(V, Q, T, 0); add(n_, ids); skins.append((n_, ids[0], ids[-1] + 1, V, Q, np.zeros((0, 3), int)))
            P3 = p[3] if g == 'f' else p[3] + A(0, 1, 0); fw = A(0, 1, 0)
            for i in range(4):
                dx = (i - 1.5) * .98; t0 = P3 + A(s * 0 + dx, -.3 - .35 * abs(i - 1.5) + .4, .1); t1 = t0 + A(dx * .14, 1.35, -.1); n_ = f'{e}{g}t{i}'; bones[n_] = (t0, t1); V, Q, T = blob('ct', [(t0, .78), ((t0 + t1) / 2, .84), (t1, .72)], .28); ids = b.add(V, Q, T, 0); add(n_, ids); skins.append((n_, ids[0], ids[-1] + 1, V, Q, T)); add(n_, b.ball(t1 + A(0, -.25, -.55), (.42, .55, .28), 3)); cb = t1 + A(0, .35, .15); ct = cb + A(0, 1.15, -1.1); n2 = f'{e}{g}c{i}'; bones[n2] = (cb, ct); u = np.linspace(0, 1, 10)[:, None]; add(n2, b.tube(cb * (1 - u) ** 2 + 2 * u * (1 - u) * (cb + A(0, .95, .12)) + ct * u ** 2, np.linspace(.24, .012, 10), 9, 4))
            add(e + g + '2', b.ball(P3 + A(0, -.5, -1.0), (1.05, .8, .35), 3))
    T_ = [A(0, -25, 22)]
    for k in range(7): T_.append(T_[-1] + A(0, -3.6, -.9 + .25 * k)); bones[f't{k}'] = (T_[k], T_[k + 1]); u = np.linspace(0, 1, 6)[:, None]; V, Q, T = tube(T_[k] + (T_[k + 1] - T_[k]) * u, 1.5 - .09 * k, 12); ids = b.add(V, Q, T, 0); add(f't{k}', ids); skins.append((f't{k}', ids[0], ids[-1] + 1, V, Q, np.zeros((0, 3), int)))
    rig = Rig('CatRig', bones, c); ix = rig.names.index; n = len(rig.names); AV = np.vstack(b.V); o = b.obj('Cat', m, c); W = np.zeros((b.n, n)); i = 0; own = {}
    for nm, k in tag: 
        if nm != 'body': W[i:i + k, ix(nm)] = 1
        else: own['body'] = (i, i + k)
        i += k
    L2 = lambda V, q: np.stack([(lambda ab: 1 / (np.linalg.norm(V - rig.H[ix(z)] - np.clip(((V - rig.H[ix(z)]) @ ab) / (ab @ ab), 0, 1)[:, None] * ab, axis=1) + .5) ** 4)(rig.T[ix(z)] - rig.H[ix(z)]) for z in q], 1); a, z = own['body']; q = ['s0', 's1', 's2', 's3']; w = L2(AV[a:z], q); W[a:z][:, [ix(x) for x in q]] = w / w.sum(1, keepdims=True); WB = W
    for e in 'LR':          # soften leg joints
        for g in 'fh':
            for k in (1, 2):
                p_, c_ = ix(e + g + str(k - 1)), ix(e + g + str(k)); d = np.linalg.norm(AV - rig.H[c_], axis=1); w = np.clip(.5 - d / 7., 0, .5); ia = WB[:, c_] == 1; ip = WB[:, p_] == 1; WB[ia, p_] = w[ia]; WB[ia, c_] = 1 - w[ia]; WB[ip, c_] = w[ip]; WB[ip, p_] = 1 - w[ip]
    rig.put(o, WB); from mathutils.kdtree import KDTree; FV, FQ, FT, FC, FW = [], [], [], [], []; k0 = 0
    cnt = dict(body=46000, head=42000, jaw=4200, Lear=2600, Rear=2600)
    for nm, a, z, V, Q, T in skins:
        g = nm[1:2]; leg = nm[0] in 'LR' and g in 'fh'; cn = cnt.get(nm, 11000 if leg and nm[2] in '01' else 10000 if leg and nm[2] == '2' else 6000 if leg else 2200); F_ = np.vstack([x for x in (Q, np.c_[T, T[:, 2:]] if len(T) else np.zeros((0, 4), int)) if len(x)]); p, N = scatter(V, F_, cn, rng); cen = V.mean(0); flip = (N * (p - cen)).sum(1) < 0
        if not nm.endswith('ear'): N[flip] *= -1
        q = p - HC; lay = A(0, -1, -.25); ln = 1.25; wd = .026
        if nm == 'head': ln = np.interp(q[:, 1], [-4, 1, 4, 6.2], [1.5, 1.15, .55, .22]); eye = np.minimum(np.linalg.norm(p - HC - A(2.3, 4.6, 1.25), axis=1), np.linalg.norm(p - HC - A(-2.3, 4.6, 1.25), axis=1)); nos = np.linalg.norm((q - A(0, 6.4, -1.0)) * A(1, 1, 1.3), axis=1); mo = (q[:, 2] < -2.75) & (q[:, 1] > 1.5) & (np.abs(q[:, 0]) < 1.5); keep = (eye > 1.38) & (nos > .62) & ~mo; lay = nrm(np.c_[q[:, 0] * .5, -np.ones(len(q)) * 2, q[:, 2] * .35]); wd = .020
        elif nm == 'jaw': ln, wd, keep = .55, .018, q[:, 2] < -2.85
        elif nm.endswith('ear'): ln, wd, keep, lay = .5, .016, np.ones(len(p), bool), nrm(rig.T[ix(nm)] - rig.H[ix(nm)])
        elif leg: keep = np.ones(len(p), bool); ln, wd, lay = (1.0, .024, A(0, -.35, -1)) if nm[2] in '01' else (.42, .018, A(0, .6, .2)); ln = ln * (1 if nm[2] in '01' else np.where(p[:, 2] < .6, .4, 1))
        else: keep = np.ones(len(p), bool)
        st = np.sin(p[:, 1] * .62 + 1.1 * np.sin(p[:, 2] * .22) + .6 * np.sin(p[:, 0] * .5)); dark = np.clip(st * 2.2 - .55, 0, 1)
        if nm == 'head': dark = np.clip(np.sin(q[:, 0] * 2.5) * 2.4 - .6, 0, 1) * np.clip((q[:, 2] - 2.0) / 1.2, 0, 1) + np.clip(np.sin(q[:, 2] * 1.9 + np.abs(q[:, 0]) * .8) * 2 - .8, 0, 1) * np.clip((np.abs(q[:, 0]) - 2.6) / 1., 0, 1)
        if leg: dark = np.clip(np.sin(p[:, 2] * 1.25) * 2.4 - 1.0, 0, 1) * (nm[2] in '01')
        white = np.zeros(len(p)); 
        if nm == 'head': white = np.clip((-.9 - q[:, 2]) * .9, 0, 1) * np.clip((q[:, 1] - 2.0) / 1.5, 0, 1)
        if nm == 'jaw': white[:] = 1
        if nm == 'body': white = np.clip((18.0 - p[:, 2]) / 2.5, 0, 1)
        if leg and nm[2] not in '01': white[:] = .85
        cl = A(1, 1, 1) * (1 - .72 * np.clip(dark, 0, 1))[:, None]; cl = cl * (1 - white[:, None]) + A(2.6, 3.1, 3.7) * white[:, None]; p, N, cl = p[keep], N[keep], cl[keep]; ln = np.broadcast_to(ln, len(keep))[keep]; lay = np.broadcast_to(lay, (len(keep), 3))[keep]; v, qd, tr, cc = fur(p, N, lay, ln * rng.uniform(.7, 1.2, len(p)), wd, cl, rng, .70, .08); kd = KDTree(z - a); [kd.insert(x, i) for i, x in enumerate(V)]; kd.balance(); idx = np.array([kd.find(x)[1] for x in p]) + a; FV.append(v); FQ.append(qd + k0); FT.append(tr + k0); FC.append(cc); FW.append(np.repeat(WB[idx], 5, 0)); k0 += len(v)
    fo = mesh('CatFur', np.vstack(FV), [np.vstack(FQ), np.vstack(FT)], m[1], c, attr=np.vstack(FC)); rig.put(fo, np.vstack(FW)); return dict(rig=rig, objs=[o, fo])
def animate(K, chest, hips, headpos, headdir, paws, hind, claws, jaw, tail, f0=1, headroll=None):
    """chest/hips/headpos (F,3) world; headdir (F,3); paws {L,R}: (pos, fwd, down) of the front feet; hind {L,R}: pos; claws {L,R}: 0..1 extension; jaw 0..1"""
    rg = K['rig']; F = len(chest); H = {n: rg.H[i] for i, n in enumerate(rg.names)}; T = {n: rg.T[i] for i, n in enumerate(rg.names)}; f = np.arange(F); J = {}; ax = nrm(chest - hips); R = look(ax); q = [hips, hips + (chest - hips) / 3 + R[:, :, 2] * .8, hips + (chest - hips) * 2 / 3 + R[:, :, 2] * .8, chest, None]; nk = headpos - nrm(headdir) * 4.; q[4] = nk
    for i in range(4): J[f's{i}'] = (q[i], q[i + 1], R)
    HR = look(headdir, headroll); w = lambda v: headpos + np.einsum('fij,j->fi', HR, v - HC); J['head'] = (w(H['head']), w(T['head']), HR); a = -jaw * .62; c, s = np.cos(a), np.sin(a); d = T['jaw'] - H['jaw']; Rj = np.zeros((F, 3, 3)); Rj[:, 0, 0] = 1; Rj[:, 1, 1] = c; Rj[:, 1, 2] = -s; Rj[:, 2, 1] = s; Rj[:, 2, 2] = c; JR = HR @ Rj; h = w(H['jaw']); J['jaw'] = (h, h + np.einsum('fij,j->fi', JR, d), JR)
    for e, sg in (('L', -1), ('R', 1)):
        J[e + 'ear'] = (w(H[e + 'ear']), w(H[e + 'ear']) + np.einsum('fij,fj->fi', HR, (T[e + 'ear'] - H[e + 'ear']) + np.stack([sg * 1.4 * jaw, -2.2 * jaw - .25 * np.sin(f * .23 + sg), -1.2 * jaw], 1)), HR)
        for g in 'fh':
            l = [np.linalg.norm(T[e + g + str(k)] - H[e + g + str(k)]) for k in range(3)]
            if g == 'f': pos, fw, up = paws[e]; fw = nrm(np.broadcast_to(fw, (F, 3))); up = nrm(np.broadcast_to(up, (F, 3))); up = nrm(up - fw * (up * fw).sum(1, keepdims=True)); BR = np.stack([np.cross(fw, up), fw, up], -1); wr = pos - fw * 2.6 + up * 1.5; S = chest + np.einsum('fij,j->fi', R, A(sg * 4.2, 0, -2.5)); pole = -ax + R[:, :, 2] * -.2
            else: pos = hind[e]; fw = nrm(ax * A(1, 1, .0) + 1e-6); up = A(0, 0, 1) + 0 * fw; BR = look(fw); wr = pos - fw * 2.2 + up * 5.; S = hips + np.einsum('fij,j->fi', R, A(sg * 4.2, 2, -2)); pole = ax
            l1 = np.full((F, 1), l[0]); reach = np.linalg.norm(wr - S, axis=1, keepdims=True); k_ = np.maximum(1, reach / ((l[0] + l[1]) * .985)); kn, w2_ = ik2(S, S + (wr - S) / k_, l[0], l[1], pole + 0 * S); wr = wr if g == 'f' else w2_
            
            if g == 'f': kn = wr + nrm(kn - wr) * l[1]           # keep the foot where it lands even at full stretch
            J[e + g + '0'] = (kn - nrm(kn - S) * l[0] if g == 'f' else S, kn, R); J[e + g + '1'] = (kn, wr, R); ft = wr + fw * l[2] * (1 if g == 'f' else .75) - up * (1.35 if g == 'f' else 3.4); ft = wr + nrm(ft - wr) * l[2]; J[e + g + '2'] = (wr, ft, BR); base = T[e + g + '2']; ext = claws[e] if g == 'f' else 0 * f
            for i in range(4):
                n1, n2 = f'{e}{g}t{i}', f'{e}{g}c{i}'; off = H[n1] - base; sp = 1 + .55 * ext; h = ft + np.einsum('fij,fj->fi', BR, np.stack([off[0] * sp, np.full(F, off[1]), np.full(F, off[2])], 1)); d = T[n1] - H[n1]; a = -.30 * ext + .18 * (1 - ext); dd = np.stack([d[0] + off[0] * .55 * ext, d[1] * np.cos(a), d[1] * np.sin(a)], 1); t = h + np.einsum('fij,fj->fi', BR, dd); J[n1] = (h, t, BR); cb = t + np.einsum('fij,fj->fi', BR, np.stack([0 * f, .35 * (ext * 1.5 - .9), .15 + 0 * f], 1)); cd = T[n2] - H[n2]; cd = np.stack([off[0] * .25 * ext, cd[1] * (.3 + .7 * ext), cd[2] * (.4 + .6 * ext)], 1); J[n2] = (cb, cb + np.einsum('fij,fj->fi', BR, cd), BR)
    h = hips - ax * 5
    for k in range(7): a = tail + .35 * np.sin(f / FPS * 3.2 - k * .55); d = nrm(-ax * np.cos(a * .5)[:, None] + R[:, :, 0] * np.sin(a)[:, None] * .7 + A(0, 0, 1) * (.15 + .10 * k)); e_ = h + d * 3.7; J[f't{k}'] = (h, e_, R); h = e_
    rg.pose(J, R, f0)
def look(fw, roll=None):
    from env import look as L; return L(fw, roll)
