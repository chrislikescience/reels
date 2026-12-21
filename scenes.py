# scenes.py - separate (non-map) visuals in the geoglobe_tales style. Import AFTER engine.
import numpy as np,cv2,math,json,os,random
import cairocffi as C
from shapely.geometry import shape as _shape,box as _box
from shapely.ops import unary_union
import engine as E
W,H=E.W,E.H
_WORLD=[None];_GEO=[None];_CACHE={}
def world():
    if _WORLD[0] is None: _WORLD[0]=np.load('world15.npy')
    return _WORLD[0]
def geo():
    if _GEO[0] is None: _GEO[0]=json.load(open('dl/ne_10m_admin_0_countries.geojson'))['features']
    return _GEO[0]
def region(countries=None,continent=None,clip=None,minarea=.05,main=False):
    gs=[]
    for f in geo():
        p=f['properties']
        if (countries and (p['ADMIN'] in countries or p['NAME'] in countries)) or (continent and p['CONTINENT']==continent):
            gs.append(_shape(f['geometry']))
    g=unary_union(gs)
    if clip: g=g.intersection(_box(*clip))
    if g.geom_type=='Polygon': g=[g]
    else: g=list(g.geoms)
    g=[p for p in g if p.area>=minarea]
    if main: g=[max(g,key=lambda p:p.area)]
    return g
CONT={'Asia':dict(continent='Asia',extra=['Russia'],clip_extra=(60,-90,180,90)),
 'Africa':dict(continent='Africa'),'North America':dict(continent='North America'),'South America':dict(continent='South America'),
 'Antarctica':dict(continent='Antarctica'),'Europe':dict(continent='Europe',drop=['Russia'],extra=['Russia'],clip_extra=(-30,30,60,90)),
 'Australia':dict(countries=['Australia','New Zealand','Papua New Guinea'])}
def continent(name):
    d=CONT[name]
    if 'countries' in d: ps=region(countries=d['countries'])
    else:
        gs=[_shape(f['geometry']) for f in geo() if f['properties']['CONTINENT']==d['continent'] and f['properties']['ADMIN'] not in d.get('drop',[])]
        if 'extra' in d:
            r=unary_union([_shape(f['geometry']) for f in geo() if f['properties']['ADMIN'] in d['extra']]).intersection(_box(*d['clip_extra']));gs.append(r)
        g=unary_union(gs);ps=[p for p in (g.geoms if g.geom_type!='Polygon' else [g]) if p.area>=.05]
    return ps
def landcut(key,polys,px=700,flat=None,outline=6,glow=None):
    """Orthographic cutout of polygons, satellite textured (or flat colour). Returns BGRA uint8, cached."""
    fn=f'img/land_{key}_{px}_{flat or "sat"}.png'
    if fn in _CACHE: return _CACHE[fn]
    if os.path.exists(fn): _CACHE[fn]=cv2.imread(fn,cv2.IMREAD_UNCHANGED);return _CACHE[fn]
    g=unary_union(polys);c=g.centroid;l0,p0=math.radians(c.x),math.radians(c.y)
    if key=='Antarctica': l0,p0=0,-math.pi/2
    def fwd(lon,lat):
        l=np.radians(lon)-l0;p=np.radians(lat)
        return np.cos(p)*np.sin(l), np.cos(p0)*np.sin(p)-np.sin(p0)*np.cos(p)*np.cos(l)
    rings=[]
    for p in polys:
        xs,ys=fwd(*np.array(p.exterior.coords).T);rings.append(np.c_[xs,-ys])
    allp=np.vstack(rings);mn=allp.min(0);mx=allp.max(0);s=(px-2*outline-20)/max(mx-mn);size=((mx-mn)*s+2*outline+20).astype(int)
    off=mn-(outline+10)/s
    # inverse ortho remap
    yy,xx=np.mgrid[0:size[1],0:size[0]].astype(np.float32);x=xx/s+off[0];y=-(yy/s+off[1])
    rho=np.sqrt(x*x+y*y);cc=np.arcsin(np.clip(rho,0,1));rho[rho==0]=1e-9
    lat=np.arcsin(np.clip(np.cos(cc)*np.sin(p0)+y*np.sin(cc)*np.cos(p0)/rho,-1,1))
    lon=l0+np.arctan2(x*np.sin(cc),rho*np.cos(cc)*np.cos(p0)-y*np.sin(cc)*np.sin(p0))
    lon=(np.degrees(lon)+180)%360-180;lat=np.degrees(lat);wd=world()
    mx_=((lon+180)/360*wd.shape[1]).astype(np.float32);my_=((90-lat)/180*wd.shape[0]).astype(np.float32)
    tex=cv2.remap(wd,mx_,my_,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    if flat: tex[:]=E.bgr(flat);tex=cv2.addWeighted(tex,.85,cv2.remap(wd,mx_,my_,cv2.INTER_LINEAR),.15,0)
    m=np.zeros(size[::-1],np.uint8)
    for r in rings: cv2.fillPoly(m,[((r-off)*s*8).astype(np.int32)],255,cv2.LINE_AA,shift=3)
    out=np.dstack([tex,m])
    # white outline
    edge=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(outline,outline)))
    o=np.dstack([np.full_like(tex,255),edge]);a=out[...,3:4]/255.
    comp=np.zeros_like(out);comp[...,:3]=(out[...,:3]*a+o[...,:3]*(1-a)).astype(np.uint8);comp[...,3]=np.maximum(m,(edge*.9).astype(np.uint8))
    cv2.imwrite(fn,comp);_CACHE[fn]=comp;return comp
def blit(im,cut,cx,cy,scale=1.,alpha=1.,shadow=True,rot=0.):
    """alpha-composite BGRA cut onto BGR im, centred."""
    if alpha<.01 or scale<.01: return im
    h,w=cut.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),rot,scale);M[0,2]+=cx-w/2;M[1,2]+=cy-h/2
    layer=cv2.warpAffine(cut,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    a=layer[...,3].astype(np.float32)/255*alpha
    if shadow:
        sh=cv2.GaussianBlur(cv2.resize(a,(W//4,H//4)),(0,0),4);sh=cv2.resize(sh,(W,H));sh=np.roll(np.roll(sh,22,0),12,1)*.55
        im=(im.astype(np.float32)*(1-sh[...,None])).astype(np.uint8)
    a3=a[...,None];return (im*(1-a3)+layer[...,:3]*a3).astype(np.uint8)
# ---------- backgrounds
_BG={}
def blueprint(tm,pan=(0,0)):
    if 'bp' not in _BG:
        b=np.zeros((H+400,W+400,3),np.float32);yy,xx=np.mgrid[0:H+400,0:W+400]
        r=np.sqrt(((xx-(W+400)/2)/(W*.8))**2+((yy-(H+400)/2)/(H*.7))**2);base=np.array([110,60,18],np.float32)  # BGR navy-blue
        b[:]=base;b*=np.clip(1.25-.6*r,0.45,1.25)[...,None]
        b=b.astype(np.uint8)
        for x in range(0,W+400,36): cv2.line(b,(x,0),(x,H+400),(150,95,40),1)
        for y in range(0,H+400,36): cv2.line(b,(0,y),(W+400,y),(150,95,40),1)
        for x in range(0,W+400,180): cv2.line(b,(x,0),(x,H+400),(190,130,60),2)
        for y in range(0,H+400,180): cv2.line(b,(0,y),(W+400,y),(190,130,60),2)
        _BG['bp']=b
    b=_BG['bp'];ox=int(200+pan[0]+30*math.sin(tm*.3));oy=int(200+pan[1]+20*math.cos(tm*.25))
    return b[oy:oy+H,ox:ox+W].copy()
def darkbg(tm,col=(28,18,10)):
    if 'dk' not in _BG:
        yy,xx=np.mgrid[0:H,0:W];r=np.sqrt(((xx-W/2)/W)**2+((yy-H*.45)/H)**2);_BG['dk']=np.clip(1.1-1.3*r,0.15,1)
    v=_BG['dk'];return (np.array(col,np.float32)*v[...,None]*2.2).clip(0,255).astype(np.uint8)
def paper(tm):
    if 'pp' not in _BG:
        rs=np.random.RandomState(4);n=np.zeros((H//8,W//8),np.float32)
        for k,a in ((1,1.),(2,.5),(4,.25)): n+=a*cv2.resize(rs.rand(H//(8*k)+1,W//(8*k)+1).astype(np.float32),(W//8,H//8),interpolation=cv2.INTER_CUBIC)
        n=cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC);n=(n-n.min())/(n.max()-n.min())
        cr=np.zeros((H,W),np.float32)
        for i in range(5):
            p=(rs.randint(0,W),rs.randint(0,H));q=(rs.randint(0,W),rs.randint(0,H));cv2.line(cr,p,q,1.,3,cv2.LINE_AA)
        cr=cv2.GaussianBlur(cr,(0,0),6)
        v=236+14*(n-.5)-12*cr;_BG['pp']=np.dstack([v*.97,v*.985,v]).clip(0,255).astype(np.uint8)
    return _BG['pp'].copy()
# ---------- scene drawing helpers (cairo on top)
def surf(im): return E.surface(im) if False else _surf(im)
def _surf(im):
    buf=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA);sf=C.ImageSurface.create_for_data(memoryview(buf).cast("B"),C.FORMAT_RGB24,W,H,W*4);return buf,sf,C.Context(sf)
def ease(u): u=E.cl(u);return 1-(1-u)**3
def enter(tm,a,d=.45): return E.back((tm-a)/d) if tm>a else 0
# ---------- 1) ranked board  items: [(label, value_text, cutBGRA, t_appear)]
def ranked_board(tm,t0,items,title=None,cap=True,scroll=0.):
    im=blueprint(tm-t0,(0,-scroll*(tm-t0)))
    n=len(items);rowh=min(250,(H-420)/n);y0=260+rowh/2-scroll*(tm-t0)*0
    for i,(lab,val,cut,ta) in enumerate(items):
        k=enter(tm,ta);y=y0+i*rowh
        if k>0:
            sc=min((rowh*1.08)/cut.shape[0],430/cut.shape[1])*min(k,1.15)
            im=blit(im,cut,W*.73+(1-min(k,1))*300,y,sc,min(1,k))
    buf,sf,c=_surf(im)
    for i,(lab,val,cut,ta) in enumerate(items):
        k=enter(tm,ta);y=y0+i*rowh
        if k<=0: continue
        x=W*.13-(1-min(k,1))*200
        E.text(c,f'{i+1}.',x,y-10,86,'#ffffff',k=min(k,1.1),out=.12)
        lines=lab.split('\n');sz=74 if len(lines)==1 else 64
        for j,l in enumerate(lines):
            c.save();E.font(c,sz);ext=c.text_extents(l);c.restore()
            E.text(c,l,x+70+ext[4]/2,y-28-(len(lines)-1)*30+j*62,sz,'#ffd23f',k=min(k,1.1),out=.12)
        c.save();E.font(c,38);ext=c.text_extents(val);c.restore()
        E.text(c,val,x+60+ext[4]/2,y+42+(len(lines)-1)*20,38,'#ffffff',k=min(k,1.1),out=.14)
    if title: E.text(c,title,W/2,150,70,'#ffffff',k=enter(tm,t0),out=.12)
    if cap: E.caption(c,tm)
    sf.flush();return buf
# ---------- 2) size comparison board: items [(label, area_text, cut, rel_scale, t)]
def compare_board(tm,t0,items,title=None):
    im=blueprint(tm-t0);n=len(items);ys=np.linspace(380,1080,n) if n>1 else [700]
    big=max(it[3] for it in items)
    for (lab,ar,cut,rel,ta),y in zip(items,ys):
        k=enter(tm,ta)
        if k>0:
            ap=max(1,(cut[...,3]>128).sum());sc=(300*(rel/big)**.5)/ap**.5*min(k,1.15)
            im=blit(im,cut,W/2,y,sc,min(1,k))
    buf,sf,c=_surf(im)
    for (lab,ar,cut,rel,ta),y in zip(items,ys):
        k=enter(tm,ta+.15)
        if k>0: E.text(c,ar,W/2,y,46,'#ffffff',k=min(k,1.1),out=.18);E.text(c,lab,W/2,y+58,34,'#cfe3ff',k=min(k,1.1),out=.18)
    if title: E.text(c,title,W/2,180,70,'#ffd23f',k=enter(tm,t0),out=.12)
    E.caption(c,tm);sf.flush();return buf
# ---------- 3) spotlight cutout with counter
def spotlight(tm,t0,cut,label=None,counter=None,col='#ffd23f',size=620,extra=None):
    im=darkbg(tm);u=tm-t0;k=enter(tm,t0)
    glow=cut.copy();glow[...,:3]=E.bgr(col)[::-1][::-1];
    sc=(size/max(cut.shape[:2]))*(1+.03*u)
    gl=cv2.GaussianBlur(cv2.resize(cut[...,3],(0,0),fx=.25,fy=.25),(0,0),6)
    g=cv2.GaussianBlur(cut[...,3],(0,0),18);gc=np.dstack([np.full_like(cut[...,:3],E.bgr(col)),(g*.8).astype(np.uint8)])
    im=blit(im,gc,W/2,H*.44,sc*1.06*min(k,1.1),min(1,k)*(.7+.3*math.sin(u*3)),shadow=False)
    im=blit(im,cut,W/2,H*.44,sc*min(k,1.1),min(1,k))
    buf,sf,c=_surf(im)
    if label: E.text(c,label,W/2,H*.44-sc*cut.shape[0]/2-70,80,col,k=min(k,1.1))
    if counter:
        n=counter(tm);E.text(c,str(n),W/2,260,150,'#ffffff',k=min(k,1.1),out=.1)
    if extra: extra(c,tm)
    E.caption(c,tm);sf.flush();return buf
# ---------- 4) cross-section side view
def cross_section(tm,t0,left='EUROPE',right='AFRICA',depth_label='900 m',sub='(2,952 ft)',bridge=0.,pan=0.,width_label=None):
    u=tm-t0;oy=int(-pan*ease(u/2.5)*600)
    im=np.zeros((H,W,3),np.uint8);sky=int(H*.42)+oy
    # sky
    for y in range(max(0,sky)): im[y]=(250-int(y/H*30),248-int(y/H*20),245)
    # water layers
    for i,col in enumerate([(150,95,30),(130,78,20),(110,62,14),(90,48,10)]):
        y0=max(0,sky+i*int(H*.12));im[y0:]=col
    rs=random.Random(3);bed=sky+int(H*.5)
    pts=[(0,bed)]+[(x,bed+rs.randint(-20,25)) for x in range(0,W+60,60)]+[(W,H+600),(0,H+600)];cv2.fillPoly(im,[np.array(pts,np.int32)],(40,28,18),cv2.LINE_AA)
    # cliffs
    def cliff(x0,x1,flip):
        pts=[];rs=random.Random(7+flip)
        for y in range(sky-90,bed+40,24):
            xx=x1+rs.randint(-18,18)+int(40*math.sin(y/90))
            pts.append((xx if not flip else W-xx,y))
        poly=[(0 if not flip else W,sky-110)]+pts+[(0 if not flip else W,bed+60)];cv2.fillPoly(im,[np.array(poly,np.int32)],(60,40,22),cv2.LINE_AA)
    cliff(0,int(W*.2),0);cliff(0,int(W*.2),1)
    buf,sf,c=_surf(im)
    # sun
    c.set_source_rgba(1,.9,.5,.9);c.arc(150,sky-300,70,0,7);c.fill()
    E.text(c,left,W*.25,sky-330,52,'#f5a623',out=0);E.text(c,right,W*.75,sky-330,52,'#f5a623',out=0)
    if bridge>0:
        kb=E.cl((u-bridge)/1.2);x0=W*.18;x1=W*.82;c.set_source_rgb(.15,.16,.2);c.set_line_width(14)
        c.move_to(x0,sky-40);c.line_to(x0+(x1-x0)*kb,sky-40);c.stroke()
        for i in range(1,7):
            xp=x0+(x1-x0)*i/7
            if xp<x0+(x1-x0)*kb: c.set_line_width(10);c.move_to(xp,sky-40);c.line_to(xp,bed);c.stroke();c.arc(xp-(x1-x0)/14,sky-40,(x1-x0)/14,0,math.pi);c.stroke()
    kd=E.cl((u-.6)/1.)
    if kd>0:
        xd=W*.62;c.set_source_rgba(1,1,1,.9);c.set_line_width(4);c.set_dash([14,10]);c.move_to(xd,sky);c.line_to(xd,sky+(bed-sky)*kd);c.stroke();c.set_dash([])
        if kd>.7: E.text(c,depth_label,xd-10,sky+(bed-sky)*.45,64,'#ffffff',k=E.back((kd-.7)/.3));E.text(c,sub,xd-10,sky+(bed-sky)*.45+60,34,'#cfe3ff',k=E.back((kd-.7)/.3))
    if width_label:
        kw=E.cl((u-1.6)/.8);c.set_source_rgba(1,.82,.2,kw);c.set_line_width(5);c.move_to(W*.2,sky-120);c.line_to(W*.2+W*.6*kw,sky-120);c.stroke()
        if kw>.6: E.text(c,width_label,W/2,sky-160,54,'#ffd23f',k=E.back((kw-.6)/.4))
    E.caption(c,tm);sf.flush();return buf
# ---------- 5) paper diagram: nodes [(x,y,icon,label,t)], edges [(i,j,t)]
def person(c,x,y,r,k,glow=False):
    c.save();c.translate(x,y);c.scale(k,k)
    if glow: c.set_source_rgba(.25,.6,1,.35);c.arc(0,0,r*1.35,0,7);c.fill()
    c.set_source_rgb(.97,.97,.97);c.arc(0,0,r,0,7);c.fill_preserve();c.set_source_rgb(.35,.37,.42);c.set_line_width(4);c.stroke()
    c.arc(0,-r*.22,r*.28,0,7);c.stroke();c.arc(0,r*.62,r*.5,math.pi*1.12,math.pi*1.88);c.stroke();c.restore()
def paper_diagram(tm,t0,nodes,edges,title=None):
    im=paper(tm);buf,sf,c=_surf(im)
    for i,j,ta in edges:
        k=E.cl((tm-ta)/.5)
        if k<=0: continue
        (x0,y0),(x1,y1)=nodes[i][:2],nodes[j][:2];mx=x0+(x1-x0)*k;my=y0+(y1-y0)*k
        for wd,a in ((18,.18),(9,.35),(4,1)): c.set_source_rgba(.25,.6,1,a);c.set_line_width(wd);c.move_to(x0,y0);c.line_to(x0,(y0+y1)/2) if False else None;c.move_to(x0,y0);c.line_to(mx,my);c.stroke()
    for (x,y,kind,lab,ta) in nodes:
        k=enter(tm,ta)
        if k<=0: continue
        lit=any(E.cl((tm-te)/.5)>=1 and (nodes[j][:2]==(x,y)) for i,j,te in edges)
        person(c,x,y,62,min(k,1.1),lit)
        if lab: E.text(c,lab,x,y+100,34,'#2a2f3a',out=0,k=min(k,1.1))
    if title: E.text(c,title,W/2,170,64,'#2a2f3a',out=0,k=enter(tm,t0))
    E.caption(c,tm);sf.flush();return buf
# ---------- 6) tilted 3D map card with sweeping stripes
def tilted_card(tm,t0,stripes=0,label=None):
    u=tm-t0;im=darkbg(tm,(40,22,8));wd=world()
    if 'card' not in _BG: _BG['card']=cv2.resize(wd,(1600,800),interpolation=cv2.INTER_AREA)
    card=_BG['card'].copy()
    if stripes:
        ns=int(E.cl(u/stripes)*24)
        cols=[(60,60,230),(60,160,240),(80,220,240),(90,220,120),(220,180,60),(220,100,90),(200,80,200)]
        for i in range(ns):
            ov=card[:,i*1600//24:(i+1)*1600//24];cv2.addWeighted(ov,.7,np.full_like(ov,cols[i%7]),.3,0,ov)
            cv2.line(card,(i*1600//24,0),(i*1600//24,800),(255,255,255),2)
    ang=math.radians(-8+4*math.sin(u*.6));tilt=.35
    src=np.float32([[0,0],[1600,0],[1600,800],[0,800]])
    cx,cy=W/2,H*.45;hw,hh=440*(1+.03*u),235*(1+.03*u)
    pts=[(-hw,-hh*(1-tilt)),(hw,-hh*(1-tilt)),(hw*1.08,hh),(-hw*1.08,hh)]
    dst=np.float32([[cx+x*math.cos(ang)-y*math.sin(ang),cy+x*math.sin(ang)+y*math.cos(ang)] for x,y in pts])
    Mp=cv2.getPerspectiveTransform(src,dst);layer=cv2.warpPerspective(card,Mp,(W,H));m=cv2.warpPerspective(np.full((800,1600),255,np.uint8),Mp,(W,H))
    sh=cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),6);sh=np.roll(cv2.resize(sh,(W,H)),30,0).astype(np.float32)/255*.6
    im=(im*(1-sh[...,None])).astype(np.uint8);a=(m.astype(np.float32)/255)[...,None];im=(im*(1-a)+layer*a).astype(np.uint8)
    buf,sf,c=_surf(im)
    if label: E.text(c,label,W/2,300,80,'#ffd23f',k=enter(tm,t0+.3))
    E.caption(c,tm);sf.flush();return buf
# ---------- 7) photo scene (Ken Burns), optional film strip + sepia
def photo_scene(tm,t0,name,zoom=(1.0,1.12),pan=(0,0),film=False,sepia=False,label=None,sub=None,dur=5.):
    u=E.cl((tm-t0)/dur);key=('ph',name)
    if key not in _BG:
        p=cv2.imread(f'img/{name}.png',cv2.IMREAD_UNCHANGED)
        if p.shape[2]==4: p=p[...,:3]
        _BG[key]=p
    p=_BG[key];ph,pw=p.shape[:2];z=zoom[0]+(zoom[1]-zoom[0])*u
    s=max(W/pw,H/ph)*z;M=np.float32([[s,0,W/2-pw*s/2+pan[0]*u],[0,s,H/2-ph*s/2+pan[1]*u]])
    im=cv2.warpAffine(p,M,(W,H),borderMode=cv2.BORDER_REFLECT_101)
    if sepia: g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32);im=np.dstack([g*.75,g*.92,g*1.08]).clip(0,255).astype(np.uint8)
    im=E.darken(im,.25)
    buf,sf,c=_surf(im)
    if film:
        c.set_source_rgb(.05,.05,.05);c.rectangle(0,0,110,H);c.fill();c.rectangle(W-110,0,110,H);c.fill()
        off=(tm*120)%90
        for y in np.arange(-90,H+90,90):
            for x in (35,W-75): E.rr(c,x,y+off,40,52,8);c.set_source_rgb(.9,.88,.8);c.fill()
    if label: E.text(c,label,W/2,300,90,'#ffffff',k=enter(tm,t0+.3))
    if sub: E.text(c,sub,W/2,400,46,'#ffd23f',k=enter(tm,t0+.5))
    E.caption(c,tm);sf.flush();return buf
# ---------- split comparison with yellow divider
def split(tm,t0,left_buf,right_buf):
    u=ease((tm-t0)/.6);x=int(W-(W/2)*u)
    out=left_buf.copy();out[:,x:]=right_buf[:,x:];cv2.rectangle(out,(x-5,0),(x+5,H),(40,200,255,255),-1);return out

# ---------- calendar page: month grid, days crossed out in sequence
def calendar_page(tm,t0,month='OCTOBER',year='1582',first_wd=0,ndays=31,cross=(),cross_t=0.,cross_dt=.12,hide=False,col='#e0303a',extra=None):
    im=blueprint(tm-t0);buf,sf,c=_surf(im);k=enter(tm,t0);u=tm-t0
    c.save();c.translate(W/2,H*.43);c.scale(max(1e-3,min(k,1.06)),max(1e-3,min(k,1.06)));c.rotate(-.02+.01*math.sin(u))
    pw,ph=900,860;f=lambda:E.rr(c,-pw/2,-ph/2,pw,ph,30);E.shadow(c,f,6,10);f();c.set_source_rgb(1,1,1);c.fill()
    c.save();E.rr(c,-pw/2,-ph/2,pw,150,30);c.clip();c.set_source_rgb(*E.rgb(col));c.paint();c.restore()
    E.text(c,f'{month} {year}',0,-ph/2+75,64,'#ffffff',out=0)
    cw=pw/7;ch=(ph-230)/6;x0=-pw/2;y0=-ph/2+200
    for i,d in enumerate('MTWTFSS'): E.text(c,d,x0+cw*(i+.5),y0-20,30,'#8a8f99',out=0)
    for d in range(1,ndays+1):
        idx=first_wd+d-1;cx=x0+cw*(idx%7+.5);cy=y0+ch*(idx//7+.5)+20
        j=list(cross).index(d) if d in cross else -1
        kc=E.cl((tm-(cross_t+j*cross_dt))/.18) if j>=0 else 0
        fade=1-(.75*E.cl((tm-(cross_t+len(cross)*cross_dt+.4))/.5) if hide and j>=0 else 0)
        E.text(c,str(d),cx,cy,52,'#1a1f2b' if j<0 else '#9aa0aa',out=0,a=fade)
        if kc>0:
            c.set_source_rgba(.88,.19,.23,fade);c.set_line_width(9);c.set_line_cap(C.LINE_CAP_ROUND);r=34
            c.move_to(cx-r,cy-r);c.line_to(cx-r+2*r*kc,cy-r+2*r*kc);c.stroke()
            if kc>.5: kk=(kc-.5)*2;c.move_to(cx+r,cy-r);c.line_to(cx+r-2*r*kk,cy-r+2*r*kk);c.stroke()
    c.restore()
    if extra: extra(c,tm)
    E.caption(c,tm);sf.flush();return buf

# ================= animated breakaways (v2) =================
def stars(tm,seed=1,n=260):
    if ('st',seed) not in _BG:
        rs=np.random.RandomState(seed);im=np.zeros((H,W,3),np.uint8);im[:]=(22,10,6)
        for _ in range(n):
            x,y=rs.randint(0,W),rs.randint(0,H);b=rs.randint(90,255);cv2.circle(im,(x,y),rs.choice([1,1,1,2]),(b,b,b),-1,cv2.LINE_AA)
        _BG[('st',seed)]=im
    return _BG[('st',seed)].copy()
def globe(px=300,lon=15,lat=20):
    key=('gl',px,lon,lat)
    if key in _BG: return _BG[key]
    yy,xx=np.mgrid[0:px,0:px].astype(np.float32);x=(xx-px/2)/(px/2);y=-(yy-px/2)/(px/2);rho=np.sqrt(x*x+y*y);inside=rho<1
    l0,p0=math.radians(lon),math.radians(lat);cc=np.arcsin(np.clip(rho,0,1));rho[rho==0]=1e-9
    la=np.arcsin(np.clip(np.cos(cc)*np.sin(p0)+y*np.sin(cc)*np.cos(p0)/rho,-1,1));lo=l0+np.arctan2(x*np.sin(cc),rho*np.cos(cc)*np.cos(p0)-y*np.sin(cc)*np.sin(p0))
    wd=world();mx=(((np.degrees(lo)+180)%360)/360*wd.shape[1]).astype(np.float32);my=((90-np.degrees(la))/180*wd.shape[0]).astype(np.float32)
    tex=cv2.remap(wd,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)
    shade=np.clip(.35+.75*np.sqrt(np.clip(1-rho*rho,0,1))+.25*(x*-.5+y*.5),0,1.2)[...,None];tex=(tex*shade).clip(0,255)
    a=(np.clip((1-rho)*px/2,0,1)*255).astype(np.uint8);out=np.dstack([tex.astype(np.uint8),a]);_BG[key]=out;return out
def orbit_scene(tm,t0,phase_fn,label_fn=None,ghost=0.,trail=1.,extra=None):
    """phase_fn(tm)->orbit angle in laps (float). ghost: 0..1 visibility of the 'real year' gap marker."""
    im=stars(tm);cx,cy=W/2,H*.43;rx,ry=400,270
    buf,sf,c=_surf(im)
    g=C.RadialGradient(cx,cy,0,cx,cy,220);g.add_color_stop_rgba(0,1,.95,.6,1);g.add_color_stop_rgba(.35,1,.75,.2,.9);g.add_color_stop_rgba(1,1,.5,.1,0)
    c.set_source(g);c.arc(cx,cy,220,0,7);c.fill()
    c.save();c.translate(cx,cy);c.scale(rx,ry);c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(1,1,1,.35);c.set_line_width(3);c.set_dash([10,10]);c.stroke();c.set_dash([])
    ph=phase_fn(tm);ang=-math.pi/2+2*math.pi*(ph%1)
    if trail>0:
        c.set_line_width(8);c.set_line_cap(C.LINE_CAP_ROUND)
        for i in range(30):
            a0=ang-i*.035;a1=ang-(i+1)*.035;c.set_source_rgba(.4,.8,1,(1-i/30)*.8*trail);c.move_to(cx+rx*math.cos(a0),cy+ry*math.sin(a0));c.line_to(cx+rx*math.cos(a1),cy+ry*math.sin(a1));c.stroke()
    if ghost>0:
        a_end=-math.pi/2;a_g=a_end-.16
        c.set_source_rgba(1,.35,.35,ghost);c.set_line_width(14);c.arc(cx,cy,1,0,0);c.save();c.translate(cx,cy);c.scale(rx,ry);c.new_path();c.arc(0,0,1,a_g,a_end);c.restore();c.stroke()
        E.text(c,'\u221211 min',cx+40,cy-ry-80,64,'#ff6b6b',a=ghost)
    sf.flush();im=cv2.cvtColor(buf,cv2.COLOR_BGRA2BGR)
    gl=globe(150,15+tm*40,15);im=blit(im,gl,cx+rx*math.cos(ang),cy+ry*math.sin(ang),1.,1.,shadow=False)
    buf,sf,c=_surf(im)
    if label_fn: label_fn(c,tm)
    if extra: extra(c,tm)
    E.caption(c,tm);sf.flush();return buf
def vs_calendars(tm,t0,l=('JULIAN','365\u00bc'),r=('REAL YEAR','365.2422'),lc='#e0303a',rc='#2d7ff0'):
    im=blueprint(tm-t0);buf,sf,c=_surf(im);u=tm-t0
    for side,(nm,val),col in ((-1,l,lc),(1,r,rc)):
        k=ease(u/.5);x=W/2+side*(260+(1-k)*500)+side*8*math.sin(u*18)*(u>.6);y=H*.42+6*math.sin(u*14+side)
        c.save();c.translate(x,y);c.rotate(side*(.08+.03*math.sin(u*9)));f=lambda:E.rr(c,-170,-200,340,400,26);E.shadow(c,f,6,10);f();c.set_source_rgb(1,1,1);c.fill()
        c.save();E.rr(c,-170,-200,340,110,26);c.clip();c.set_source_rgb(*E.rgb(col));c.paint();c.restore()
        E.text(c,nm,0,-145,44,'#ffffff',out=0);E.text(c,val,0,40,74,'#1a1f2b',out=0);E.text(c,'days',0,120,40,'#8a8f99',out=0);c.restore()
    kv=E.back((u-.5)/.35)
    if kv>0:
        c.save();c.translate(W/2,H*.42);c.scale(kv,kv)
        pts=[(-30,-170),(25,-40),(-15,-30),(35,160),(-20,10),(20,0)];c.move_to(*pts[0]);[c.line_to(*p) for p in pts[1:]];c.close_path()
        c.set_source_rgba(1,.85,.2,.6+.4*abs(math.sin(u*12)));c.fill();c.restore()
        E.text(c,'VS',W/2,H*.42+240,110,'#ffd23f',k=kv)
    E.caption(c,tm);sf.flush();return buf
def drift_strip(tm,t0,t_go,t_end,days=10):
    im=blueprint(tm-t0);buf,sf,c=_surf(im);u=tm-t0;k=enter(tm,t0)
    x0=80;x1=W-80;y1=H*.33;y2=H*.52
    def day_x(d): return x0+(x1-x0)*(d-1)/30
    c.set_source_rgba(1,1,1,.95);E.rr(c,x0-20,y1-70,x1-x0+40,140,20);c.fill()
    E.text(c,'MARCH  (calendar)',W/2,y1-115,44,'#ffffff',k=min(k,1.05))
    for d in range(1,32):
        x=day_x(d);c.set_source_rgb(.2,.22,.28);c.set_line_width(3 if d%5==0 else 1.5);c.move_to(x,y1+40);c.line_to(x,y1+(10 if d%5 else 0));c.stroke()
        if d in (1,5,10,15,21,25,31): E.text(c,str(d),x,y1-20,34,'#1a1f2b' if d!=21 else '#e0303a',out=0)
    dr=days*E.cl((tm-t_go)/max(.1,t_end-t_go));xs=day_x(21-dr)
    E.text(c,'SPRING (sun)',W/2,y2+130,44,'#ffd23f',k=min(k,1.05))
    stk=E.emo('sun');sc=150/256;c.save();c.translate(xs,y2+20);c.scale(sc,sc);c.set_source_surface(stk,-128,-128);c.paint();c.restore()
    c.set_source_rgba(1,.82,.2,.9);c.set_line_width(4);c.set_dash([10,8]);c.move_to(xs,y2-50);c.line_to(xs,y1+45);c.stroke();c.set_dash([])
    if dr>.3:
        c.set_source_rgba(1,.35,.35,.9);c.set_line_width(10);c.move_to(day_x(21),y1+90);c.line_to(xs,y1+90);c.stroke()
        E.text(c,f'{int(round(dr))} DAYS OFF',W/2,240,110,'#ff6b6b',k=1)
    E.caption(c,tm);sf.flush();return buf
def tearoff(tm,t0,t_start,dt,pages,month='JAN',day0=31,next_month='FEB',day1=14,col='#e0303a',title=None,extra=None):
    im=darkbg(tm,(30,14,40));buf,sf,c=_surf(im);u=tm-t0;k=enter(tm,t0)
    cx,cy=W/2,H*.43;n_off=int(E.cl((tm-t_start)/dt,0,pages)) if tm>t_start else 0
    def page(x,y,rot,txt_m,txt_d,a=1.,s=1.):
        c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s);f=lambda:E.rr(c,-230,-260,460,520,24);E.shadow(c,f,5,10);f();c.set_source_rgba(1,1,1,a);c.fill()
        c.save();E.rr(c,-230,-260,460,130,24);c.clip();c.set_source_rgba(*E.rgb(col),a);c.paint();c.restore()
        E.text(c,txt_m,0,-195,60,'#ffffff',out=0,a=a);E.text(c,str(txt_d),0,60,200,'#1a1f2b',out=0,a=a);c.restore()
    cur=(next_month,day1) if n_off>=pages else (month,day0) if n_off==0 else ('',0)
    if n_off>=pages: page(cx,cy,0,next_month,day1,1,min(k,1.05))
    else: page(cx,cy,0,month if n_off==0 else '\u2014','?' if n_off>0 else day0,1,min(k,1.05))
    for i in range(pages):
        tf=t_start+i*dt
        if tm<tf or tm>tf+1.: continue
        q=(tm-tf);page(cx+q*(700 if i%2 else -650),cy-300*q+900*q*q,(1 if i%2 else -1)*q*2.5,'',f'',max(0,1-q),1)
    if title: E.text(c,title,W/2,230,80,'#ffd23f',k=min(k,1.05))
    if extra: extra(c,tm)
    E.caption(c,tm);sf.flush();return buf
def time_tunnel(tm,t0,years):
    im=np.zeros((H,W,3),np.uint8);im[:]=(30,8,18);buf,sf,c=_surf(im);u=tm-t0;cx,cy=W/2,H*.44
    rs=random.Random(5)
    for i in range(140):
        a=rs.random()*6.283;sp=.6+rs.random();r0=((u*sp*900+rs.random()*1400)%1400)
        L=60+r0*.25;c.set_source_rgba(.75,.55,1,min(1,r0/500));c.set_line_width(2+r0/300)
        c.move_to(cx+math.cos(a)*r0,cy+math.sin(a)*r0);c.line_to(cx+math.cos(a)*(r0+L),cy+math.sin(a)*(r0+L));c.stroke()
    for i,y in enumerate(years):
        q=(u-i*.55)/1.2
        if 0<q<1: s=.3+q*2.2;E.text(c,str(y),cx+(i%2*2-1)*q*180,cy-q*120,90*s,'#ffffff',a=max(0,1-q**3))
    stk=E.emo('rocket');sc=(260+20*math.sin(u*20))/256;c.save();c.translate(cx,cy+40);c.rotate(-.6+.05*math.sin(u*15));c.scale(sc,sc);c.set_source_surface(stk,-128,-128);c.paint();c.restore()
    E.caption(c,tm);sf.flush();return buf
def split_cal(tm,t0,t_flip):
    u=tm-t0;im=np.zeros((H,W,3),np.uint8);xdiv=int(W-(W/2)*ease(u/.6))
    im[:,:]=(120,40,90);im[:,xdiv:]=(150,90,30)
    buf,sf,c=_surf(im)
    E.text(c,'OLD CALENDAR',W*.25,300,50,'#e6d5ff',k=enter(tm,t0+.2));E.text(c,'OUR CALENDAR',W*.75,300,50,'#cfe3ff',k=enter(tm,t0+.4))
    E.calcard(c,W*.25,H*.42,'DEC',25,enter(tm,t0+.25),'#6a3fb5',-.05)
    kf=E.cl((tm-t_flip)/.5);sx=abs(math.cos(math.pi*kf))
    c.save();c.translate(W*.75,H*.42);c.scale(max(.02,sx),1);c.translate(-W*.75,-H*.42)
    E.calcard(c,W*.75,H*.42,'DEC' if kf<.5 else 'JAN',25 if kf<.5 else 7,enter(tm,t0+.45),'#2d7ff0' if kf<.5 else '#e0303a',.05);c.restore()
    if kf>=1: E.text(c,'= same day',W/2,H*.62,64,'#ffd23f',k=enter(tm,t_flip+.5))
    c.set_source_rgb(1,.82,.2);c.rectangle(xdiv-6,0,12,H);c.fill()
    E.caption(c,tm);sf.flush();return buf

# ===== reel-vocabulary versions =====
def earth_scene(tm,t0,label_fn=None,spin=25):
    """El Nino style: rotating globe on a starfield, counters/labels on top."""
    im=stars(tm);u=tm-t0;k=enter(tm,t0)
    gl=globe(560,15+u*spin,18);im=blit(im,gl,W/2,H*.45,min(k,1.05)*(1+.02*u),1.,shadow=False)
    buf,sf,c=_surf(im)
    if label_fn: label_fn(c,tm)
    E.caption(c,tm);sf.flush();return buf
def slash_split(tm,t0,left_fn,right_fn,t_right,slope=.32):
    """UAE-style: right panel slides in behind a slanted white divider at t_right."""
    L=left_fn(tm)[...,:3].copy()
    if tm<t_right: return cv2.cvtColor(L,cv2.COLOR_BGR2BGRA)
    R=right_fn(tm)[...,:3];u=ease((tm-t_right)/.55);x=W+80-(W/2+80)*u
    yy,xx=np.mgrid[0:H:4,0:W:4];m=((xx-(x-slope*(yy-H/2)))>0).astype(np.uint8)*255;m=cv2.resize(m,(W,H),interpolation=cv2.INTER_NEAREST)
    cv2.copyTo(R,m,L);buf,sf,c=_surf(L)
    for wd,a in ((26,.25),(10,1.)): c.set_source_rgba(1,1,1,a);c.set_line_width(wd);c.move_to(x+slope*H/2,0);c.line_to(x-slope*H/2,H);c.stroke()
    E.caption(c,tm);sf.flush();return buf
def board_card(tm,t0,mon,day_fn,col='#2d7ff0',icon=None,extra=None):
    im=blueprint(tm-t0);buf,sf,c=_surf(im);k=enter(tm,t0)
    E.calcard(c,W/2,H*.42,mon,day_fn(tm),min(k,1.05)*2.2,col,-.03+.02*math.sin((tm-t0)*2))
    if icon: s=E.emo(icon);sc=170/256*min(k,1.05);c.save();c.translate(W/2+270,H*.42-230);c.scale(sc,sc);c.set_source_surface(s,-128,-128);c.paint();c.restore()
    if extra: extra(c,tm)
    E.caption(c,tm);sf.flush();return buf
def yellow_split(tm,t0,left_fn,right_fn):
    """Gibraltar-style compare: two scenes side by side with a yellow divider sliding to centre."""
    Lb=left_fn(tm)[...,:3];Rb=right_fn(tm)[...,:3];u=ease((tm-t0)/.6);x=int(W-(W/2)*u)
    out=Lb.copy()
    sh=int((W/2-x)/2) if False else 0
    out[:,x:]=Rb[:,x:];cv2.rectangle(out,(x-6,0),(x+6,H),(40,200,255),-1)
    buf,sf,c=_surf(out);E.caption(c,tm);sf.flush();return buf
