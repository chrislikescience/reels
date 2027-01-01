import env, bpy, sys
bpy.ops.wm.open_mainfile(filepath='/tmp/pc/m.blend'); env.preview([int(x) for x in sys.argv[4:]], sys.argv[1], int(sys.argv[2]), 8, int(sys.argv[3]))
