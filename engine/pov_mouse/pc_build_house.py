import sys, os, bpy, traceback
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); D = r"C:\Users\foste\Videos\pov_mouse"
try:
    import house as main; os.makedirs(D + r"\cache_house", exist_ok=True); s, cam = main.make(r"C:\Users\foste\Videos\pov_bee\bee.blend", D + r"\cache_house"); r = s.render; r.engine = 'BLENDER_EEVEE_NEXT'; e = s.eevee; e.taa_render_samples = 20; e.use_raytracing = True; e.ray_tracing_options.resolution_scale = '2'; e.shadow_ray_count = 2; e.shadow_step_count = 6; r.use_motion_blur = True; r.motion_blur_shutter = .26; r.resolution_percentage = 100; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.filepath = D + r"\frames_house\f_####.jpg"; bpy.ops.wm.save_as_mainfile(filepath=D + r"\house.blend"); print('## SAVED', flush=True)
except Exception: traceback.print_exc()
