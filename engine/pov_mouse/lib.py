"""Shared tools: meshes, skeletons (real armatures driven by solved joint positions), skinning, fur, mesh caches."""
import bpy, numpy as np, math, os
from mathutils import Matrix, Vector, Quaternion
FPS = 24; NF = 1152
A = lambda *x: np.array(x, float)
def nrm(v, ax=-1): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=ax, keepdims=True) + 1e-9)
def sm(x, a=0., b=1.): u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def key(f, pts):
    """smooth interpolation through (frame, value) keys, works for vectors; monotone-ish cubic"""
    t = A(*[p[0] for p in pts]); v = np.array([np.atleast_1d(p[1]) for p in pts], float); f = np.atleast_1d(np.asarray(f, float)); d = np.diff(v, axis=0) / np.diff(t)[:, None]; m = np.zeros_like(v)
    if len(t) > 2: a, b = d[:-1], d[1:]; m[1:-1] = np.where(a * b > 0, 2 * a * b / (a + b + 1e-12 * np.sign(a + b + 1e-12)), 0)
    i = np.clip(np.searchsorted(t, f, 'right') - 1, 0, len(t) - 2); h = (t[i + 1] - t[i])[:, None]; u = np.clip((f[:, None] - t[i][:, None]) / h, 0, 1); o = (2 * u ** 3 - 3 * u ** 2 + 1) * v[i] + (u ** 3 - 2 * u ** 2 + u) * h * m[i] + (-2 * u ** 3 + 3 * u ** 2) * v[i + 1] + (u ** 3 - u ** 2) * h * m[i + 1]
    return o[:, 0] if o.shape[1] == 1 else o
def spring(x, freq=3., zeta=.35, fps=FPS, v0=0.):
    """second order follow of a signal (frames on axis 0): inertia, overshoot, settle"""
    x = np.asarray(x, float); y = np.zeros_like(x); p = x[0].copy() if x.ndim > 1 else x[0]; v = p * 0 + v0; w = 2 * math.pi * freq; n = 8; dt = 1 / fps / n
    for i in range(len(x)):
        for _ in range(n): v = v + dt * (w * w * (x[i] - p) - 2 * zeta * w * v); p = p + dt * v
        y[i] = p
    return y
def noise(f, rate, seed, amp=1.):
    r = np.random.default_rng(seed).uniform(-1, 1, 4000); u = np.asarray(f, float) / FPS * rate + 50; i = np.floor(u).astype(int) % 3990; w = u - np.floor(u); w = w * w * (3 - 2 * w); return amp * (r[i] * (1 - w) + r[i + 1] * w)
# ---------- objects
def coll(name):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c
def mesh(name, V, Fs, mats, c, mi=None, smooth=True, attr=None):
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); loops = np.concatenate([np.asarray(f).ravel() for f in Fs if len(f)]).astype(np.int32); tot = np.concatenate([np.full(len(f), np.asarray(f).shape[1]) for f in Fs if len(f)]).astype(np.int32)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(tot)[:-1]].astype(np.int32))
    try: me.polygons.foreach_set('loop_total', tot)
    except Exception: pass
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', np.concatenate([np.asarray(m) for m in mi]).astype(np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(tot), smooth)); me.update(calc_edges=True); me.validate()
    if attr is not None: a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(V), 4), np.float32); q[:, :3] = attr; a.data.foreach_set('color', q.ravel())
    o = bpy.data.objects.new(name, me); coll(c).objects.link(o); return o
def frames_along(P):
    P = np.asarray(P, float); T = nrm(np.gradient(P, axis=0)); u = np.cross(T[0], A(0, 0, 1.) if abs(T[0][2]) < .9 else A(1., 0, 0)); u /= np.linalg.norm(u); U = []
    for t in T: u = u - t * (u @ t); u = u / np.linalg.norm(u); U.append(u)
    U = np.array(U); return T, U, np.cross(T, U)
def tube(P, R, n=8, cap=True, flat=None):
    """returns verts, quads along a path; flat=(a,b) squashes the cross section"""
    P = np.asarray(P, float); R = np.broadcast_to(R, len(P)).astype(float); T, U, W = frames_along(P); a = np.arange(n) * 2 * math.pi / n; fa, fb = flat or (1, 1); V = P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] * fa + np.sin(a)[None, :, None] * W[:, None] * fb); m = len(P); i = np.arange(m - 1)[:, None] * n; j = np.arange(n)[None]; k = (j + 1) % n; F = np.stack([i + j, i + k, i + n + k, i + n + j], -1).reshape(-1, 4); V = V.reshape(-1, 3)
    if cap: V = np.vstack([V, P[0], P[-1]]); q = len(V); F2 = np.vstack([np.stack([k[0], j[0], np.full(n, q - 2), np.full(n, q - 2)], 1)[:, :3], np.stack([(m - 1) * n + j[0], (m - 1) * n + k[0], np.full(n, q - 1)], 1)]); return V, F, F2
    return V, F, np.zeros((0, 3), int)
class Build:
    def __init__(s): s.V, s.Q, s.T, s.mq, s.mt, s.C, s.n = [], [], [], [], [], [], 0
    def add(s, V, Q=None, T=None, m=0, col=(1, 1, 1)):
        V = np.asarray(V, float); k = s.n; s.V.append(V); s.C.append(np.broadcast_to(col, (len(V), 3)))
        if Q is not None and len(Q): s.Q.append(np.asarray(Q) + k); s.mq.append(np.full(len(Q), m))
        if T is not None and len(T): s.T.append(np.asarray(T) + k); s.mt.append(np.full(len(T), m))
        s.n += len(V); return np.arange(k, s.n)
    def tube(s, P, R, n=8, m=0, col=(1, 1, 1), flat=None): V, Q, T = tube(P, R, n, True, flat); return s.add(V, Q, T, m, col)
    def ball(s, c, r, m=0, col=(1, 1, 1), nu=14, nv=9, rot=None):
        th = np.linspace(0, math.pi, nv); ph = np.arange(nu) * 2 * math.pi / nu; V = np.stack([np.outer(np.sin(th), np.cos(ph)), np.outer(np.sin(th), np.sin(ph)), np.outer(np.cos(th), np.ones(nu))], -1).reshape(-1, 3) * np.asarray(r, float); V = V if rot is None else V @ np.asarray(rot).T; i = np.arange(nv - 1)[:, None] * nu; j = np.arange(nu)[None]; k = (j + 1) % nu; return s.add(V + np.asarray(c, float), np.stack([i + j, i + nu + j, i + nu + k, i + k], -1).reshape(-1, 4), None, m, col)
    def obj(s, name, mats, c, smooth=True): return mesh(name, np.vstack(s.V), [np.vstack(s.Q) if s.Q else np.zeros((0, 4), int), np.vstack(s.T) if s.T else np.zeros((0, 3), int)], mats, c, [np.concatenate(s.mq) if s.mq else np.zeros(0, int), np.concatenate(s.mt) if s.mt else np.zeros(0, int)], smooth, np.vstack(s.C))
def fur(V, N, D, L, W, col, rng, lay=.75, droop=.15, seg=2):
    """flat tapered hair strands rooted at V; N normals, D lay direction"""
    n = len(V); N = nrm(N); D = np.broadcast_to(D, (n, 3)) + rng.normal(0, .05, (n, 3)); D = nrm(D - N * (D * N).sum(1, keepdims=True)); d = nrm(N * (1 - lay) + D * lay + rng.normal(0, .16, (n, 3))); s = nrm(np.cross(d, N) + rng.normal(0, .5, (n, 3))); L = np.broadcast_to(L, n)[:, None]; W = np.broadcast_to(W, n)[:, None]; P1 = V + d * L * .5 + N * L * .06; P2 = V + d * L - N * L * droop; VV = np.stack([V - s * W, V + s * W, P1 - s * W * .75, P1 + s * W * .75, P2], 1).reshape(-1, 3); k = np.arange(n)[:, None] * 5; Q = k + A(0, 1, 3, 2).astype(int); T = k + A(2, 3, 4).astype(int); C = np.broadcast_to(col, (n, 3)) * rng.uniform(.72, 1.25, (n, 1)); return VV, Q, T, np.repeat(C, 5, 0)
def scatter(V, Q, n, rng, w=None):
    Tt = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); a, b, c = V[Tt[:, 0]], V[Tt[:, 1]], V[Tt[:, 2]]; N = np.cross(b - a, c - a); ar = np.linalg.norm(N, axis=1) + 1e-12; p = ar * (1 if w is None else w((a + b + c) / 3)); i = rng.choice(len(Tt), n, p=p / p.sum()); u = rng.random((n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); return a[i] + (b - a)[i] * u[:, :1] + (c - a)[i] * u[:, 1:], N[i] / ar[i][:, None]
# ---------- materials
def mat(name, col, rough=.6, tr=0., sss=0., bump=0., bs=8., coat=0., attr=True, emit=0., col2=None, ns=3., spec=.4, sheen=0., alpha=1.):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links; b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]; I = b.inputs; I['Roughness'].default_value = rough; I['Specular IOR Level'].default_value = spec; I['Coat Weight'].default_value = coat; I['Sheen Weight'].default_value = sheen
    def rgbn(c): n = N.new('ShaderNodeRGB'); n.outputs[0].default_value = (*c, 1); return n.outputs[0]
    o = rgbn(col)
    if col2: nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = ns; nz.inputs['Detail'].default_value = 5; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], nz.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .64; r.color_ramp.elements[0].color = (*col, 1); r.color_ramp.elements[1].color = (*col2, 1); L.new(nz.outputs[0], r.inputs[0]); o = r.outputs[0]
    if attr: at = N.new('ShaderNodeAttribute'); at.attribute_name = 'Col'; mx = N.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; L.new(o, mx.inputs[0]); L.new(at.outputs['Color'], mx.inputs[1]); o = mx.outputs[0]
    L.new(o, I['Base Color'])
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (.3, .1, .05); I['Subsurface Scale'].default_value = .35
    if emit: L.new(o, I['Emission Color']); I['Emission Strength'].default_value = emit
    if bump: nb = N.new('ShaderNodeTexNoise'); nb.inputs['Scale'].default_value = bs; nb.inputs['Detail'].default_value = 6; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], nb.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .1; L.new(nb.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], I['Normal'])
    if tr: tl = N.new('ShaderNodeBsdfTranslucent'); L.new(o, tl.inputs[0]); ms = N.new('ShaderNodeMixShader'); ms.inputs[0].default_value = tr; out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]; L.new(b.outputs[0], ms.inputs[1]); L.new(tl.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])
    return m
# ---------- animation curves (works with the layered action API of 4.4+)
def curves(idb, paths, f0=1, interp='LINEAR'):
    """paths: list of (data_path, index, values over frames)"""
    ad = idb.animation_data_create(); ac = ad.action or bpy.data.actions.new(idb.name); ad.action = ac; sl = ad.action_slot or ac.slots.new(idb.id_type, idb.name); ad.action_slot = sl; la = ac.layers[0] if ac.layers else ac.layers.new('L'); st = la.strips[0] if la.strips else la.strips.new(type='KEYFRAME'); cb = st.channelbag(sl, ensure=True)
    for dp, ix, v in paths:
        fc = cb.fcurves.new(dp, index=ix); n = len(v); fc.keyframe_points.add(n); co = np.empty(2 * n, np.float32); co[::2] = np.arange(f0, f0 + n); co[1::2] = v; fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', np.full(n, {'LINEAR': 1, 'CONSTANT': 0}[interp], np.int32)); fc.update()
def quat(M):
    """(n,3,3) to continuous quaternions wxyz, safe at half turns"""
    M = np.asarray(M, float); m = lambda a, b: M[:, a, b]; t = np.stack([1 + m(0, 0) + m(1, 1) + m(2, 2), 1 + m(0, 0) - m(1, 1) - m(2, 2), 1 - m(0, 0) + m(1, 1) - m(2, 2), 1 - m(0, 0) - m(1, 1) + m(2, 2)], 1); a, b, c = m(2, 1) - m(1, 2), m(0, 2) - m(2, 0), m(1, 0) - m(0, 1); d, e, f = m(0, 1) + m(1, 0), m(0, 2) + m(2, 0), m(1, 2) + m(2, 1); C = np.stack([np.stack([t[:, 0], a, b, c], 1), np.stack([a, t[:, 1], d, e], 1), np.stack([b, d, t[:, 2], f], 1), np.stack([c, e, f, t[:, 3]], 1)], 1); q = nrm(C[np.arange(len(M)), np.argmax(t, 1)]); s = np.where((q[1:] * q[:-1]).sum(1) < 0, -1, 1); q[1:] *= np.cumprod(s)[:, None]; return q
def move(o, P, M=None, f0=1, S=None, interp='LINEAR'):
    P = np.asarray(P); c = [('location', i, P[:, i]) for i in range(3)]
    if M is not None: o.rotation_mode = 'QUATERNION'; q = quat(M); c += [('rotation_quaternion', i, q[:, i]) for i in range(4)]
    if S is not None: S = np.broadcast_to(np.asarray(S, float).reshape(len(P), -1), (len(P), 3)); c += [('scale', i, S[:, i]) for i in range(3)]
    curves(o, c, f0, interp)
def show(o, a, b):
    """visible only for frames a..b"""
    for dp in ('hide_render', 'hide_viewport'): 
        k = [(0, 1.), (a, 0.), (b + 1, 1.)]; ad = o.animation_data_create(); ac = ad.action or bpy.data.actions.new(o.name); ad.action = ac; sl = ad.action_slot or ac.slots.new(o.id_type, o.name); ad.action_slot = sl; la = ac.layers[0] if ac.layers else ac.layers.new('L'); st = la.strips[0] if la.strips else la.strips.new(type='KEYFRAME'); fc = st.channelbag(sl, ensure=True).fcurves.new(dp); fc.keyframe_points.add(3)
        for p, (x, y) in zip(fc.keyframe_points, k): p.co = (x, y); p.interpolation = 'CONSTANT'
        fc.update()
def rot_to(a, b):
    """batch minimal rotation matrices taking unit a to unit b"""
    a = np.broadcast_to(a, b.shape); v = np.cross(a, b); c = (a * b).sum(-1); K = np.zeros((len(b), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -v[:, 2], v[:, 1], v[:, 2], -v[:, 0], -v[:, 1], v[:, 0]; return np.eye(3) + K + K @ K / (1 + np.maximum(c, -.9999))[:, None, None]
class Rig:
    """Armature whose bones follow solved joints. bones: name -> (rest head, rest tail). Body frame R0 (F,3,3) carries the roll."""
    def __init__(s, name, bones, c):
        s.names = list(bones); s.H = np.array([bones[n][0] for n in s.names], float); s.T = np.array([bones[n][1] for n in s.names], float); ar = bpy.data.armatures.new(name); s.o = o = bpy.data.objects.new(name, ar); coll(c).objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
        for n, h, t in zip(s.names, s.H, s.T): b = ar.edit_bones.new(n); b.head = h; b.tail = t if np.linalg.norm(t - h) > 1e-4 else t + A(0, .01, 0)
        bpy.ops.object.mode_set(mode='OBJECT'); o.hide_render = True
    def skin(s, o, V, k=4., mx=4, only=None):
        ab = s.T - s.H; L2 = (ab ** 2).sum(1) + 1e-12; W = np.zeros((len(V), len(s.names)))
        for i in range(len(s.names)): u = np.clip(((V - s.H[i]) @ ab[i]) / L2[i], 0, 1); W[:, i] = 1 / (np.linalg.norm(V - s.H[i] - u[:, None] * ab[i], axis=1) + 1e-3) ** k
        if only is not None: W *= only
        q = np.argsort(-W, 1)[:, mx:]; np.put_along_axis(W, q, 0, 1); W /= W.sum(1, keepdims=True); s.put(o, W); return W
    def put(s, o, W):
        for i, n in enumerate(s.names):
            g = o.vertex_groups.new(name=n); w = np.round(W[:, i], 2); 
            for x in np.unique(w[w > .01]): g.add(np.where(w == x)[0].tolist(), float(x), 'REPLACE')
        m = o.modifiers.new('rig', 'ARMATURE'); m.object = s.o; m.use_deform_preserve_volume = True
    def pose(s, J, R0=None, f0=1):
        """J: name -> (heads (F,3), tails (F,3)[, body frame]) in world space"""
        cs = []
        for n, d in J.items():
            b = s.o.pose.bones[n]; b.rotation_mode = 'QUATERNION'; i = s.names.index(n); h, t = np.asarray(d[0], float), np.asarray(d[1], float); R = d[2] if len(d) > 2 else R0; R = np.broadcast_to(np.eye(3), (len(h), 3, 3)) if R is None else R; rd = nrm(s.T[i] - s.H[i]); M = rot_to(np.einsum('fij,j->fi', R, rd), nrm(t - h)) @ R; B = np.array(b.bone.matrix_local.to_3x3()); Rb = B.T @ M @ B; loc = np.einsum('ji,fj->fi', B, h - s.H[i]); q = quat(Rb); dp = f'pose.bones["{n}"].'; cs += [(dp + 'location', k, loc[:, k]) for k in range(3)] + [(dp + 'rotation_quaternion', k, q[:, k]) for k in range(4)]
        curves(s.o, cs, f0)
def ik2(S, E, l1, l2, pole):
    """two-bone IK for arrays of frames: returns elbow and reachable end"""
    d = E - S; r = np.linalg.norm(d, axis=1, keepdims=True); u = d / (r + 1e-9); r2 = np.clip(r, abs(l1 - l2) + 1e-3, (l1 + l2) * .995); E = S + u * r2; a = (l1 * l1 - l2 * l2 + r2 * r2) / (2 * r2); h = np.sqrt(np.maximum(l1 * l1 - a * a, 0)); p = pole - u * (pole * u).sum(1, keepdims=True); return S + u * a + nrm(p) * h, E
def pc2(o, X, f0, path, before=None):
    """X (F,V,3) cached vertex animation -> Mesh Cache modifier"""
    import struct; F, V = X.shape[:2]
    with open(path, 'wb') as g: g.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, V, 0., 1., F)); g.write(X.astype('<f4').tobytes())
    m = o.modifiers.new('sim', 'MESH_CACHE'); m.cache_format = 'PC2'; m.filepath = path; m.frame_start = f0; m.interpolation = 'LINEAR'; o.modifiers.move(len(o.modifiers) - 1, 0); return m
# ---------- physics
class Petals:
    """Position based cloth for N petals, each a (nu,nv) sheet fixed at its base: stretch, shear and bending links, plus collisions with feet."""
    def __init__(s, X, stiff=.05, sub=6, it=6, w=None, goal=None):
        s.X0 = X.copy(); s.x = X.copy(); s.v = np.zeros_like(X); s.sub, s.it = sub, it; N, nu, nv, _ = X.shape; s.links = []
        for du, dv, k in ((1, 0, 1.), (0, 1, 1.), (1, 1, .6), (1, -1, .6), (2, 0, .32), (0, 2, .5), (4, 0, .10)):
            for ph in range(2):
                iu = np.arange(nu - du); iu = iu[(iu // max(1, du)) % 2 == ph] if du else np.arange(nu); jv = np.arange(max(0, -dv), nv - max(0, dv))
                if not du: jv = jv[(jv // dv) % 2 == ph]
                if len(iu) and len(jv): a = np.ix_(range(N), iu, jv); b = np.ix_(range(N), iu + du, jv + dv); s.links.append((a, b, np.linalg.norm(X[a] - X[b], axis=-1, keepdims=True), k))
        u = np.linspace(0, 1, nu)[None, :, None, None]; s.w = (u > .07).astype(float) + 0 * X[..., :1]; s.goal = np.clip(stiff * (1.02 - u) ** 1.5 + stiff * .10, 0, 1)
        if w is not None: s.w = w
        if goal is not None: s.goal = goal
    def step(s, cols, rest=None, grav=-2.0, wind=None, dt=1 / FPS, grips=(), floor=None):
        """cols: list of (p0, p1, radius): feet moving from p0 to p1 in this frame"""
        rest = s.X0 if rest is None else rest; h = dt / s.sub; lo, hi = s.x.min((1, 2)), s.x.max((1, 2)); near = [np.where(((c1 > lo - 1) & (c1 < hi + 1)).all(1))[0] for c0, c1, r in cols]
        for q in range(s.sub):
            a = (q + 1) / s.sub; s.v[..., 2] += grav * h
            if wind is not None: s.v += wind * h
            p = s.x + s.v * h * s.w
            p = np.where(s.w > 0, p, rest)
            for _ in range(s.it):
                p += s.goal * (rest - p)
                for ia, ib, L, k in s.links: d = p[ib] - p[ia]; r = np.linalg.norm(d, axis=-1, keepdims=True) + 1e-9; wa, wb = s.w[ia], s.w[ib]; c = d * ((r - L) / r * k / np.maximum(wa + wb, 1e-6)); p[ia] += wa * c; p[ib] -= wb * c
                for z, (c0, c1, rad) in enumerate(cols):
                    c = c0 + (c1 - c0) * a; ix = near[z]
                    if not len(ix): continue
                    g = p[ix]; d = g - c; r = np.linalg.norm(d, axis=-1, keepdims=True); pen = np.maximum(0, rad - r)
                    if (pen > 0).any(): n = d / (r + 1e-9); n = np.where(n[..., 2:] > -.2, n * A(1, 1, 0) + A(0, 0, -1.), n); p[ix] = g + nrm(n) * pen * np.minimum(s.w[ix], 1)
                for g, tg in grips: p += g * (tg - p) * np.minimum(s.w, 1)
                if floor is not None: p[..., 2] = np.maximum(p[..., 2], floor)
            s.v = (p - s.x) / h * .985; s.x = p
        return s.x.copy()
