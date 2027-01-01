from lib import *
def start(bee, lib=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = FPS; s.frame_start, s.frame_end = 1, NF; s.render.resolution_x, s.render.resolution_y = 720, 1280
    with bpy.data.libraries.load(bee) as (a, b): b.worlds = [w for w in a.worlds ][:1]; b.objects = [o for o in a.objects if o in ('daisy', 'poppy', 'corn', 'butter', 'cosmos', 'grass0', 'grass1', 'grass2', 'btree', 'btree2')] if lib else []
    s.world = b.worlds[0]; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); s.collection.objects.link(cam); s.camera = cam; cd.lens = 14.5; cd.clip_start = .05; cd.clip_end = 6000; cd.dof.use_dof = True; cd.dof.focus_distance = 7; cd.dof.aperture_fstop = .34; return s, cam
def sun(name, el, az, e, col, ang=1.5):
    l = bpy.data.lights.new(name, 'SUN'); l.energy = e; l.color = col; l.angle = math.radians(ang); o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); d = A(math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(d).to_track_quat('Z', 'Y'); return o
def cam_rot(R): return np.stack([R[:, :, 0], R[:, :, 2], -R[:, :, 1]], -1)
def look(fw, roll=None, up=None):
    fw = nrm(fw); up = A(0, 0, 1) + 0 * fw if up is None else up; r = nrm(np.cross(fw, up)); u = np.cross(r, fw)
    if roll is not None: c, s = np.cos(roll)[:, None], np.sin(roll)[:, None]; r, u = r * c + u * s, u * c - r * s
    return np.stack([r, fw, u], -1)
def preview(frames, out, w=270, samples=10, cols=4):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.use_motion_blur = False; s.render.resolution_x, s.render.resolution_y = w, int(w * 16 / 9); s.render.use_persistent_data = True; s.cycles.max_bounces = 4; fs = []
    for f in frames: s.frame_set(f); p = f'/tmp/pv_{os.getpid()}_{f}.png'; s.render.filepath = p; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); fs.append(p)
    import cv2; ims = [cv2.imread(p) for p in fs]; ims += [ims[0] * 0] * (-len(ims) % cols); cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]))
