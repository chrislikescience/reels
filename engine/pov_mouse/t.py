import bpy,time,sys
bpy.ops.wm.open_mainfile(filepath='/home/claude/mouse/bee.blend')
s=bpy.context.scene;s.frame_set(400);s.render.resolution_x=270;s.render.resolution_y=480
if sys.argv[1]=='C':
    s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.use_motion_blur=False
s.render.filepath='/tmp/t_'+sys.argv[1]+'.png';t=time.time();bpy.ops.render.render(write_still=True);print('T',time.time()-t)
