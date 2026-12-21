import cv2,json,sys,numpy as np,cairocffi as C,math,subprocess
from itertools import groupby
W,H,FPS=1080,1920,30;P=60;import os;VID=os.environ['VID'];PRE=os.environ.get('MAPPRE','eu_');L0=float(os.environ.get('MAPL0','-80'))
def my(lat): return math.degrees(math.log(math.tan(math.pi/4+math.radians(lat)/2)))
YT=my(83.5)
M=[np.load(f'{PRE}m{i}.npy',mmap_mode='r') for i in range(3)]
D=json.load(open(f'v/{VID}.json'));T={l['id']:(l['t0'],l['t1']) for l in D['lines']};DUR=D['dur']
def w(id,k):
    import re
    ws=next(l for l in D['lines'] if l['id']==id)['words']
    for x in ws:
        if re.sub(r"[^\w']",'',x['w']).lower()==k.lower(): return x['t0']
    for x in ws:
        if k.lower() in x['w'].lower(): return x['t0']
    raise KeyError(k)
cl=lambda x,a=0.,b=1.:min(b,max(a,x))
def sm(a,b,x): t=cl((x-a)/(b-a));return t*t*(3-2*t)
def back(x): x=cl(x)-1;return 1+2.7*x**3+1.7*x**2
def win(t,a,b,i=.25,o=.25): return sm(a,a+i,t)*(1-sm(b-o,b,t))
# ---- geo
def merc(a):
    a=np.asarray(a,float)[:,:2];lo=a[:,0].copy();la=np.clip(a[:,1],-8,83.4)
    return np.stack([lo,np.degrees(np.log(np.tan(np.pi/4+np.radians(la)/2)))],1)
def rings(g):
    ps=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    return [p[0] for p in ps]
def simp(r,e):
    a=cv2.approxPolyDP((r*1000).astype(np.int32).reshape(-1,1,2),e*1000,True).reshape(-1,2)/1000.
    return a if len(a)>3 else None
def shape(rs,minA=.004):
    rs=[merc(r) for r in rs];rs=[r for r in rs if cv2.contourArea(r.astype(np.float32))>minA]
    return [r for r in (simp(r,.006) for r in rs) if r is not None],[r for r in (simp(r,.05) for r in rs if cv2.contourArea(r.astype(np.float32))>.05) if r is not None]
A0=json.load(open('dl/ne_10m_admin_0_countries.geojson'))['features'];A1=json.load(open('dl/ne_10m_admin_1_states_provinces.geojson'))['features']
G={}
def ctry(n): return rings(next(f for f in A0 if f['properties']['ADMIN']==n)['geometry'])
def state(n,adm): return rings(next(f for f in A1 if f['properties']['name']==n and f['properties']['admin']==adm)['geometry'])
def reg(name,rs,minA=.004): G[name]=shape(rs,minA)
def regpoly(name,pts): a=merc(np.array(pts,float));G[name]=([a],[a])
EASE=None
def setcams(K,ease=None):
    global KA,EASE
    KA=np.array([(k[0],k[1],my(k[2]),math.log(k[3]),k[4],k[5]) for k in K]);assert (np.diff(KA[:,0])>0).all(),np.diff(KA[:,0]);EASE=ease
TR=[];MOVES=[]
def shots(L,mv=.95,drift=1.16,dur=None):
    dur=dur or DUR;K=[];E=[];sg=1;TR.clear();MOVES.clear()
    def dr(p,f): return (p[0],p[1],p[2]*f,p[3]+.7*sg*(f>1),p[4])
    K.append((0,)+tuple(L[0][1:6]));E.append(0)
    for i in range(1,len(L)):
        ti=L[i][0];kind=L[i][6] if len(L[i])>6 else 'move';pe=K[-1][0];p=tuple(L[i][1:6])
        if ti<pe+.05: ti=pe+.05
        prev=dr(tuple(L[i-1][1:6]),drift)
        if kind in ('move','blur'):
            K.append((ti,)+prev);E.append(1);sg=-sg;K.append((ti+mv,)+p);E.append(0);MOVES.append((ti,kind))
            if kind=='blur': TR.append((ti+mv*.35,'blur',.45))
        elif kind=='crash':
            K.append((ti,)+prev);E.append(0);K.append((ti+.001,p[0],p[1],p[2]*2.6,p[3]+5*sg,p[4]));E.append(3);sg=-sg;K.append((ti+.8,)+p);E.append(0)
            TR.append((ti,'crash',.42));MOVES.append((ti,'crash'))
        elif kind=='cloud':
            K.append((ti+.6,)+prev);E.append(0);K.append((ti+.601,p[0],p[1],p[2]*1.25,p[3],p[4]));E.append(3);K.append((ti+1.5,)+p);E.append(0)
            TR.append((ti,'cloud',1.3));MOVES.append((ti,'cloud'))
        else:
            K.append((ti,)+prev);E.append(0);K.append((ti+.001,)+p);E.append(0)
            TR.append((ti,kind,.9));MOVES.append((ti,kind))
    K.append((max(dur,K[-1][0]+.1),)+dr(tuple(L[-1][1:6]),drift));E.append(0)
    setcams(K,E)
def cam(x):
    i=int(np.clip(np.searchsorted(KA[:,0],x,'right')-1,0,len(KA)-2));a,b=KA[i],KA[i+1];k=cl((x-a[0])/(b[0]-a[0]))
    far=abs(a[1]-b[1])+abs(math.exp(a[3])-math.exp(b[3]))*.3
    if EASE is not None:
        e=EASE[i];k=(16*k**5 if k<.5 else 1-(-2*k+2)**5/2) if e==1 else (1-2**(-10*k) if k<1 else 1.) if e==3 else k
    else: k=k*k*(3-2*k) if far>4 else k
    v=a[1:]+(b[1:]-a[1:])*k
    if abs(a[1]-b[1])>80: v=v.copy();v[2]-=.95*math.sin(math.pi*k)
    return v
MB=[0];HZ=[-1e9]
def homog(x):
    MB[0]=x;return _homog(x)
def _homog(x):
    lo,y,z,r,ti=cam(x);z=math.exp(z);td=ti;r=math.radians(r);ti=math.radians(ti);f=2300.-1450.*cl((td-28)/30)
    HZ[0]=H*.46-f/math.tan(ti) if ti>0.01 else -1e9
    A=np.array([[z,0,-z*lo],[0,-z,z*y],[0,0,1.]]);R=np.array([[math.cos(r),-math.sin(r),0],[math.sin(r),math.cos(r),0],[0,0,1.]])
    Q=np.array([[1,0,0],[0,math.cos(ti),0],[0,-math.sin(ti)/f,1.]])
    S=np.array([[1,0,W/2],[0,1,H*.46],[0,0,1.]])
    return S@Q@R@A,z
def prj(Hm,p):
    p=np.atleast_2d(p);q=np.c_[p,np.ones(len(p))]@Hm.T;return q[:,:2]/q[:,2:]
LL=lambda lo,la:(lo,my(la))
_SKY={}
def _sky(out,hz):
    hz=int(hz);yy=np.arange(H,dtype=np.float32)[:,None]
    haze=np.clip(1-(yy-hz)/650,0,1)**1.4;haze[yy<hz+2]=1
    if 'c' not in _SKY:
        g=np.zeros((H,1,3),np.float32);t=np.linspace(0,1,H)[:,None]
        _SKY['c']=g
    sky=np.empty((H,1,3),np.float32);t=np.clip((hz-yy)/max(1,hz+1),0,1)
    top=np.array([120,60,20],np.float32);hor=np.array([235,215,190],np.float32)
    sky[:,0]=hor*(1-t)+top*t
    o=out.astype(np.float32);hz3=haze[...,None]
    return (o*(1-hz3)+sky*hz3).astype(np.uint8)
def base(Hm,z,blur=True):
    if blur:
        x=MB[0];H2,z2=_homog(x-1/45);q=np.array([(W/2,H*.3),(W/2,H*.7),(W*.15,H/2),(W*.85,H/2)])
        dpx=np.abs(prj(H2@np.linalg.inv(Hm),q)-q).max()
        if dpx>14:
            n=3 if dpx<70 else 5;acc=None
            for j in range(n):
                Hj,zj=_homog(x-j/45/(n-1));im=base(Hj,zj,False).astype(np.uint16) if acc is None else None
                acc=im if acc is None else acc+base(Hj,zj,False)
            return (acc//n).astype(np.uint8)
    lv=0 if z>26 else 1 if z>12 else 2;s=(1,2,4)[lv];im=M[lv];h,ww=im.shape[:2];px=P/s
    yt=max(0,HZ[0]+25)
    if yt>0: lv=max(lv,1) if yt>H*.05 else lv;s=(1,2,4)[lv];im=M[lv];h,ww=im.shape[:2];px=P/s
    c=prj(np.linalg.inv(Hm),[(0,yt),(W,yt),(W,H),(0,H)]);X=(c[:,0]-L0)*px;Y=(YT-c[:,1])*px
    x0,x1=int(max(0,X.min()-4)),int(min(ww,X.max()+5));y0,y1=int(max(0,Y.min()-4)),int(min(h,Y.max()+5))
    m2d=np.array([[1/px,0,L0+(x0)/px],[0,-1/px,YT-y0/px],[0,0,1.]])
    crop=np.ascontiguousarray(im[y0:y1,x0:x1])
    out=cv2.warpPerspective(crop,Hm@m2d,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    if HZ[0]>-400 and y0==0:
        val=cv2.warpPerspective(np.full(crop.shape[:2],255,np.uint8),Hm@m2d,(W,H),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
        nb=(val==0);nb[int(H*.46):]=False;nf=cv2.GaussianBlur(cv2.resize(nb.astype(np.float32),(W//4,H//4)),(0,0),10);nf=np.clip(cv2.resize(nf,(W,H))*1.6,0,1)[...,None];out=(out*(1-nf)+np.float32([215,190,150])*nf).astype(np.uint8)
    if HZ[0]>-400: out=_sky(out,HZ[0])
    return out
def _clipw(r,wv,Hm,eps=None):
    eps=eps or abs(Hm[2,2])*.08
    out=[];n=len(r)
    for i in range(n):
        a,b=r[i],r[(i+1)%n];wa,wb=wv[i],wv[(i+1)%n]
        if wa>=eps: out.append(a)
        if (wa>=eps)!=(wb>=eps): u=(eps-wa)/(wb-wa);out.append(a+(b-a)*u)
    return np.array(out) if out else np.zeros((0,2))
def mask(Hm,z,g):
    ce=prj(np.linalg.inv(Hm),[(W/2,H/2)])[0];R=3000/z
    m=np.zeros((H,W),np.uint8);pts=[]
    for r in G[g][0 if z>30 else 1]:
        r=np.clip(r,ce-R,ce+R)
        if HZ[0]>-H:
            wv=np.c_[r,np.ones(len(r))]@Hm[2];r=_clipw(r,wv,Hm)
            if len(r)<3: continue
        q=prj(Hm,r)
        if q[:,0].max()<0 or q[:,0].min()>W or q[:,1].max()<0 or q[:,1].min()>H: continue
        pts.append(np.round(np.clip(q,-60000,60000)*16).astype(np.int32))
    for p in pts: cv2.fillPoly(m,[p],255,cv2.LINE_AA,4)
    return m,pts
def bgr(h): return (int(h[5:7],16),int(h[3:5],16),int(h[1:3],16))
def fill(im,Hm,z,g,col,a,edge=1.,flag=None):
    if a<.01: return im
    m,pts=mask(Hm,z,g)
    if not pts: return im
    if flag is None: s=np.empty_like(im);s[:]=bgr(col)
    else:
        fi,(lo0,la0,lo1,la1)=flag;fh,fw=fi.shape[:2];q=prj(Hm,[LL(lo0,la1),LL(lo1,la1),LL(lo1,la0),LL(lo0,la0)]).astype(np.float32)
        s=cv2.warpPerspective(fi,cv2.getPerspectiveTransform(np.float32([(0,0),(fw,0),(fw,fh),(0,fh)]),q),(W,H),borderMode=cv2.BORDER_REPLICATE,flags=cv2.INTER_AREA)
    tint=cv2.addWeighted(im,.5,s,.62,-10)
    wm=m.astype(np.float32)*(a/255);im=cv2.blendLinear(tint,im,wm,1-wm)
    if edge>0:
        e=np.zeros((H//2,W//2),np.uint8)
        for p in pts: cv2.polylines(e,[p//2],True,255,3 if z>30 else 2,cv2.LINE_AA,4)
        gl=cv2.resize(cv2.GaussianBlur(e,(0,0),4),(W,H));l=np.zeros((H,W),np.uint8)
        for p in pts: cv2.polylines(l,[p],True,255,3 if z>30 else 2,cv2.LINE_AA,4)
        wh=np.full_like(im,255)
        wl=np.maximum(gl.astype(np.float32)*.55,l.astype(np.float32)*.85)*(a*edge/255);im=cv2.blendLinear(wh,im,wl,1-wl)
    return im
# ---- flags
def ru_flag():
    f=np.zeros((300,450,3),np.uint8);f[:100]=(245,245,245);f[100:200]=(170,60,10);f[200:]=(40,40,215);return f
def cv(wd,ht,fn):
    s=C.ImageSurface(C.FORMAT_RGB24,wd,ht);c=C.Context(s);fn(c);return np.frombuffer(s.get_data(),np.uint8).reshape(ht,wd,4)[...,:3].copy()
def star(c,x,y,r):
    for i in range(10):
        a=-math.pi/2+i*math.pi/5;q=r if i%2==0 else r*.4;(c.move_to if i==0 else c.line_to)(x+q*math.cos(a),y+q*math.sin(a))
    c.close_path();c.fill()
def us_(c):
    for i in range(13): c.set_source_rgb(*((.78,.1,.18) if i%2==0 else (1,1,1)));c.rectangle(0,i*30,741,31);c.fill()
    c.set_source_rgb(.15,.2,.45);c.rectangle(0,0,296,210);c.fill();c.set_source_rgb(1,1,1)
    for r in range(9):
        for k in range(6 if r%2==0 else 5): star(c,25+k*49+(0 if r%2==0 else 24),21+r*21,9)
def uk_(c):
    c.set_source_rgb(.0,.14,.41);c.paint()
    def ln(x0,y0,x1,y1,w_,col): c.set_source_rgb(*col);c.set_line_width(w_);c.move_to(x0,y0);c.line_to(x1,y1);c.stroke()
    wt=(1,1,1);rd=(.8,.06,.18)
    for a in((0,0,600,300),(0,300,600,0)): ln(*a,60,wt)
    for a in((0,0,600,300),(0,300,600,0)): ln(*a,20,rd)
    ln(300,0,300,300,100,wt);ln(0,150,600,150,100,wt);ln(300,0,300,300,60,rd);ln(0,150,600,150,60,rd)
FR,FU,FK=ru_flag(),cv(741,390,us_),cv(600,300,uk_)
def surf(f):
    a=np.dstack([f,np.full(f.shape[:2],255,np.uint8)]);return C.ImageSurface.create_for_data(bytearray(a.tobytes()),C.FORMAT_RGB24,f.shape[1],f.shape[0],f.shape[1]*4)
SF={'ru':(surf(FR),450,300),'us':(surf(FU),741,390),'uk':(surf(FK),600,300)}
# ---- drawing
def font(c,s): c.select_font_face('Poppins',C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD);c.set_font_size(s)
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
def text(c,s,x,y,size,col='#ffffff',a=1,out=.16,k=1,ocol='#0a1420'):
    if a<.01 or k<.02: return
    c.save();c.translate(x,y);c.scale(k,k);font(c,size);e=c.text_extents(s);c.move_to(-e[2]/2-e[0],size*.35);c.text_path(s)
    c.set_line_join(C.LINE_JOIN_ROUND);c.set_source_rgba(*rgb(ocol),a*.92);c.set_line_width(size*out);c.stroke_preserve();c.set_source_rgba(*rgb(col),a);c.fill();c.restore()
def rr(c,x,y,ww,h,r):
    c.new_sub_path();c.arc(x+ww-r,y+r,r,-math.pi/2,0);c.arc(x+ww-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def shadow(c,fn,n=5,d=5):
    for i in range(n,0,-1): c.save();c.translate(0,d+i);c.set_source_rgba(0,0,0,.11);fn();c.set_line_width(i*4);c.stroke_preserve();c.fill();c.restore()
def pill(c,s,x,y,size,bg,fg='#ffffff',k=1,a=1):
    if k<.02: return
    c.save();c.translate(x,y);c.scale(k,k);font(c,size);e=c.text_extents(s);ww=e[4]+size*1.1;h=size*1.7;f=lambda:rr(c,-ww/2,-h/2,ww,h,size*.38)
    shadow(c,f);f();c.set_source_rgba(*rgb(bg),a);c.fill();c.move_to(-e[4]/2,size*.36);c.set_source_rgba(*rgb(fg),a);c.show_text(s);c.restore()
def flag(c,n,x,y,ww,k=1,rot=0):
    if k<.02: return
    s,fw,fh=SF[n];h=ww*.62;c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k);f=lambda:rr(c,-ww/2,-h/2,ww,h,12);shadow(c,f)
    f();c.save();c.clip();c.scale(ww/fw,h/fh);c.set_source_surface(s,-fw/2,-fh/2);c.paint();c.restore();f();c.set_source_rgb(1,1,1);c.set_line_width(6);c.stroke();c.restore()
def tag(c,l1,l2,x,y,k,rot,bg='#e0303a'):
    if k<.02: return
    c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k)
    def f(): c.move_to(-210,0);c.line_to(-140,-88);c.line_to(215,-88);c.line_to(215,88);c.line_to(-140,88);c.close_path()
    c.set_line_join(C.LINE_JOIN_ROUND);shadow(c,f);f();c.set_source_rgb(*rgb(bg));c.set_line_width(22);c.stroke_preserve();c.fill()
    c.arc(-150,0,15,0,7);c.set_source_rgb(1,1,1);c.fill();text(c,l1,40,-18 if l2 else 0,74 if len(l1)<6 else 52,out=0)
    if l2: text(c,l2,40,46,32,out=0)
    c.restore()
def arc(c,p,q,k,col='#ffffff',bend=.25,wd=9,head=True,dash=True,a=1):
    if k<=0: return
    p=np.array(p);q=np.array(q);d=q-p;m=(p+q)/2+np.array([d[1],-d[0]])*bend;u=np.linspace(0,cl(k),60)[:,None];pts=(1-u)**2*p+2*u*(1-u)*m+u*u*q
    for cc,ww in(((0,0,0,.45*a),wd+7),((*rgb(col),a),wd)):
        c.set_source_rgba(*cc);c.set_line_width(ww);c.set_line_cap(C.LINE_CAP_ROUND)
        if dash: c.set_dash([24,20])
        c.move_to(*pts[0]);[c.line_to(*z) for z in pts[1:]];c.stroke();c.set_dash([])
    if head:
        v=pts[-1]-pts[-4];v/=np.hypot(*v)+1e-6;n=np.array([-v[1],v[0]]);e=pts[-1]+v*16
        c.move_to(*e);c.line_to(*(e-v*44+n*25));c.line_to(*(e-v*44-n*25));c.close_path();c.set_source_rgba(*rgb(col),a);c.fill()
def dot(c,x,y,tm,col='#ffffff',r=13):
    u=(tm*1.1)%1;c.set_source_rgba(*rgb(col),.7*(1-u));c.set_line_width(5);c.arc(x,y,r+u*46,0,7);c.stroke();c.set_source_rgb(0,0,0);c.arc(x,y,r+5,0,7);c.fill();c.set_source_rgb(*rgb(col));c.arc(x,y,r,0,7);c.fill()
def cross(c,x,y,r,k):
    if k<=0: return
    c.set_line_cap(C.LINE_CAP_ROUND)
    for ww,col in((40,(1,1,1)),(26,(.9,.12,.16))):
        c.set_line_width(ww);c.set_source_rgb(*col);a=cl(k*2);b=cl(k*2-1)
        c.move_to(x-r,y-r);c.line_to(x-r+2*r*a,y-r+2*r*a);c.stroke()
        if b>0: c.move_to(x+r,y-r);c.line_to(x+r-2*r*b,y-r+2*r*b);c.stroke()
def swords(c,x,y,k):
    if k<.02: return
    c.save();c.translate(x,y);c.scale(k,k)
    for s in(-1,1):
        c.save();c.rotate(s*(.78+.25*(1-cl(k))));
        for pad,cols in((9,None),(0,1)):
            for (px,py,ww,h,col) in((-11,-165,22,235,'#e9eef5'),(-48,62,96,20,'#f2b632'),(-10,80,20,55,'#7a4a24')):
                rr(c,px-pad,py-pad,ww+2*pad,h+2*pad,9);c.set_source_rgb(*(rgb(col) if cols else (.05,.08,.12)));c.fill()
        c.restore()
    c.restore()
def person(c,x,y,r,k,col,s=None,fg='uk'):
    if k<.02: return
    c.save();c.translate(x,y);c.scale(k,k)
    def f(): c.arc(0,0,r,0,7)
    shadow(c,f);f();c.set_source_rgb(*rgb(col));c.fill_preserve();c.set_source_rgb(1,1,1);c.set_line_width(7);c.stroke()
    c.save();f();c.clip();c.set_source_rgba(1,1,1,.95);c.arc(0,-r*.2,r*.32,0,7);c.fill();c.save();c.translate(0,r*.85);c.scale(1,.95);c.arc(0,0,r*.62,0,7);c.restore();c.fill();c.restore();c.restore()
CH=[]   # caption chunks
for l in D['lines']:
    cur=[]
    for x in l['words']:
        cur.append(x)
        if len(cur)>=3 or x['w'][-1] in ',.?!' or sum(len(q['w']) for q in cur)>15: CH.append(cur);cur=[]
    if cur:
        if len(cur)==1 and len(cur[0]['w'])<5 and CH: CH[-1]=CH[-1]+cur
        else: CH.append(cur)
NOCAP=[False]
def caption(c,tm):
    if NOCAP[0]: return
    for i,ch in enumerate(CH):
        a=ch[0]['t0']-.04;b=CH[i+1][0]['t0']-.04 if i+1<len(CH) else ch[-1]['t1']+.5
        b=min(b,ch[-1]['t1']+.35)
        if a<=tm<b:
            size=74;font(c,size);ws=[x['w'] if x['w']=='U.S.' else x['w'].strip(',.') if x['w'][-1] in ',.' else x['w'] for x in ch];sp=22;wd=[c.text_extents(s)[4] for s in ws];tot=sum(wd)+sp*(len(ws)-1)
            if tot>900: size*=900/tot;font(c,size);wd=[c.text_extents(s)[4] for s in ws];tot=sum(wd)+sp*(len(ws)-1)
            k=.86+.14*back((tm-a)/.16);x=-tot/2;c.save();c.translate(W/2,1345);c.scale(k,k)
            for s,q,ww in zip(ws,ch,wd): text(c,s,x+ww/2,0,size,'#ffd23f' if q['t0']-.03<=tm<q['t1']+.02 else '#ffffff',out=.2);x+=ww+sp
            c.restore();return
pop=lambda tm,a,b=1e9,d=.42:back((tm-a)/d)*(1-sm(b-.18,b,tm)) if a<tm<b else 0

def surface(im):
    buf=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA);sf=C.ImageSurface.create_for_data(memoryview(buf).cast("B"),C.FORMAT_RGB24,W,H,W*4);c=C.Context(sf)
    g=C.LinearGradient(0,1150,0,H);g.add_color_stop_rgba(0,0,.03,.08,0);g.add_color_stop_rgba(1,0,.03,.08,.55);c.set_source(g);c.paint()
    return buf,sf,c
def calcard(c,x,y,mon,day,k=1,col='#e0303a',rot=0):
    if k<.02: return
    c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k);f=lambda:rr(c,-95,-110,190,220,24);shadow(c,f);f();c.set_source_rgb(1,1,1);c.fill()
    c.save();rr(c,-95,-110,190,70,24);c.clip();c.set_source_rgb(*rgb(col));c.paint();c.restore()
    text(c,mon,0,-75,44,'#ffffff',out=0);text(c,str(day),0,30,112,'#1a1f2b',out=0);c.restore()
def lab(c,S,tm,s,lo,la,size,a,b,col='#ffffff'):
    k=pop(tm,a,b)
    if k:
        x,y=S(lo,la);font(c,size);hw=c.text_extents(s)[2]/2+38
        if -120<x<W+120: text(c,s,min(max(x,hw),W-hw),y,size,col,k=k)
CLOUD=[None];OLD={}
def cloudtex():
    if CLOUD[0] is None:
        rs=np.random.RandomState(5);hh=H*2;n=np.zeros((hh//4,W//4),np.float32)
        for cell,amp in ((90,1.),(45,.5),(22,.25),(11,.12)):
            g=rs.rand(hh//4//cell+3,W//4//cell+3).astype(np.float32);n+=amp*cv2.resize(g,(W//4+3*cell,hh//4+3*cell),interpolation=cv2.INTER_CUBIC)[:hh//4,:W//4]
        n=cv2.GaussianBlur(n,(0,0),3);n=(n-n.min())/(n.max()-n.min());CLOUD[0]=cv2.resize(n,(W,hh),interpolation=cv2.INTER_CUBIC)
    return CLOUD[0]
def rblur(im,amt,cx=W/2,cy=H*.46,n=5):
    acc=im.astype(np.uint16)
    for i in range(1,n):
        M=cv2.getRotationMatrix2D((cx,cy),0,1+amt*i/(n-1));acc+=cv2.warpAffine(im,M,(W,H),borderMode=cv2.BORDER_REFLECT_101)
    return (acc//n).astype(np.uint8)
SEG=[]
def _kb(fn_,a_,q):
    NOCAP[0]=True
    try: b=fn_(q)
    finally: NOCAP[0]=False
    u=q-a_;sc=1+.055*u;dx=14*math.sin(u*.7);dy=-10*u
    M=cv2.getRotationMatrix2D((W/2,H*.45),.25*math.sin(u*.5),sc);M[0,2]+=dx;M[1,2]+=dy
    im=cv2.warpAffine(np.ascontiguousarray(b[...,:3]),M,(W,H),borderMode=cv2.BORDER_REFLECT_101)
    buf,sf,c=surface_plain(im);caption(c,q);sf.flush();return buf
def surface_plain(im):
    buf=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA);sf=C.ImageSurface.create_for_data(memoryview(buf).cast("B"),C.FORMAT_RGB24,W,H,W*4);return buf,sf,C.Context(sf)
def trx(frame,tm):
    for a_,b_,fn_ in SEG:
        if a_<=tm<b_: frame=lambda q,fn_=fn_,a_=a_,b_=b_,f0=frame:(_kb(fn_,a_,q) if a_<=q<b_ else f0(q));break
    act=[x for x in TR if x[0]-.02<=tm<x[0]+x[2]+.02]
    buf=frame(tm)
    if not act: return buf
    T,kind,d=act[0];u=cl((tm-T)/d);im=np.ascontiguousarray(buf[...,:3])
    if kind=='crash':
        im=rblur(im,.22*(1-u)**1.5);fl=(1-u)**3*.55;im=cv2.addWeighted(im,1-fl,np.full_like(im,255),fl,0)
    elif kind=='blur':
        im=rblur(im,.18*math.sin(math.pi*u))
    elif kind in ('wipe','diag'):
        if T not in OLD: OLD.clear();OLD[T]=np.ascontiguousarray(frame(T-1/30)[...,:3])
        old=OLD[T];e=u*u*(3-2*u);x=-60+(W+120)*e;yy,xx=np.mgrid[0:H:4,0:W:4]
        sl=.32 if kind=='diag' else 0.
        m=((xx-(x-sl*(yy-H/2)))<0).astype(np.uint8)*255;m=cv2.resize(m,(W,H),interpolation=cv2.INTER_NEAREST)
        out=old.copy();cv2.copyTo(im,m,out);im=out
        bb=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA);c=C.Context(C.ImageSurface.create_for_data(memoryview(bb).cast('B'),C.FORMAT_RGB24,W,H,W*4))
        x0=x-sl*(0-H/2);x1=x-sl*(H-H/2)
        for wd,a in ((60,.12),(30,.25),(12,1.)):
            c.set_source_rgba(1,1,1,a*(1 if u<.97 else 0));c.set_line_width(wd);c.move_to(x0,0);c.line_to(x1,H);c.stroke()
        return bb
    elif kind=='cloud':
        n=cloudtex();off=int((1-u)*(n.shape[0]-H));band=n[off:off+H]
        cy=H*(1.35-1.7*u);yy=(np.arange(H,dtype=np.float32)[:,None]-cy)/(H*.75);env=np.exp(-yy*yy)
        th=.64-.46*math.sin(math.pi*u)
        a=np.clip(np.clip((band-th)/.22,0,1)*env*1.3,0,1)
        sh=np.clip((band-th+.06)/.22,0,1)*env*.35
        a3=cv2.merge([a,a,a]);s3=cv2.merge([sh,sh,sh])
        f=im.astype(np.float32)*(1-s3*.6)
        im=(f*(1-a3)+a3*np.float32([248,248,250])).astype(np.uint8)
    return cv2.cvtColor(im,cv2.COLOR_BGR2BGRA)
def main(frame0):
    frame=lambda tm:trx(frame0,tm)
    import subprocess,json as _j;_j.dump(MOVES,open(f'v/{VID}_moves.json','w'))
    if sys.argv[1]=='snap':
        ts=[float(x) for x in sys.argv[2].split(',')];fr=[cv2.resize(frame(x)[...,:3],(432,768),interpolation=cv2.INTER_AREA) for x in ts]
        n=5;[fr.append(np.zeros_like(fr[0])) for _ in range(-len(fr)%n)];cv2.imwrite(sys.argv[3],np.vstack([np.hstack(fr[i:i+n]) for i in range(0,len(fr),n)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);out=sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','21','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','tmp_'+out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(memoryview(frame(i/FPS)))
        p.stdin.close();assert p.wait()==0
        import os;os.rename('tmp_'+out,out)

# ---- fx v2: stickers, bursts, movers, meters, weather
EMO={}
def emo(n):
    if n not in EMO: EMO[n]=C.ImageSurface.create_from_png(f'emo/{n}.png')
    return EMO[n]
def stk(c,n,x,y,size,k=1,rot=0,tm=0,bob=1,a=1):
    if k<.02 or a<.02: return
    s=emo(n);sc=size*1.2/256*k;wig=.35*(1-min(k,1))*math.sin(tm*25)
    c.save();c.translate(x,y+(7*math.sin(tm*2.6+x*.01) if bob else 0));c.rotate(rot+wig)
    c.save();c.translate(10*k,16*k);c.scale(sc,sc);c.set_source_rgba(0,0,0,.33*a);c.mask_surface(s,-128,-128);c.restore()
    c.scale(sc,sc);c.set_source_surface(s,-128,-128);c.paint_with_alpha(a);c.restore()
def burst(c,x,y,t0,tm,col='#ffd23f',n=12,R=150):
    u=tm-t0
    if not 0<u<.6: return
    e=1-(1-u/.6)**3;c.save()
    for i in range(n):
        an=i/n*6.283+t0;r=R*e;c.set_source_rgba(*rgb(col),1-u/.6);c.arc(x+math.cos(an)*r,y+math.sin(an)*r,9*(1-u/.6)+2,0,7);c.fill()
    c.set_source_rgba(1,1,1,.7*(1-u/.6));c.set_line_width(6);c.arc(x,y,R*.8*e,0,7);c.stroke();c.restore()
def ring(c,x,y,t0,tm,col='#ffffff',R=420,d=1.):
    u=(tm-t0)/d
    if not 0<u<1: return
    e=1-(1-u)**2;c.save();c.set_source_rgba(*rgb(col),.9*(1-u));c.set_line_width(26*(1-u)+3);c.arc(x,y,R*e,0,7);c.stroke();c.restore()
def bez(p,q,bend,t):
    mx,my_=(p[0]+q[0])/2,(p[1]+q[1])/2;dx,dy=q[0]-p[0],q[1]-p[1];cx,cy=mx-dy*bend,my_+dx*bend
    return ((1-t)**2*p[0]+2*(1-t)*t*cx+t*t*q[0],(1-t)**2*p[1]+2*(1-t)*t*cy+t*t*q[1])
def mover(c,p,q,tm,a,b,n=None,size=120,bend=.2,col='#ffffff',hold=1.5,lead=True):
    if tm<a or tm>b+hold: return
    k=sm(a,b,tm);fade=1-sm(b+hold-.3,b+hold,tm);c.save();c.set_dash([18,14]);c.set_line_width(7);c.set_line_cap(C.LINE_CAP_ROUND);c.set_source_rgba(*rgb(col),.9*fade)
    pts=[bez(p,q,bend,i/40*k) for i in range(41)];c.move_to(*pts[0]);[c.line_to(*z) for z in pts[1:]];c.stroke();c.restore()
    if n:
        x,y=bez(p,q,bend,k);x2,y2=bez(p,q,bend,min(1,k+.02));stk(c,n,x,y,size,fade,0,tm,0)
def meter(c,x,y,big,small,frac,k=1,col='#ffd23f',wd=330):
    if k<.02: return
    c.save();c.translate(x,y);c.scale(k,k);f=lambda:rr(c,-wd/2,-95,wd,190,26);shadow(c,f);f();c.set_source_rgba(.05,.08,.13,.86);c.fill()
    f();c.set_source_rgba(1,1,1,.25);c.set_line_width(3);c.stroke()
    text(c,big,0,-28,78,col,out=.1);text(c,small,0,30,30,'#cfd8e3',out=0)
    rr(c,-wd/2+28,58,wd-56,16,8);c.set_source_rgba(1,1,1,.18);c.fill()
    if frac>0: rr(c,-wd/2+28,58,max(16,(wd-56)*min(1,frac)),16,8);c.set_source_rgb(*rgb(col));c.fill()
    c.restore()
def snow(c,tm,a=1,n=160,speed=520,size=1.):
    if a<.02: return
    import random;R=random.Random(7);c.save()
    for i in range(n):
        x0=R.random()*W;y0=R.random()*H;z=.4+R.random();x=(x0+tm*90*z+40*math.sin(tm*1.3+i))%W;y=(y0+tm*speed*z)%H
        c.set_source_rgba(1,1,1,a*(.35+.5*z));c.arc(x,y,(3+5*z)*size,0,7);c.fill()
    c.restore()
def heat(im,a):
    if a<.02: return im
    ov=np.zeros_like(im);ov[:]=(20,90,255);return cv2.addWeighted(im,1-.28*a,ov,.28*a,0)
def darken(im,a):
    return im if a<.02 else cv2.convertScaleAbs(im,alpha=1-.45*a)
def slab(c,S,tm,s,lo,la,size,a,b,col='#ffffff',rot=-.06,sub=None):
    k=pop(tm,a,b)
    if not k: return
    x,y=S(lo,la);c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k)
    for j,(t_,sz) in enumerate([(s,size)]+([(sub,size*.62)] if sub else [])):
        c.select_font_face('DejaVu Serif',C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD);c.set_font_size(sz);e=c.text_extents(t_)
        c.move_to(-e[4]/2,j*size*.95);c.text_path(t_);c.set_source_rgba(0,0,0,.55);c.set_line_width(sz*.14);c.stroke_preserve();c.set_source_rgb(*rgb(col));c.fill()
    c.restore()
def pulse(c,x,y,tm,col='#ffd23f',r=16):
    g=.5+.5*math.sin(tm*6);c.save();c.set_source_rgba(*rgb(col),.35*g);c.arc(x,y,r*2.6,0,7);c.fill();c.set_source_rgb(*rgb(col));c.arc(x,y,r,0,7);c.fill()
    c.set_source_rgb(1,1,1);c.set_line_width(5);c.arc(x,y,r,0,7);c.stroke();c.restore()

# ---- photo cards & cutouts (Wikimedia images)
IMG={}
def imgs(n):
    if n not in IMG:
        from PIL import Image as _I;im=_I.open(f'img/{n}.png').convert('RGBA');a=np.array(im);a=a[...,[2,1,0,3]].copy()
        a[...,:3]=(a[...,:3].astype(np.uint16)*a[...,3:4]//255).astype(np.uint8);IMG[n]=(C.ImageSurface.create_for_data(memoryview(a).cast('B'),C.FORMAT_ARGB32,im.width,im.height,im.width*4),im.width,im.height,a)
    return IMG[n]
def card(c,n,x,y,wd,k=1,rot=0,cap=None,frame=True,tm=0,drift=0.):
    if k<.02: return
    s,iw,ih,_=imgs(n);sc=wd/iw*(1+drift);h=ih*wd/iw
    c.save();c.translate(x,y);c.rotate(rot+.25*(1-min(k,1))*math.sin(tm*20));c.scale(k,k)
    if frame:
        pad=18;f=lambda:rr(c,-wd/2-pad,-h/2-pad,wd+2*pad,h+2*pad+(60 if cap else 0),10);shadow(c,f,6,8);f();c.set_source_rgb(.97,.95,.9);c.fill()
        c.save();c.rectangle(-wd/2,-h/2,wd,h);c.clip();c.scale(sc,sc);c.set_source_surface(s,-iw/2,-ih/2);c.paint();c.restore()
        if cap: text(c,cap,0,h/2+pad+22,34,'#2a2a2a',out=0)
    else:
        c.save();c.translate(10,18);c.scale(sc,sc);c.set_source_rgba(0,0,0,.35);c.mask_surface(s,-iw/2,-ih/2);c.restore()
        c.scale(sc,sc);c.set_source_surface(s,-iw/2,-ih/2);c.paint()
    c.restore()
def slidein(tm,a,b,frm=-1,d=.55):
    # returns (offset fraction, alpha) for a cutout sliding in from side frm (-1 left, 1 right)
    if tm<a or tm>b: return None
    u=cl((tm-a)/d);e=1-(1-u)**3;o=1-sm(b-.3,b,tm)
    return (frm*(1-e)*1.0, o)
# ---- giant place names embedded in the terrain (warped with the camera)
_TT={}
def ttext(im,Hm,s,lo,la,wdeg,a=1.,col='#ffffff',rot=0.):
    if a<.02: return im
    key=(s,col)
    if key not in _TT:
        sz=220;sf=C.ImageSurface(C.FORMAT_ARGB32,10,10);c=C.Context(sf);font(c,sz);e=c.text_extents(s);tw,th=int(e[4]+60),int(sz*1.4)
        sf=C.ImageSurface(C.FORMAT_ARGB32,tw,th);c=C.Context(sf);font(c,sz);c.move_to(30,sz*1.05);c.text_path(s)
        c.set_source_rgba(0,0,0,.35);c.set_line_width(18);c.set_line_join(C.LINE_JOIN_ROUND);c.stroke_preserve();c.set_source_rgba(*rgb(col),.92);c.fill()
        arr=np.frombuffer(sf.get_data(),np.uint8).reshape(th,tw,4).copy();_TT[key]=arr
    t=_TT[key];th,tw=t.shape[:2];hdeg=wdeg*th/tw
    x0=lo-wdeg/2;x1=lo+wdeg/2;y_c=my(la);yh=hdeg*.8
    q=prj(Hm,[(x0,y_c+yh/2),(x1,y_c+yh/2),(x1,y_c-yh/2),(x0,y_c-yh/2)]).astype(np.float32)
    if HZ[0]>-H and (q[:,1]<HZ[0]+5).any(): return im
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(tw,0),(tw,th),(0,th)]),q)
    lay=cv2.warpPerspective(t,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    al=lay[...,3:4].astype(np.float32)/255*a;col_=lay[...,:3].astype(np.float32)
    rgbm=np.where(al>0,col_/np.maximum(al/a,1e-3),0) if False else col_
    return (im*(1-al)+rgbm*(al>0)*1.0*al/np.maximum(al,1e-6)*al+0).astype(np.uint8) if False else np.clip(im*(1-al)+col_,0,255).astype(np.uint8)
