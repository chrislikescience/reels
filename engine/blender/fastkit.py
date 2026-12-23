# fast replacements for kit primitives: cached mesh data, no bpy.ops
import bpy,bmesh,math
import kit
_cache={}
def _mesh(kind,args):
    k=(kind,)+tuple(round(a,4) if isinstance(a,float) else a for a in args)
    if k in _cache: return _cache[k]
    bm=bmesh.new()
    if kind=='sphere':
        r,seg=args;bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=max(6,seg//2),radius=r)
    elif kind=='cyl':
        r,h,v=args;bmesh.ops.create_cone(bm,cap_ends=True,segments=v,radius1=r,radius2=r,depth=h)
    elif kind=='cone':
        r1,r2,h,v=args;bmesh.ops.create_cone(bm,cap_ends=True,segments=v,radius1=r1,radius2=r2,depth=h)
    elif kind=='tube':
        r,h,v=args;bmesh.ops.create_cone(bm,cap_ends=False,segments=v,radius1=r,radius2=r,depth=h)
    elif kind=='box':
        bmesh.ops.create_cube(bm,size=1)
    elif kind=='plane':
        bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=.5)
    me=bpy.data.meshes.new(kind);bm.to_mesh(me);bm.free()
    if kind!='box' and kind!='plane':
        for p in me.polygons: p.use_smooth=True
    _cache[k]=me;return me
def _obj(me,loc,m,parent,rot=(0,0,0),scale=(1,1,1)):
    o=bpy.data.objects.new(me.name,me);bpy.context.scene.collection.objects.link(o)
    o.location=loc;o.rotation_euler=rot;o.scale=scale
    if m: 
        o.material_slots  # ensure
        if len(o.data.materials)==0: o.data.materials.append(m)
        else:
            o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
    if parent: o.parent=parent
    return o
def _withmat(me,m):
    # meshes are shared; assign material per object via OBJECT link
    return me
def sphere(loc,r,m,parent=None,scale=(1,1,1),seg=24):
    me=_mesh('sphere',(r,seg));o=_obj(me,loc,None,parent,scale=scale);_set(o,m);return o
def cyl(loc,r,h,m,parent=None,rot=(0,0,0),verts=24,scale=(1,1,1)):
    me=_mesh('cyl',(r,h,verts));o=_obj(me,loc,None,parent,rot,scale);_set(o,m);return o
def cone(loc,r1,r2,h,m,parent=None,rot=(0,0,0),verts=16,scale=(1,1,1)):
    me=_mesh('cone',(r1,r2,h,verts));o=_obj(me,loc,None,parent,rot,scale);_set(o,m);return o
def box(loc,size,m,parent=None,rot=(0,0,0),bevel=0.):
    me=_mesh('box',());o=_obj(me,loc,None,parent,rot,size);_set(o,m)
    if bevel:
        md=o.modifiers.new('b','BEVEL');md.width=bevel/max(1e-3,min(size));md.segments=2
    return o
def planeo(loc,size,m,rot=(0,0,0)):
    me=_mesh('plane',());o=_obj(me,loc,None,None,rot,(size[0],size[1],1));_set(o,m);return o
def _set(o,m):
    if m is None: return
    if len(o.data.materials)==0: o.data.materials.append(None)
    o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
for n in('sphere','cyl','cone','box'): setattr(kit,n,globals()[n])

def tube(loc,r,h,m,verts=48):
    me=_mesh('tube',(r,h,verts));o=_obj(me,loc,None,None);_set(o,m);return o
