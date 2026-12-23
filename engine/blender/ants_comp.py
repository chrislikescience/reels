# composite RGBA Blender frames over painted backgrounds + 2D overlays -> ants_v.mp4
import cv2,numpy as np,json,cairocffi as cairo,subprocess,math,sys,glob,random,os
W,H=1080,1920;FPS=30
D=json.load(open('lines.json'));END=D['dur'];N=int(round(END*FPS))+1
BGK=sorted((int(k),v) for k,v in json.load(open('bg.json')).items())
def bgkind(f): k='warm'
for _ in[0]: pass
def kind_at(f):
    k='warm'
    for fr,v in BGK:
        if fr<=f: k=v
    return k
rng=np.random.default_rng(4)
def grad(top,bot):
    t=np.linspace(0,1,H)[:,None,None];a=np.array(top,np.float32)[None,None];b=np.array(bot,np.float32)[None,None]
    return np.repeat((a*(1-t)+b*t),W,1)
def bokeh(img,cols,n,rmin,rmax,alpha):
    sm=np.zeros((H//4,W//4,3),np.float32)
    for i in range(n):
        c=cols[i%len(cols)];x=rng.integers(0,W//4);y=rng.integers(0,H//4);r=int(rng.integers(rmin,rmax)//4)
        cv2.circle(sm,(int(x),int(y)),max(2,r),c,-1,cv2.LINE_AA)
    sm=cv2.GaussianBlur(sm,(0,0),3);big=cv2.resize(sm,(W,H),interpolation=cv2.INTER_LINEAR)
    return np.clip(img+big*alpha,0,255)
def vign(img,k=.55):
    y,x=np.mgrid[0:H,0:W];d=np.sqrt(((x-W/2)/(W*.75))**2+((y-H/2)/(H*.7))**2);return img*(1-k*np.clip(d,0,1)[...,None]**2)
# BGR colors
B={}
B['warm']=vign(bokeh(grad((60,95,70),(40,90,140)),[(120,200,230),(90,170,140),(60,140,200),(150,220,240)],60,40,160,.35))
x=grad((70,30,8),(30,12,4));x=vign(x,.6)
for gx in range(0,W,60): x[:,gx:gx+1]=x[:,gx:gx+1]*.7+np.array([140,90,40])*.3
for gy in range(0,H,60): x[gy:gy+1]=x[gy:gy+1]*.7+np.array([140,90,40])*.3
B['xray']=x
B['lab']=vign(grad((246,242,238),(220,214,208)),.25)
B['dry']=vign(grad((200,235,255),(120,190,245)),.3)
B['none']=vign(grad((22,32,48),(14,20,32)),.4)
B={k:np.clip(v,0,255).astype(np.uint8) for k,v in B.items()}
# ---------- overlay events
def wt(sid,word,k=0):
    for L in D['lines']:
        if L['id']==sid:
            h=[w for w in L['words'] if w['w'].lower().strip(".,?!'").startswith(word.lower())];return h[k]['t0']
def nxt(sid):
    for i,L in enumerate(D['lines']):
        if L['id']==sid: return D['lines'][i+1]['t0'] if i+1<len(D['lines']) else END
E_=[]
def pill(t0,t1,txt,x,y,col=(1,1,1),bg=(.07,.09,.16),size=46): E_.append(('pill',t0,t1,txt,x,y,col,bg,size))
def cross(t0,t1,x,y,r=150): E_.append(('x',t0,t1,x,y,r))
def stamp(t0,t1,txt,x,y): E_.append(('stamp',t0,t1,txt,x,y))
def meter(t0,t1,txt,x,y,v0,v1,ta,tb,col): E_.append(('meter',t0,t1,txt,x,y,v0,v1,ta,tb,col))
G=(.35,.85,.45);R=(.95,.3,.25);Y=(1,.8,.2)
pill(wt('s0','one'),nxt('s0'),'1 GRAIN',.5,.30)
cross(wt('s1','swallowed'),nxt('s1'),.5,.47)
pill(wt('s2','only'),nxt('s2'),'LIQUID \u2713',.32,.30,col=G); pill(wt('s2','only')+.25,nxt('s2'),'SOLID \u2717',.68,.30,col=R)
pill(wt('s3','filter'),nxt('s3'),'FILTER',.5,.30)
pill(wt('s4','syrup'),nxt('s4'),'SYRUP',.5,.30,col=Y)
pill(wt('s6','second'),nxt('s6'),'2 STOMACHS',.5,.27); pill(wt('s6','crop'),nxt('s6'),'CROP',.5,.35,col=Y)
pill(wt('s7','shared'),nxt('s7'),'SHARED STOMACH',.5,.30,col=Y)
pill(wt('s8','home'),wt('s8','pass'),'HOME',.5,.30)
pill(wt('s9','need'),nxt('s9'),'SUGAR = FUEL',.5,.30,col=Y)
pill(wt('s10','lab'),nxt('s10'),'EXPERIMENT',.5,.17)
pill(wt('s10','cut'),nxt('s10'),'NO SUGAR',.28,.66,col=R); pill(wt('s10','cut')+.2,nxt('s10'),'SUGAR',.72,.66,col=G)
meter(wt('s10','got'),nxt('s10'),'ACTIVITY',.5,.25,.9,.25,wt('s10','lazier'),wt('s10','lazier')+.8,G)
meter(wt('s10','less'),nxt('s10'),'AGGRESSION',.5,.31,.9,.2,wt('s10','less'),wt('s10','less')+.8,R)
stamp(wt('s11','catch'),nxt('s11'),'THE CATCH',.5,.32)
cross(wt('s12','build'),nxt('s12'),.5,.45,110); pill(wt('s12','baby'),nxt('s12'),'BABY ANTS',.5,.28)
pill(wt('s13','protein'),nxt('s13')+.3,'PROTEIN',.5,.28,col=G)
pill(wt('s14','digest'),nxt('s14'),'DIGESTED FOR THEM',.5,.28,col=Y)
pill(wt('s15','honeypot'),nxt('s15'),'HONEYPOT ANTS',.5,.62,col=Y)
pill(wt('s16','nectar'),wt('s16','grape'),'NECTAR',.5,.66,col=Y); pill(wt('s16','grape'),nxt('s16'),'GRAPE-SIZED',.5,.66,col=(.8,.6,1))
pill(wt('s17','runs'),wt('s17','colony'),'NO FOOD',.5,.30,col=R)
pill(wt('s17','colony'),nxt('s17'),'LIVING PANTRY',.5,.30,col=Y)
# captions: chunks of <=3 words, break after punctuation
CH=[]
for L in D['lines']:
    cur=[]
    for w in L['words']:
        cur.append(w)
        if len(cur)>=3 or w['w'][-1] in ',.?!' : CH.append(cur);cur=[]
    if cur: CH.append(cur)
CAP=[(c[0]['t0'],(CH[i+1][0]['t0'] if i+1<len(CH) else END),' '.join(w['w'] for w in c)) for i,c in enumerate(CH)]
from collections import namedtuple
TE=namedtuple('TE','x_bearing y_bearing width height xa ya')
def ext(cx,s): return TE(*cx.text_extents(s))
def ease(x): x=min(1,max(0,x));return 1-(1-x)**3
def rr(cx,x,y,w,h,r):
    cx.new_sub_path();cx.arc(x+w-r,y+r,r,-math.pi/2,0);cx.arc(x+w-r,y+h-r,r,0,math.pi/2);cx.arc(x+r,y+h-r,r,math.pi/2,math.pi);cx.arc(x+r,y+r,r,math.pi,1.5*math.pi);cx.close_path()
def text_c(cx,s,x,y,size,col,stroke=0):
    cx.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD);cx.set_font_size(size)
    e=ext(cx,s);px=x-e.width/2-e.x_bearing;py=y-e.height/2-e.y_bearing
    if stroke:
        cx.move_to(px,py);cx.text_path(s);cx.set_source_rgba(0,0,0,.85);cx.set_line_width(stroke);cx.set_line_join(cairo.LINE_JOIN_ROUND);cx.stroke()
    cx.move_to(px,py);cx.set_source_rgb(*col);cx.show_text(s);return e
def overlay(t):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);cx=cairo.Context(s)
    for e in E_:
        k,t0,t1=e[0],e[1],e[2]
        if not(t0<=t<t1): continue
        a=ease((t-t0)/.18);out=min(1,(t1-t)/.12)
        if k=='pill':
            _,_,_,txt,x,y,col,bg,size=e;sc=.6+.4*a+.08*math.sin(min(1,(t-t0)/.25)*math.pi)
            cx.save();cx.translate(x*W,y*H);cx.scale(sc,sc)
            cx.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD);cx.set_font_size(size);te=ext(cx,txt)
            w=te.width+64;h=size*1.7;rr(cx,-w/2,-h/2,w,h,h/2);cx.set_source_rgba(*bg,.88*out);cx.fill_preserve();cx.set_source_rgba(*col,out);cx.set_line_width(5);cx.stroke()
            text_c(cx,txt,0,0,size,col);cx.restore()
        elif k=='x':
            _,_,_,x,y,r=e;rr_=r*(.5+.5*a);cx.set_source_rgba(.95,.2,.2,.95*out);cx.set_line_width(26);cx.set_line_cap(cairo.LINE_CAP_ROUND)
            cx.move_to(x*W-rr_,y*H-rr_);cx.line_to(x*W+rr_,y*H+rr_);cx.move_to(x*W+rr_,y*H-rr_);cx.line_to(x*W-rr_,y*H+rr_);cx.stroke()
        elif k=='stamp':
            _,_,_,txt,x,y=e;sc=2.2-1.2*a;cx.save();cx.translate(x*W,y*H);cx.rotate(-.12);cx.scale(sc,sc)
            cx.set_font_size(84);cx.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD);te=ext(cx,txt)
            rr(cx,-te.width/2-30,-70,te.width+60,140,14);cx.set_source_rgba(.9,.15,.15,a*out);cx.set_line_width(10);cx.stroke()
            text_c(cx,txt,0,0,84,(.95,.2,.2));cx.restore()
        elif k=='meter':
            _,_,_,txt,x,y,v0,v1,ta,tb,col=e;v=v0+(v1-v0)*ease((t-ta)/max(.01,tb-ta))
            bw,bh=560,54;X0=x*W-bw/2;Y0=y*H-bh/2
            cx.set_source_rgba(.07,.09,.16,.85*a*out);rr(cx,X0-20,Y0-60,bw+40,bh+80,20);cx.fill()
            cx.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD);cx.set_font_size(34);cx.set_source_rgba(1,1,1,a*out);cx.move_to(X0,Y0-14);cx.show_text(txt)
            cx.move_to(X0+bw-90,Y0-14);cx.show_text(f'{int(v*100)}%')
            rr(cx,X0,Y0,bw,bh-14,14);cx.set_source_rgba(1,1,1,.15*a*out);cx.fill()
            c2=col if v>.5 else R;rr(cx,X0,Y0,max(28,bw*v),bh-14,14);cx.set_source_rgba(*c2,a*out);cx.fill()
    for t0,t1,txt in CAP:
        if t0<=t<t1:
            text_c(cx,txt,W/2,H*.78,54,(1,1,1),stroke=9);break
    s.flush();buf=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4).copy()
    return buf
fl=sorted(glob.glob('frames/f_*.png'))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','ants_v.mp4'],stdin=subprocess.PIPE)
only=[int(a) for a in sys.argv[1:]]
for f in (only or range(1,N+1)):
    fn=f'frames/f_{f:04d}.png' if not only else f'stills/s_{f:04d}.png'
    im=cv2.imread(fn,cv2.IMREAD_UNCHANGED)
    bg=B[kind_at(f)]
    if im is None: fr=bg.copy()
    else:
        im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC);al=im[...,3:4].astype(np.uint16)
        fr=((im[...,:3].astype(np.uint16)*al+bg.astype(np.uint16)*(255-al))//255).astype(np.uint8)
    ov=overlay((f-1)/FPS);oa=ov[...,3:4].astype(np.uint16)
    fr=((ov[...,:3].astype(np.uint16)*255+fr.astype(np.uint16)*(255-oa))//255).astype(np.uint8)  # premultiplied
    if only: cv2.imwrite(f'stills/c_{f:04d}.jpg',fr,[cv2.IMWRITE_JPEG_QUALITY,88])
    else: p.stdin.write(fr.tobytes())
p.stdin.close();p.wait()
