"""Whole harvest mouse: spine, head, ears, 4 legs, tail; fur on the skinned body."""
from lib import *
import mouse
def build(c, name, seed=1, sc=1.):
    m = mouse.M_(); eye = mat('meye', (.006, .004, .004), .05, coat=1.); b = Build(); tag = []; sp = [A(0, -2.6, 1.3), A(0, -1.3, 1.65), A(0, 0, 1.6), A(0, 1.2, 1.6), A(0, 2.0, 1.8)]; bones = {f's{i}': (sp[i], sp[i + 1]) for i in range(4)}; bones['head'] = (sp[4], A(0, 3.7, 1.65)); u = np.linspace(0, 1, 22)[:, None]; Y = -2.9 + u[:, 0] * 5.2; r = np.interp(Y, [-2.9, -2.4, -1.2, .2, 1.3, 2.3], [.25, .95, 1.35, 1.2, .95, .8]); i0 = b.tube(np.stack([0 * Y, Y, np.interp(Y, [-2.6, -1.3, 0, 1.2, 2.0], [1.3, 1.65, 1.6, 1.6, 1.8])], 1), r, 20, 0); nb = b.n
    y = np.linspace(1.6, 3.85, 18); rh = np.interp(y, [1.6, 2.1, 2.6, 3.1, 3.5, 3.85], [.55, .88, .90, .62, .36, .14]); b.tube(np.stack([0 * y, y, np.interp(y, [1.6, 2.6, 3.85], [1.85, 1.85, 1.52])], 1), rh, 18, 0); nh = b.n; tag.append((0, nb, None)); tag.append((nb, nh, 'head')); L = [sp, None]
    def part(n, ids): tag.append((ids[0], ids[-1] + 1, n))
    part('head', b.ball((0, 3.88, 1.55), (.14, .10, .11), 1))
    for s in (-1, 1):
        part('head', b.ball((s * .60, 2.92, 2.12), (.20, .22, .22), 2)); e = 'LR'[s > 0]; bones[e + 'ear'] = (A(s * .55, 2.1, 2.5), A(s * 1.0, 1.9, 3.3)); d = nrm(A(s * .45, -.2, .8)); part(e + 'ear', b.ball(A(s * .55, 2.1, 2.5) + d * .5, (.52, .09, .62), 1, (1.1, .9, .85), 16, 10, np.array(look_z(d, A(s * .25, 1, 0)))))
        for k in range(5): a = -.5 + k * .3; q = np.linspace(0, 1, 7)[:, None]; part('head', b.tube(A(s * .25, 3.6, 1.45) + nrm(A(s, .35 - .1 * k, a * .6)) * q * 2.0 - A(0, .2, .25) * q ** 2, .013 * (1 - .9 * q[:, 0]), 5, 3))
        for g, (yy, zz, l) in (('f', (1.2, 1.1, (.75, .75, .3))), ('h', (-1.7, 1.2, (1.0, 1.0, .75)))):
            p = [A(s * .75, yy, zz)]; 
            for k, dd in enumerate((A(s * .2, -.3 if g == 'f' else .7, -.5), A(s * .05, .25 if g == 'f' else -.6, -.8), A(0, 1, -.1))): p.append(p[-1] + nrm(dd) * l[k]); bones[e + g + str(k)] = (p[k], p[k + 1]); part(e + g + str(k), b.tube(np.linspace(p[k], p[k + 1], 5), [(.48, .44, .38, .32, .28), (.28, .2, .15, .12, .11), (.12, .15, .16, .14, .09)][k], 9, 0 if k == 0 else 1, (.9, .8, .8)))
            for j in range(4): dd = nrm(A((j - 1.5) * .28, 1, -.1)); part(e + g + '2', b.tube(np.array([p[3] - dd * .08, p[3] + dd * .12, p[3] + dd * .28]), [.05, .05, .02], 6, 1))
    T = [A(0, -2.8, 1.2)]
    for k in range(8): T.append(T[-1] + A(0, -.72, -.10 if k < 4 else 0)); bones[f't{k}'] = (T[k], T[k + 1])
    q = np.linspace(0, 1, 40); Tq = np.stack([np.interp(q, np.linspace(0, 1, 9), np.array(T)[:, j]) for j in range(3)], 1); t0 = b.n; b.tube(Tq, np.linspace(.16, .035, 40), 8, 1, (.75, .6, .5)); t1 = b.n
    rig = Rig(name + 'Rig', bones, c); V = np.vstack(b.V); n = len(rig.names); only = np.zeros((len(V), n)); ix = rig.names.index
    for i in range(4): only[:nb, ix(f's{i}')] = 1
    for a, z, nm in tag[1:]: only[a:z] = 0; only[a:z, ix(nm)] = 1
    for k in range(8): only[t0:t1, ix(f't{k}')] = 1
    only[only.sum(1) == 0, ix('s0')] = 1; o = b.obj(name, [m['fur'], m['skin'], eye, m['whisk']], c); W = rig.skin(o, V, 5, 3, only); Q = np.vstack([x for x, mm in zip(b.Q, b.mq) if mm[0] == 0]); rng = np.random.default_rng(seed); p, N = scatter(V, Q, 17000, rng); from mathutils.kdtree import KDTree; kd = KDTree(len(V)); [kd.insert(x, z) for z, x in enumerate(V)]; kd.balance(); idx = np.array([kd.find(x)[1] for x in p]); leg = p[:, 2] < .7; hd = p[:, 1] > 2.2; near = np.minimum(np.linalg.norm(p - A(.6, 2.92, 2.12), axis=1), np.linalg.norm(p - A(-.6, 2.92, 2.12), axis=1)) < .3; keep = ~near; p, N, idx, hd = p[keep], N[keep], idx[keep], hd[keep]; und = np.clip((1.25 - p[:, 2]) * 1.6, 0, 1)[:, None] * (~leg[keep][:, None]); col = A(1, 1, 1) * (1 - und) + A(1.8, 3., 5.6) * und; ln = np.where(hd, np.interp(p[:, 1], [2.2, 3.8], [.30, .07]), .42); v, q, t, cc = fur(p, N, A(0, -1, -.15), ln * rng.uniform(.7, 1.2, len(p)), .010, col, rng, .66, .1); fo = mesh(name + 'Fur', v, [q, t], m['fur'], c, attr=cc); rig.put(fo, np.repeat(W[idx], 5, 0)); rig.o.scale = (sc,) * 3; return dict(rig=rig, objs=[o, fo])
def look_z(d, f): d = nrm(d); x = nrm(np.cross(f, d)); y = np.cross(d, x); return np.stack([x, y, d], 1)
def animate(M, pos, yaw, f0=1, curl=None, hp=None, hy=None, breathe=1., crouch=None, hold=None, seed=0, hands=None):
    """rest-space pose: curl bends the spine round, hp/hy head pitch & yaw, crouch lowers the body; feet stay planted"""
    rg = M['rig']; F = len(pos); f = np.arange(F); z = np.zeros(F); curl = z if curl is None else curl; hp = z if hp is None else hp; hy = z if hy is None else hy; cr = z if crouch is None else crouch; H = {n: rg.H[i] for i, n in enumerate(rg.names)}; T = {n: rg.T[i] for i, n in enumerate(rg.names)}; cy, sy = np.cos(yaw), np.sin(yaw); O = np.zeros((F, 3, 3)); O[:, 0, 0], O[:, 0, 1], O[:, 1, 0], O[:, 1, 1], O[:, 2, 2] = cy, -sy, sy, cy, 1; w = lambda v: pos + np.einsum('fij,fj->fi', O, np.broadcast_to(v, (F, 3))); br = .045 * np.sin(f / FPS * 2 * math.pi * 2.3 + seed) * breathe; J = {}; h = np.broadcast_to(H['s0'], (F, 3)) + np.stack([z, z, br - cr], 1); a = -curl * 1.5
    for i in range(4): d = T[f's{i}'] - H[f's{i}']; L = np.linalg.norm(d); e = h + np.stack([-np.sin(a) * d[1], np.cos(a) * d[1], d[2] + br * .3], 1); Rz = np.zeros((F, 3, 3)); Rz[:, 0, 0], Rz[:, 0, 1], Rz[:, 1, 0], Rz[:, 1, 1], Rz[:, 2, 2] = np.cos(a), -np.sin(a), np.sin(a), np.cos(a), 1; J[f's{i}'] = (w(h), w(e), O @ Rz); h = e; a = a + curl * 1.0
    a = a + hy; c, s = np.cos(a), np.sin(a); cp, sp = np.cos(hp), np.sin(hp); fw = np.stack([-s * cp, c * cp, sp], 1); rt = np.stack([c, s, z], 1); up = np.cross(rt, fw); HR = np.stack([rt, fw, up], -1); HW = O @ HR; J['head'] = (w(h), w(h + fw * 1.7), HW)
    for e in 'LR': o = H[e + 'ear'] - H['head']; d = T[e + 'ear'] - H[e + 'ear']; tw = .12 * np.clip(noise(f, 2.2, seed + ord(e)), 0, 1); dd = d + np.stack([tw, -tw * 2, z], 1); hh = h + np.einsum('fij,j->fi', HR, o); J[e + 'ear'] = (w(hh), w(hh + np.einsum('fij,fj->fi', HR, dd)), HW)
    for e, sg in (('L', -1), ('R', 1)):
        for g, sn in (('f', 's3'), ('h', 's0')):
            l = [np.linalg.norm(T[e + g + str(k)] - H[e + g + str(k)]) for k in range(3)]; bR = J[sn][2]; hh = J[sn][0] + np.einsum('fij,j->fi', bR, H[e + g + '0'] - H[sn]); ft = T[e + g + '2'].copy(); an = H[e + g + '2']; ank = w(A(an[0], an[1], .17)); 
            if g == 'f' and hands is not None: ank = ank * (1 - hands[1][:, None]) + (hands[0] + np.einsum('fij,j->fi', O, A(sg * .28, -.1, 0))) * hands[1][:, None]
            kn, ank = ik2(hh, ank, l[0], l[1], np.einsum('fij,j->fi', O, A(sg * .3, 1. if g == 'h' else -1., .2))); fd = np.einsum('fij,j->fi', O, A(sg * .12, 1, 0)); J[e + g + '0'] = (hh, kn, O); J[e + g + '1'] = (kn, ank, O); J[e + g + '2'] = (ank, ank + nrm(fd) * l[2], O)
    h = J['s0'][0]; a = math.pi + curl * 2.2; zz = pos[:, 2:] * 0
    for k in range(8): L = .72; b_ = a + curl * (.35 * k) + .10 * np.sin(f / FPS * 2 + k * .7 + seed); d = np.einsum('fij,fj->fi', O, np.stack([-np.sin(b_), np.cos(b_), np.full(F, -.20 if k < 5 else 0)], 1)); e = h + nrm(d) * L; J[f't{k}'] = (h, e, O); h = e
    rg.pose(J, O, f0)
