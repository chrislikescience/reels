import bpy, math, json, random, sys
sys.path.insert(0,'/home/claude/farm')
from kit import *
from kit import _fin
from fastkit import sphere,cyl,cone,box,planeo,tube
from mathutils import Vector
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.fps=30
L=json.load(open('/home/claude/ants/lines.json'))
def W(sid,word,k=0):
    for Ln in L['lines']:
        if Ln['id']==sid:
            hits=[w for w in Ln['words'] if w['w'].lower().strip(".,?!'").startswith(word.lower())]
            return hits[k]['t0']
    raise KeyError(sid+word)
END=L['dur']
BG={}   # shot start time -> background kind
def drv(o,path,idx,expr):
    d=o.driver_add(path,idx).driver; d.type='SCRIPTED'; d.expression=expr
# ---------- materials
AC='#b0441c'
def ant(loc,rz=0,s=1.,name='ant',col=AC,walk=0.,ph=0.,wire=False,gcol=None):
    root=empty(name,loc); root.rotation_euler=(0,0,rz); root.scale=(s,s,s)
    m=M('antb'+col,col,rough=.35); dk=M('antdk','#2a120a'); eye=M('eye','#0b0b0b',rough=.1)
    if wire:
        m=M('wire','#7fe3ff'); 
    def body(o):
        if wire:
            md=o.modifiers.new('w','WIREFRAME'); md.thickness=.012; md.use_replace=True
        return o
    g=empty(name+'_g'); g.parent=root; g.location=(-.6,0,.42)
    gm=M('gast'+(gcol or col),gcol or col,rough=.3) if not wire else m
    body(sphere((0,0,0),.33,gm,g,scale=(1.3,1,.95),seg=16 if wire else 24))
    body(sphere((-.22,0,.42),.07,m,root))
    body(sphere((0,0,.42),.2,m,root,scale=(1.5,.75,.8),seg=16 if wire else 24))
    hd=empty(name+'_h'); hd.parent=root; hd.location=(.4,0,.52)
    body(sphere((0,0,0),.22,m,hd,scale=(1,.95,.95),seg=16 if wire else 24))
    if not wire:
        for sy in(-1,1):
            sphere((.1,sy*.15,.06),.065,eye,hd)
            cone((.24,sy*.07,-.08),.04,.005,.16,dk,hd,rot=(0,math.radians(100),sy*-.5))
    for sy in(-1,1):
        a=empty(name+f'_ant{sy}'); a.parent=hd; a.location=(.12,sy*.08,.14); a.rotation_euler=(sy*-.4,-.9,sy*.3)
        cyl((0,0,.17),.018,.34,dk if not wire else m,a)
        b=empty(name+f'_antb{sy}'); b.parent=a; b.location=(0,0,.34); b.rotation_euler=(0,1.5,0)
        cyl((0,0,.13),.016,.26,dk if not wire else m,b)
        drv(a,'rotation_euler',1,f'-0.9+sin(frame*0.11+{ph+sy})*0.15')
    legs=[]
    for i,lx in enumerate((.12,0,-.12)):
        for sy in(-1,1):
            hip=empty(name+f'_leg{i}{sy}'); hip.parent=root; hip.location=(lx,sy*.1,.36)
            hip.rotation_euler=(0,0,sy*(math.radians(90))+ (i-1)*-.5*sy)
            fe=empty(name+f'_fe{i}{sy}'); fe.parent=hip; fe.rotation_euler=(-0.9*1,0,0)
            # femur along +y local (outward) then down
            cyl((0,0,0),.025,.01,dk,fe)
            o=cyl((0,.18,0),.026,.36,dk if not wire else m,fe,rot=(math.pi/2,0,0))
            ti=empty(name+f'_ti{i}{sy}'); ti.parent=fe; ti.location=(0,.36,0); ti.rotation_euler=(1.9,0,0)
            cyl((0,.2,0),.02,.4,dk if not wire else m,ti,rot=(math.pi/2,0,0))
            if walk:
                p=ph+(0 if (i+ (sy>0))%2==0 else math.pi)
                drv(hip,'rotation_euler',2,f'{hip.rotation_euler[2]:.3f}+sin(frame*{walk}+{p:.2f})*0.35')
            legs.append(hip)
    return root,hd,g
# ---------- generic env pieces
def plane(loc,size,col,rot=(0,0,0),name='pl'):
    return planeo(loc,size,M(name+col,col,rough=.9),rot)
def pebbles(cx,cy,n,spread,cols=('#7a5a3c','#8d6b4a','#5e4430'),z=0,r=(.05,.18)):
    for i in range(n):
        x=cx+random.uniform(-spread[0],spread[0]); y=cy+random.uniform(-spread[1],spread[1])
        rr=random.uniform(*r); sphere((x,y,z+rr*.3),rr,M('peb'+str(i%3),cols[i%3],rough=.95),scale=(1,random.uniform(.7,1.2),.6),seg=10)
def grass(cx,cy,n,spread,h=(.8,1.8)):
    g=M('grs','#5d9b3a',rough=.8)
    for i in range(n):
        x=cx+random.uniform(-spread[0],spread[0]); y=cy+random.uniform(-spread[1],spread[1])
        hh=random.uniform(*h); cone((x,y,hh/2),.05,.0,hh,g,rot=(random.uniform(-.25,.25),random.uniform(-.25,.25),0),verts=5)
SUG=M('sugar','#fbfbf6',rough=.3); SYR=M('syrup','#f3b62a',rough=.15); AMB=M('amber','#ffb02e',rough=.15)

# ================= SET A: surface, mound, sugar bag (x=0)
plane((0,8,-.001),(60,40),'#8b6a47',name='dirt')
cone((0,7,0),3.2,.5,2.0,M('mound','#9a7148',rough=1),verts=40)
sphere((0,7,1.0),.5,M('mound','#9a7148'),scale=(1,1,.3))
pebbles(0,4,70,(9,6)); grass(0,10,40,(12,4)); grass(-6,2,10,(2,2)); grass(6,2,10,(2,2))
pile=sphere((0,7,1.1),1.0,SUG,scale=(1.75,1.75,.85),seg=32); pile.scale=(1.75,1.75,.85); pile.scale=(.001,)*3; pile.keyframe_insert('scale',frame=1)
t_dump=W('s1','dump'); t_nest=W('s1','nest')
key(pile,'scale',t_dump+.4,(.001,.001,.001)); key(pile,'scale',t_dump+2.6,(1.75,1.75,.85))
bag=empty('bag',(1.2,7,5.2)); bag.rotation_euler=(0,0,0)
box((0,0,0),(1.1,.7,1.6),M('bagp','#f4efe2',rough=.7),bag,bevel=.05); box((0,-.36,.1),(.9,.02,.6),M('bagl','#2f6fd0'),bag)
key(bag,'location',t_dump-.2,(2.6,7,7.5)); key(bag,'location',t_dump+.5,(1.4,7,4.6))
key(bag,'rotation_euler',t_dump-.2,(0,0,0)); key(bag,'rotation_euler',t_dump+.6,(0,-2.3,0))
for i in range(90):
    t0=t_dump+.45+i*.022; p=empty('gr%d'%i); 
    cube=box((0,0,0),(.09,.09,.09),SUG,p,rot=(random.random(),random.random(),0))
    a=(0.3+random.uniform(-.15,.15),7+random.uniform(-.2,.2),4.0); b=(random.uniform(-.9,.9),7+random.uniform(-.9,.9),2.0+random.uniform(0,.6))
    p.scale=(.001,)*3; p.keyframe_insert('scale',frame=1); key(p,'scale',t0-.01,(.001,)*3); key(p,'scale',t0,(1,1,1))
    key(p,'location',t0,a); key(p,'location',t0+.45,b); key(p,'scale',t0+.9,(1,1,1)); key(p,'scale',t0+1.4,(.001,)*3)
# ants around the mound
for i in range(10):
    ang=i/10*6.283; r=3.6+random.uniform(0,1.2)
    a,_,_=ant((math.cos(ang)*r,7+math.sin(ang)*r*.8,0),ang+1.57,s=.33,name=f'ma{i}',walk=.9,ph=i)
    key(a,'location',0,a.location.copy()); key(a,'location',END,(math.cos(ang+.8)*r,7+math.sin(ang+.8)*r*.8,0))
    key(a,'rotation_euler',0,(0,0,ang+1.57)); key(a,'rotation_euler',END,(0,0,ang+.8+1.57))
# hero ant facing camera with sugar cube
hero,hh,hg=ant((0,0,0),-math.pi/2,s=1.,name='hero')
cubeH=box((0,-.95,.17),(.32,.32,.32),SUG,rot=(0,0,.3),bevel=.02)
# crystal near pile for "not a single crystal"
crys=box((-1.5,4.2,.12),(.24,.24,.24),SUG,rot=(.2,.3,.5),bevel=.02); pop(crys,W('s1','crystal')-.2)
nc,_,_=ant((-2.3,4.0,0),.2,s=.6,name='nc')
# ================= SET B: X-ray ant (x=40)
xr,xh,xg=ant((40,0,0),0,s=1.,name='xr',wire=True)
gut=cyl((40-.05,0,.47),.03,1.1,M('gut','#a9eaff'),rot=(0,math.pi/2,0))
crop=sphere((40-.5,0,.44),.17,M('crop','#ffd23a',rough=.1)); crop.scale=(.001,)*3; crop.keyframe_insert('scale',frame=1)
t=W('s6','second'); key(crop,'scale',t-.05,(.001,)*3); key(crop,'scale',t+.4,(1.25,1.1,1.1)); key(crop,'scale',t+.6,(1,1,1))
t=W('s7','shared'); key(crop,'scale',t,(1,1,1)); key(crop,'scale',t+.25,(1.25,1.25,1.25)); key(crop,'scale',t+.5,(1,1,1))
filt=cyl((40.62,0,.5),.075,.015,M('filt','#ffffff'),rot=(0,math.pi/2,0)); pop(filt,W('s3','filter'))
md=filt.modifiers.new('w','WIREFRAME'); md.thickness=.006; md.use_replace=False
bad=box((41.3,0,.47),(.07,.07,.07),SUG,rot=(.4,.4,0))
t=W('s3','catches'); key(bad,'location',t-.6,(41.4,0,.47)); key(bad,'location',t,(40.69,0,.5)); key(bad,'location',t+.5,(41.2,0,.95))
key(bad,'rotation_euler',t,(.4,.4,0)); key(bad,'rotation_euler',t+.5,(2.4,1.4,0))
drops=[]
for i in range(4):
    d=sphere((41.2,0,.5),.035,SYR); t0=W('s2','drink')+i*.25
    key(d,'location',t0,(41.2,0,.5)); key(d,'location',t0+.4,(40.62,0,.5)); key(d,'location',t0+.8,(40.1,0,.47)); key(d,'location',t0+1.1,(39.5,0,.44))
# ================= SET C: licking sugar (x=80)
plane((80,6,-.001),(40,30),'#8b6a47',name='dirt'); pebbles(80,4,40,(8,5)); grass(80,9,25,(10,3))
lk,lh,lg=ant((80,0,0),0,s=1.,name='lk')
cr=box((80.95,0,.2),(.4,.4,.4),SUG,rot=(.1,.2,.6),bevel=.03)
t=W('s4','wet'); key(cr,'scale',t-.3,(1,1,1)); key(cr,'scale',t+1.5,(.45,.45,.45))
pud=cyl((80.75,0,.005),.4,.012,SYR); pud.scale=(.001,.001,1); pud.keyframe_insert('scale',frame=1)
key(pud,'scale',t-.3,(.001,.001,1)); key(pud,'scale',t+1.2,(1,1,1))
key(lh,'rotation_euler',t-.4,(0,0,0)); key(lh,'rotation_euler',t-.1,(0,.35,0)); key(lh,'rotation_euler',t+.3,(0,.15,0)); key(lh,'rotation_euler',t+.7,(0,.38,0)); key(lh,'rotation_euler',t+1.1,(0,.15,0)); key(lh,'rotation_euler',t+1.5,(0,.38,0))
# ================= SET D: tunnel (x=120) + brood (x=150)
WALL=M('wall','#5a3a22',rough=1); FLO=M('floor','#7a5534',rough=1); CEIL=M('ceil','#3e2716',rough=1)
plane((135,1.4,2),(60,6),'#4f321d',rot=(math.pi/2,0,0),name='wall')
plane((135,0,-.001),(60,4),'#7a5534',name='flo')
box((135,0,3.2),(60,4,1.2),CEIL)
for i in range(60):
    x=random.uniform(106,165); sphere((x,1.35,random.uniform(.2,2.4)),random.uniform(.08,.25),M('wp','#6e4a2c',rough=1),seg=10,scale=(1,.4,1))
line=[]
for i in range(5):
    a,h,g=ant((118+i*1.35,0,0),0 if i%2==0 else math.pi,s=.8,name=f'tl{i}',gcol='#c98a2a')
    line.append(a)
t=W('s8','back'); ent,_,_=ant((112,0,0),0,s=.8,name='ent',walk=1.0,gcol='#e8a32a')
key(ent,'location',t-.3,(112,0,0)); key(ent,'location',t+.8,(116.6,0,0))
t=W('s8','spits')
for i in range(5):
    d=sphere((0,0,0),.07,SYR); a=116.6+.5 if i==0 else 118+(i-1)*1.35+.4
    t0=t+i*.45; x0=116.6+.45+i*1.35-.05; x1=x0+.55
    d.scale=(.001,)*3; d.keyframe_insert('scale',frame=1); key(d,'scale',t0-.01,(.001,)*3); key(d,'scale',t0,(1,1,1))
    key(d,'location',t0,(x0,0,.42)); key(d,'location',t0+.4,(x1,0,.42)); key(d,'scale',t0+.42,(1,1,1)); key(d,'scale',t0+.45,(.001,)*3)
# brood chamber
lar=[]
for i in range(5):
    p=empty(f'lv{i}',(149+i*.9,.3+(i%2)*.5,0)); p.rotation_euler=(0,0,random.uniform(0,3))
    for k in range(5):
        sphere((k*.12-.24,0,.17+math.sin(k/4*math.pi)*.06),.15-abs(k-2)*.02,M('larva','#f6f0e2',rough=.5),p)
    lar.append(p)
eggs=[sphere((152+random.uniform(-.8,1.5),-.6+random.uniform(-.2,.2),.06),.07,M('egg','#fffaf0'),scale=(1.4,1,1)) for i in range(8)]
t=W('s14','drag'); dr,dh,_=ant((144,0,0),0,s=.8,name='dr',walk=1.1)
chunk=box((0,0,0),(.45,.3,.25),M('meat','#c2362b',rough=.5),bevel=.06); chunk.parent=dh; chunk.location=(.45,0,-.15)
key(dr,'location',t-.6,(143.5,0,0)); key(dr,'location',t+1.6,(147.6,.2,0)); key(dr,'location',END,(147.6,.2,0))
t=W('s14','digest'); dd=sphere((148.6,.3,.25),.06,SYR)
key(dd,'location',t,(148.85,.3,.22)); key(dd,'location',t+.7,(148.3,.25,.4))
key(chunk,'scale',t-.2,(1,1,1)); key(chunk,'scale',t+1.0,(.5,.5,.5))
sdrop=sphere((151,0,.6),.09,SYR); pop(sdrop,W('s12','sugar'))
# ================= SET E: lab (x=200)
plane((200,0,-.001),(30,30),'#eef1f4',name='lab')
for xi,(cx,slow) in enumerate(((198.4,True),(201.6,False))):
    cyl((cx,0,.02),1.35,.04,M('dish','#dfe8ee',rough=.2)); 
    rim=tube((cx,0,.1),1.4,.2,M('rim','#c5d6e0',rough=.1)); md=rim.modifiers.new('s','SOLIDIFY'); md.thickness=.06
    if not slow:
        for j in range(3): sphere((cx+random.uniform(-.5,.5),random.uniform(-.5,.5),.06),.1,SYR,scale=(1,1,.3))
    for j in range(7):
        pv=empty(f'pv{xi}{j}',(cx,0,.04)); r=random.uniform(.35,1.1); a0=random.uniform(0,6.28)
        a,_,_=ant((r,0,0),math.pi/2,s=.28,name=f'la{xi}{j}',walk=(1.3 if not slow else .9),ph=j); a.parent=pv
        sp=random.choice((1,-1))*random.uniform(2.2,3.2)
        tsl=W('s10','lazier'); 
        fc=[(0,a0)]
        if slow: fc+=[(tsl,a0+sp*tsl*.9),(END,a0+sp*tsl*.9+sp*(END-tsl)*.12)]
        else: fc+=[(END,a0+sp*END*.9)]
        for tt,v in fc: key(pv,'rotation_euler',tt,(0,0,v),)
        if sp<0: a.rotation_euler=(0,0,-math.pi/2)
# ================= SET F: honeypot chamber (x=240)
box((240,0,3.6),(30,12,1.2),M('hceil','#6b4528',rough=1)); plane((240,4,1),(30,8),'#24150b',rot=(math.pi/2,0,0),name='hw')
for i in range(40): sphere((random.uniform(230,250),random.uniform(-4,3.8),3.0),random.uniform(.15,.4),M('hceil','#6b4528'),scale=(1,1,.5),seg=10)
plane((240,0,-3),(30,12),'#5a3a22',name='hfl')
reps=[]
for i,(dx,dy,gs) in enumerate(((-3,1.5,1.7),(-1.6,2.2,1.9),(0,.6,1.0),(1.7,1.8,1.8),(3.2,1.0,1.6),(-4.4,2.6,1.5),(4.6,2.5,1.7),(-2.4,-.2,1.6),(2.6,-.1,1.7))):
    a,h,g=ant((240+dx,dy,3.0),random.uniform(-.4,.4),s=.7,name=f'rp{i}',gcol='#ffb02e')
    a.rotation_euler=(math.pi*0.92,0,a.rotation_euler[2]+math.pi/2*0)
    g.scale=(gs,gs,gs); reps.append((a,g))
hr,hg=reps[2]
t=W('s16','pump'); key(hg,'scale',t+.2,(1,1,1)); key(hg,'scale',W('s16','grape'),(2.0,2.0,2.0))
t=W('s17','drinks'); key(hg,'scale',t-.3,(2.0,2.0,2.0)); key(hg,'scale',t+1.2,(1.75,1.75,1.75))
fw,fh,_=ant((240.25,.6,1.15),0,s=.7,name='feeder'); fw.rotation_euler=(0,-1.25,0)
grape=sphere((241.6,.5,1.9),.42,M('grape','#5d2f73',rough=.25),scale=(1,1,1.08)); pop(grape,W('s16','grape'))
# ================= SET G: dry ground (x=280)
plane((280,6,-.001),(40,30),'#c9a36a',name='dry'); pebbles(280,4,30,(8,5),cols=('#b08a55','#a07a48','#cfae7a'))
for i in range(5):
    x=278+i*1.1; cyl((x,3+random.uniform(-.5,.5),.3),.03,.6,M('dead','#8a6a3a'),rot=(random.uniform(-.4,.4),0,0))
dw,_,_=ant((278,0,0),0,s=.8,name='dw',walk=.5); key(dw,'location',W('s17','when')-.2,(278,0,0)); key(dw,'location',W('s17','drinks'),(279.2,0,0))

# ================= SHOTS
S=[]
def sh(t0,a,at,b=None,bt=None,lens=35,bg='warm'):
    S.append((t0,a,at,b,bt,lens,bg))
tt=lambda s,w,k=0: W(s,w,k)
sh(0,(0,-3.4,.75),(0,0,.42),(0,-2.9,.65),(0,0,.42),lens=45)                       # hero + cube
sh(tt('s1','dump')-.15,(0,-1.2,4.4),(.4,7,2.8),(0,-.4,4.0),(.3,7,2.6),lens=32)        # bag dump wide
sh(tt('s1','not'),(-2.3,2.5,.45),(-1.6,4.4,.15),(-2.1,2.8,.42),(-1.6,4.4,.15),lens=50)  # crystal + ant
sh(tt('s2','because'),(40-.1,-3.4,.6),(40-.1,0,.42),(40-.1,-3.0,.55),(40-.1,0,.42),lens=40,bg='xray')
sh(tt('s3','a'),(40.75,-1.4,.6),(40.6,0,.5),(40.75,-1.2,.58),(40.6,0,.5),lens=40,bg='xray')
sh(tt('s4','so'),(80.4,-3.2,.8),(80.5,0,.3),(80.6,-2.6,.6),(80.7,0,.25),lens=40)
sh(tt('s5','then'),(40-.1,-2.6,2.2),(40-.1,0,.4),(40-.1,-2.9,1.4),(40-.1,0,.4),lens=35,bg='xray')
sh(tt('s6','that'),(39.4,-2.4,.8),(39.6,0,.45),(39.5,-1.8,.65),(39.6,0,.45),lens=40,bg='xray')
sh(tt('s7','it'),(39.5,-1.5,.5),(39.5,0,.44),(39.5,-1.35,.5),(39.5,0,.44),lens=40,bg='xray')
sh(tt('s8','back'),(114.5,-4.0,1.2),(115.5,0,.4),(116,-3.6,1.0),(116.5,0,.4),lens=35,bg='none')
sh(tt('s8','and',0)+.0 if False else tt('s8','pass')-.3,(117,-3.2,.9),(118,0,.4),(121.5,-3.2,.9),(122.5,0,.4),lens=35,bg='none')
sh(tt('s9','and'),(118.2,-1.8,.6),(118.2,0,.42),(118.2,-1.6,.55),(118.2,0,.42),lens=40,bg='none')
sh(tt('s10','in'),(200,0,9.0),(200,0.001,0),(200,0,8.0),(200,.001,0),lens=35,bg='lab')
sh(tt('s11','but'),(122,-4.6,1.6),(122,0,.4),(122,-4.2,1.4),(122,0,.4),lens=30,bg='none')
sh(tt('s12','sugar'),(150.6,-3.6,1.6),(150.8,.2,.2),(150.9,-3.2,1.4),(150.9,.2,.2),lens=35,bg='none')
sh(tt('s14','so'),(145,-3.8,1.2),(146,0,.3),(147,-3.4,1.1),(148,0,.3),lens=35,bg='none')
sh(tt('s14','and',0) if False else tt('s14','digest')-.5,(148.7,-1.8,.8),(148.7,.3,.25),(148.7,-1.6,.7),(148.6,.3,.25),lens=40,bg='none')
sh(tt('s15','and'),(240,-5.5,-.6),(240,1,2.7),(240,-5.0,-.3),(240,1,2.7),lens=30,bg='none')
sh(tt('s16','they'),(240.6,-3.4,1.6),(240.6,.6,2.0),(240.8,-3.0,1.7),(240.8,.6,2.0),lens=38,bg='none')
sh(tt('s17','these'),(236.5,-5.5,-.8),(240,1.5,2.9),(243.5,-5.5,-.6),(240,1.5,2.9),lens=30,bg='none')
sh(tt('s17','when'),(278.5,-3.4,.9),(278.8,0,.3),(279.3,-3.2,.8),(279.5,0,.3),lens=35,bg='dry')
sh(tt('s17','colony')-.25,(240.4,-2.6,1.4),(240.3,.6,1.95),(240.4,-2.4,1.5),(240.3,.6,1.95),lens=40,bg='none')
sh(tt('s18','so'),(0,-5.5,3.2),(0,7,2.3),(0,-4.6,2.9),(0,7,2.4),lens=30)
sh(tt('s19','to'),(0,-2.9,.65),(0,0,.42),(0,-2.6,.6),(0,0,.42),lens=45)
S.sort(key=lambda s:s[0])
for i,(t0,a,at,b,bt,lens,bg) in enumerate(S):
    t1=S[i+1][0] if i+1<len(S) else END
    c=shot(t0,t1,a,at,b,bt,lens=lens,name=f'c{i:02d}')
    for fc in c.animation_data.action.fcurves if hasattr(c.animation_data.action,'fcurves') else []:
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    BG[F(t0)]=bg
json.dump({str(k):v for k,v in BG.items()},open('/home/claude/ants/bg.json','w'))
sc.frame_start=1; sc.frame_end=F(END)
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=540; sc.render.resolution_y=960; sc.render.film_transparent=True
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/ants/ants.blend')
print('shots',len(S),'frames',F(END))
