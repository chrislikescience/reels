# Toy-world asset kit for CleverLoop-style farm shorts (Blender bpy). Basic shapes only.
import bpy, math, random
from mathutils import Vector
FPS = 30
def F(t): return int(round(t * FPS)) + 1

_mats = {}
def mat(name, rgb, rough=.55, emit=0.):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1); m.roughness = rough
    _mats[name] = m; return m
def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def M(name, hx, **k): return mat(name, hexc(hx), **k)

def _fin(o, m, parent=None, smooth=True):
    if m: o.data.materials.append(m)
    if smooth and hasattr(o.data, 'polygons'):
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o
def sphere(loc, r, m, parent=None, scale=(1, 1, 1), seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc); o = bpy.context.object; o.scale = scale
    return _fin(o, m, parent)
def cyl(loc, r, h, m, parent=None, rot=(0, 0, 0), verts=24, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.scale = scale
    return _fin(o, m, parent)
def cone(loc, r1, r2, h, m, parent=None, rot=(0, 0, 0), verts=16, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.scale = scale
    return _fin(o, m, parent)
def box(loc, size, m, parent=None, rot=(0, 0, 0), bevel=0.):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = size
    if bevel:
        bpy.ops.object.transform_apply(scale=True); md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3
    return _fin(o, m, parent, smooth=bool(bevel))
def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc; return o

# ---------------- keyframe helpers
def key(o, path, t, val, interp='BEZIER'):
    setattr(o, path, val); o.keyframe_insert(data_path=path, frame=F(t))
    fc = o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else None
def pop(o, t, s=1., d=.35):
    base = Vector(o.scale) if s == 1. else Vector((s, s, s))
    key(o, 'scale', t - .001, (0.001, 0.001, 0.001)); key(o, 'scale', t + d * .7, base * 1.15); key(o, 'scale', t + d, base)
def move(o, t0, t1, a, b):
    key(o, 'location', t0, a); key(o, 'location', t1, b)
def rot(o, t0, t1, a, b):
    key(o, 'rotation_euler', t0, a); key(o, 'rotation_euler', t1, b)
def hide_until(o, t):
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=1); s = Vector((1, 1, 1))

# ---------------- characters & props
def farmer(loc, rz=0., name='farmer'):
    root = empty(name, loc); root.rotation_euler = (0, 0, rz)
    skin = M('skin', '#f3e6d6', rough=.7); shirt = M('shirt', '#e0574a'); jeans = M('jeans', '#5b8fd6'); straw = M('straw', '#ead08a', rough=.8)
    boot = M('boot', '#6b4428'); band = M('band', '#c8463c')
    for sx in (-.13, .13):
        cyl((sx, 0, .32), .085, .5, jeans, root); box((sx, -.04, .05), (.17, .26, .1), boot, root, bevel=.03)
    cyl((0, 0, .72), .25, .5, jeans, root, scale=(1, .85, 1))            # overalls
    cyl((0, 0, 1.0), .24, .32, shirt, root, scale=(1, .85, 1))           # shirt top
    box((0, -.2, .9), (.28, .03, .26), jeans, root)                       # bib
    for sx in (-.1, .1): box((sx, -.15, 1.1), (.05, .1, .3), jeans, root, rot=(.25, 0, 0))
    head = sphere((0, 0, 1.52), .3, skin, root, scale=(1, 1, 1.08))
    hat = empty(name + '_hat'); hat.parent = root; hat.location = (0, 0, 1.78)
    cyl((0, 0, 0), .52, .035, straw, hat); cyl((0, 0, .11), .25, .22, straw, hat); cyl((0, 0, .03), .255, .05, band, hat)
    arms = []
    for i, sx in enumerate((-.3, .3)):
        sh = empty(f'{name}_arm{i}'); sh.parent = root; sh.location = (sx, 0, 1.12)
        cyl((0, 0, -.22), .07, .45, shirt, sh); sphere((0, 0, -.47), .1, skin, sh)
        sh.rotation_euler = (0, -.18 if sx < 0 else .18, 0); arms.append(sh)
    return root, arms, head, hat

def corn(loc, h=2.2, name='corn', sad=False):
    root = empty(name, loc)
    stalk = M('stalk', '#5fae3c'); leafm = M('leaf', '#4f9d34'); cob = M('cob', '#f2c94c'); husk = M('husk', '#8cc26a'); tas = M('tassel', '#d9b35b')
    cyl((0, 0, h / 2), .05, h, stalk, root, verts=12)
    leaves = []
    for i in range(5):
        z = .35 + i * h * .16; a = i * 2.3
        lf = empty(f'{name}_l{i}'); lf.parent = root; lf.location = (0, 0, z); lf.rotation_euler = (0, 0, a)
        cone((.42, 0, .12), .09, .01, .9, leafm, lf, rot=(0, math.radians(70), 0), scale=(1, .35, 1), verts=10)
        leaves.append(lf)
    c = empty(name + '_cob'); c.parent = root; c.location = (.08, 0, h * .55); c.rotation_euler = (0, .35, 0)
    cyl((0, 0, 0), .08, .34, cob, c, verts=14); cone((0, 0, -.05), .1, .03, .42, husk, c, verts=12, scale=(1, .6, 1))
    for k in range(5): cyl((0, 0, h + .12), .012, .3, tas, root, rot=(math.radians(25), 0, k * 1.25), verts=6)
    return root, leaves

def clover(loc, name='clover', flower=True, s=1.):
    root = empty(name, loc); root.scale = (s, s, s)
    g = M('clov', '#3fa04a'); g2 = M('clov2', '#56b85a'); pink = M('cflower', '#e88bb8'); stem = M('cstem', '#3c8a3e')
    for j in range(5):
        a = j * 1.256 + random.uniform(-.2, .2); r = random.uniform(.08, .16)
        lf = empty(f'{name}_s{j}'); lf.parent = root; lf.location = (r * math.cos(a), r * math.sin(a), 0)
        hh = random.uniform(.12, .22); cyl((0, 0, hh / 2), .01, hh, stem, lf, verts=6)
        for k in range(3):
            b = k * 2.094; sphere((.055 * math.cos(b), .055 * math.sin(b), hh), .06, g if (j + k) % 2 else g2, lf, scale=(1, 1, .3), seg=12)
    if flower:
        cyl((0, 0, .17), .012, .34, stem, root, verts=6); sphere((0, 0, .36), .085, pink, root, seg=14)
    return root

def tractor(loc, rz=0., name='tractor'):
    root = empty(name, loc); root.rotation_euler = (0, 0, rz)
    red = M('tred', '#d94236'); blk = M('tire', '#2b2b2b', rough=.9); grey = M('tgrey', '#bfc6cc'); win = M('twin', '#bfe6ff', rough=.1)
    box((0, 0, .75), (1.6, .9, .55), red, root, bevel=.08); box((-.35, 0, 1.35), (.75, .8, .7), win, root, bevel=.05)
    box((-.35, 0, 1.75), (.85, .9, .08), red, root, bevel=.03); cyl((.55, .2, 1.25), .05, .5, grey, root)
    for x, r in ((-.45, .55), (.6, .35)):
        for y in (-.5, .5): cyl((x, y, r), r, .25, blk, root, rot=(math.pi / 2, 0, 0))
    return root

def bug(loc, name='bact', col='#7fd36b', s=1.):
    root = empty(name, loc); root.scale = (s, s, s)
    body = M('b_' + col, col); wht = M('eyew', '#ffffff', rough=.3); blk = M('eyeb', '#151515', rough=.3)
    cyl((0, 0, 0), .12, .3, body, root, rot=(0, math.pi / 2, 0), verts=16); sphere((.15, 0, 0), .12, body, root); sphere((-.15, 0, 0), .12, body, root)
    for y in (-.05, .05): sphere((.17, y - .0, .07), .045, wht, root, seg=10); sphere((.2, y, .07), .022, blk, root, seg=8)
    return root

def n2(loc, name='n2'):
    root = empty(name, loc); b = M('nitro', '#6fb6ff', rough=.3)
    sphere((-.11, 0, 0), .13, b, root, seg=14); sphere((.11, 0, 0), .13, b, root, seg=14)
    return root

def sugar(loc, name='sugar'):
    return box(loc, (.14, .14, .14), M('sugar', '#fbfbf6', rough=.4), bevel=.02)

# ---------------- environment
def world(top='#9fd1ff', horizon='#dff1ff', strength=1.):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[0].default_value = (*hexc(horizon), 1); bg.inputs[1].default_value = strength
def sun(rot=(math.radians(50), 0, math.radians(30)), e=3.2):
    bpy.ops.object.light_add(type='SUN', rotation=rot); s = bpy.context.object; s.data.energy = e; s.data.angle = math.radians(8); return s
def ground(loc=(0, 0, 0), size=200, col='#8cc46a'):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc); return _fin(bpy.context.object, M('grass' + col, col, rough=.9))
def soil_rows(cx, cy, n=6, length=14, gap=1.6):
    s = M('soil', '#a8693d', rough=.95); out = []
    for i in range(n): out.append(box((cx, cy + (i - (n - 1) / 2) * gap, .06), (length, .9, .14), s, bevel=.12))
    return out
def tree(loc, s=1.):
    t = M('trunk', '#8a5a34'); l = M('foliage', '#7cc35a')
    cyl((loc[0], loc[1], 1.0 * s), .15 * s, 2 * s, t); sphere((loc[0], loc[1], 2.4 * s), 1.1 * s, l, scale=(1, 1, .9))

# ---------------- camera shots (hard cuts via timeline markers)
def look(cam, target):
    d = Vector(target) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
def shot(t0, t1, a, at, b=None, bt=None, lens=35, name=None):
    cd = bpy.data.cameras.new(name or f'cam{t0:.1f}'); cd.lens = lens; cd.clip_end = 500
    c = bpy.data.objects.new(cd.name, cd); bpy.context.scene.collection.objects.link(c)
    c.location = a; look(c, at); c.keyframe_insert('location', frame=F(t0)); c.keyframe_insert('rotation_euler', frame=F(t0))
    if b:
        c.location = b; look(c, bt or at); c.keyframe_insert('location', frame=F(t1)); c.keyframe_insert('rotation_euler', frame=F(t1))
    m = bpy.context.scene.timeline_markers.new(c.name, frame=F(t0)); m.camera = c
    return c
