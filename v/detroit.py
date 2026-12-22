import os,sys;os.environ['VID']='detroit';os.environ['MAPPRE']='am_';os.environ['MAPL0']='-240';sys.path.insert(0,'.')
from engine import *
import scenes as SC
from shapely.geometry import Polygon
us=ctry('United States of America');reg('us',[r for r in us if -126<np.mean(np.array(r)[:,0])<-60 and np.mean(np.array(r)[:,1])<50])
reg('ca',[r for r in ctry('Canada') if np.mean(np.array(r)[:,1])<62])
for n,k,a in (('Ontario','on','Canada'),('Michigan','mi','United States of America'),('Ohio','oh','United States of America'),
              ('Illinois','il','United States of America'),('Minnesota','mn','United States of America')): reg(k,state(n,a))
t=lambda k,i=0:T[k][i]
HAS=lambda n:os.path.exists(f'img/{n}.png')
DET=(-83.05,42.33); WIN=(-83.02,42.30); MID=(-82.683,41.682); CHI=(-87.63,41.88); PEL=(-82.51,41.91); TOR=(-79.38,43.65); MSP=(-93.27,44.98)
RIVER=[(-82.93,42.35),(-82.97,42.34),(-83.02,42.325),(-83.06,42.315),(-83.09,42.295),(-83.11,42.265),(-83.13,42.21),(-83.14,42.13),(-83.15,42.05)]
# ---------------- keywords
K_N=w('s2','north')-.15; K_ST=t('s3')-.05; K_WIN=w('s3','windsor')-.15; K_SO=t('s4')-.05; K_WHY=t('s5')-.05
K_RIV=w('s7','river')-.2; K_BEND=w('s8','bends')-.15; K_SD=w('s9','south')-.15; K_SONG=t('s10')-.05; K_WEIRD=t('s12')-.05
K_MID=w('s14','middle')-.15; K_CHI=w('s15','chicago')-.2; K_PEL=t('s16')-.05; K_ROME=w('s16','rome')-.15; K_TOR=t('s17')-.05; K_END=t('s19')-.05
shots([(0,-83.4,42.6,60,-2,14),
 (w('s0','south')-.15,-83.1,42.35,95,2,16),
 (w('s0','canada')-.15,-82.6,42.2,70,0,16),
 (t('s2')-.05,-92,50,9,0,14,'blur'),
 (K_N,-94,54,8,2,12),
 (K_SO,-83.04,42.31,380,0,16,'crash'),
 (K_WHY,-83.06,42.24,300,-2,16),
 (K_RIV,-83.07,42.2,280,2,16),
 (K_BEND,-83.04,42.3,360,0,16),
 (K_SD,-83.0,42.29,400,-2,16),
 (K_WEIRD,-82.9,42.0,60,0,16,'blur'),
 (w('s13','windsor')-.15,-83.0,42.3,110,2,16),
 (w('s14','island')-.15,-82.75,41.75,160,0,16,'crash'),
 (K_MID+.4,-82.68,41.69,320,-2,18),
 (t('s15')-.05,-85.2,41.85,32,0,14),
 (K_CHI,-85.3,41.9,30,2,14),
 (K_TOR,-86,44.2,20,0,14,'cloud'),
 (w('s18','minneapolis')-.15,-86.5,44.3,18,-2,14),
 (K_END,-83.2,42.3,160,0,16,'cloud'),
 (w('s19','remember')-.15,-83.04,42.3,340,2,16)])
from shapely.geometry import box as _bx
_g=Polygon(np.array(max(state('Ontario','Canada'),key=len))[:,:2]).buffer(0).intersection(_bx(-83.6,41.6,-74,46.2))
ON=SC.landcut('Ontario_s',[max(_g.geoms,key=lambda q:q.area)] if _g.geom_type!='Polygon' else [_g],700)
ITC=SC.landcut('Italy',SC.region(countries=['Italy'],main=True),700)
def _photo(tm):
    if HAS('detwind'): return SC.photo_scene(tm,K_ST,'detwind',zoom=(1.05,1.22),pan=(-60,0),label='Detroit  |  Windsor',sub='across the Detroit River',dur=2.6)
    b=SC.blueprint(tm-K_ST);buf,sf,c=SC._surf(b);k=SC.enter(tm,K_ST)
    stk(c,'compass',W/2,H*.4,380,min(k,1.05),.03*math.sin(tm*2),tm);text(c,'downtown Detroit',W/2,280,80,'#ffd23f',k=k);sf.flush();return buf
def _song(tm):
    b=SC.darkbg(tm,(30,14,40));buf,sf,c=SC._surf(b);k=SC.enter(tm,K_SONG);u=tm-K_SONG
    stk(c,'guitar',W/2,H*.46,400,min(k,1.05),.06*math.sin(u*3),tm)
    k2=pop(tm,w('s10','south')-.1)
    if k2: pill(c,'"south Detroit"',W/2,480,70,'#ffffff','#111111',k=k2)
    k3=pop(tm,w('s11','canada')-.15)
    if k3:
        c.save();c.translate(W/2,H*.46+300);c.rotate(-.1);pill(c,'= CANADA',0,0,96,'#e23b3b',k=k3);c.restore();burst(c,W/2,H*.46+300,w('s11','canada')-.15,tm)
    k4=pop(tm,w('s11','admitted')-.1)
    if k4: text(c,'the singer found out later',W/2,600,58,'#cfc6ff',k=k4)
    sf.flush();return buf
def _rome(tm):
    def L(q):
        b=SC.blueprint(q-K_PEL);b=SC.blit(b,ON,W*.27,H*.42,420/max(ON.shape[:2]),1.)
        buf,sf,c=SC._surf(b);text(c,'POINT PELEE',W*.27,H*.42-270,58,'#ff8a8a');text(c,'41.9°N',W*.27,H*.42+240,78,'#ffffff');sf.flush();return buf
    def R(q):
        b=SC.darkbg(q,(12,22,40));b=SC.blit(b,ITC,W*.75,H*.42,420/max(ITC.shape[:2]),1.)
        buf,sf,c=SC._surf(b);text(c,'ROME',W*.75,H*.42-270,58,'#9fe3a0');text(c,'41.9°N',W*.75,H*.42+240,78,'#ffffff');sf.flush();return buf
    return SC.slash_split(tm,K_PEL,L,R,K_ROME)
SEG[:]=[(K_ST,K_SO,_photo),(K_SONG,K_WEIRD,_song),(K_PEL,K_TOR,_rome)]
for a_,kind in ((K_ST,'diag'),(K_SONG,'crash'),(K_PEL,'wipe')):
    TR[:]=[r for r in TR if abs(r[0]-a_)>.6];TR.append((a_,kind,{'crash':.42,'cloud':1.0,'blur':.45}.get(kind,.8)))
TR.sort()
def frame(tm):
    Hm,z=homog(tm);im=base(Hm,z);S=lambda lo,la:tuple(prj(Hm,[LL(lo,la)])[0])
    caA=max(win(tm,w('s0','canada')-.1,K_ST,.3,.3),win(tm,K_END,DUR+9,.4,.3))
    im=fill(im,Hm,z,'on','#e23b3b',.8*caA)
    im=fill(im,Hm,z,'ca','#e23b3b',.75*win(tm,K_N,K_ST,.3,.3))
    im=fill(im,Hm,z,'us','#2d7ff0',.65*win(tm,K_N,K_ST,.3,.3))
    onA=max(win(tm,K_SO,K_SONG,.25,.3),win(tm,w('s13','windsor')-.1,K_PEL,.3,.3))
    im=fill(im,Hm,z,'on','#e23b3b',.45*onA)
    im=fill(im,Hm,z,'il','#2d7ff0',.45*win(tm,K_CHI,K_PEL,.3,.3))
    im=fill(im,Hm,z,'mn','#2d7ff0',.55*win(tm,w('s18','minneapolis')-.1,K_END,.3,.3))
    im=fill(im,Hm,z,'on','#e23b3b',.55*win(tm,K_TOR,K_END,.3,.3))
    im=ttext(im,Hm,'CANADA',-96,56,14,.85*win(tm,K_N+.1,K_ST,.3,.3));im=ttext(im,Hm,'USA',-98,39,10,.85*win(tm,K_N+.2,K_ST,.3,.3))
    
    im=ttext(im,Hm,'LAKE ERIE',-82.0,41.9,.9,.8*win(tm,w('s14','lake')-.1,K_PEL,.3,.3),'#bfe3ff')
    im=darken(im,.7*win(tm,K_WEIRD,w('s13','canada'),.2,.3))
    buf,sf,c=surface(im);ok=lambda p:-200<p[0]<W+200 and -200<p[1]<H+200
    # s0-s1 hook: look south from Detroit
    if tm<K_ST:
        d=S(*DET)
        if ok(d): dot(c,d[0],d[1],tm,'#ffffff');stk(c,'pin',d[0],d[1]-70,120,pop(tm,.3,t('s2')),0,tm)
        a=w('s0','south')-.05
        if a<tm<t('s2'):
            q=(d[0],d[1]+330);arc(c,d,q,sm(a,a+.5,tm),'#ffd23f',0,12,True,False)
        k=pop(tm,w('s0','canada')-.1,t('s2'))
        if k: text(c,'CANADA?',W/2,300,120,'#ff6b6b',k=k)
        k=pop(tm,t('s1')-.05,t('s2'))
        if k: pill(c,'sounds backwards…',W/2,450,52,'#ffffff','#111111',k=k);stk(c,'think',W/2+330,560,150,k,.1,tm)
        k=pop(tm,K_N,K_ST)
        if k: pill(c,'Canada = up north',W/2,280,58,'#e23b3b',k=k);stk(c,'flake',W/2+330,180,140,k,.1,tm)
    # s4 directly south
    if K_SO<tm<K_WHY:
        d=S(*DET);wn=(d[0],d[1]+300);arc(c,d,wn,sm(K_SO+.2,K_SO+.7,tm),'#ffd23f',0,14,True,False);dot(c,d[0],d[1],tm,'#ffffff');pill(c,'Detroit',d[0],d[1]-70,44,'#2d7ff0',k=pop(tm,K_SO+.1,K_WHY));pill(c,'Windsor, Canada',wn[0],wn[1]+70,44,'#e23b3b',k=pop(tm,K_SO+.6,K_WHY))
        k=pop(tm,w('s4','south')-.1,K_WHY)
        if k: text(c,'SOUTH',W/2,290,130,'#ffd23f',k=k);stk(c,'compass',W/2+340,200,170,k,.05*math.sin(tm*3),tm)
    # s5-s8 border follows the river
    if K_WHY<tm<K_SONG:
        P=[S(*p) for p in RIVER];a=w('s7','follows')-.1;u=sm(a,a+1.4,tm)
        if u>0:
            n=max(2,int(2+u*(len(P)-2)));c.set_line_cap(C.LINE_CAP_ROUND)
            for wd,col in ((18,(0,0,0,.5)),(10,(1,1,1,1))):
                c.set_source_rgba(*col);c.set_line_width(wd);c.set_dash([26,16]);c.move_to(*P[0]);[c.line_to(*p) for p in P[1:n]];c.stroke()
            c.set_dash([])
        dp=S(*DET);wp=S(-82.98,42.27);pill(c,'DETROIT (USA)',dp[0]-120,dp[1]-60,40,'#2d7ff0',k=pop(tm,K_WHY,K_SONG));pill(c,'WINDSOR (CANADA)',wp[0]+60,wp[1]+80,40,'#e23b3b',k=pop(tm,K_WHY+.15,K_SONG))
        k=pop(tm,w('s6','straight')-.1,K_RIV)
        if k: pill(c,'not a straight line',W/2,290,54,'#101b2c',k=k)
        k=pop(tm,K_RIV,K_SONG)
        if k: pill(c,'border = Detroit River',W/2,290,56,'#2d7ff0',k=k)
        k=pop(tm,w('s8','north')-.1,K_SONG)
        if k: pill(c,'Detroit: NORTH bank',W/2,400,48,'#2d7ff0',k=k)
        k=pop(tm,w('s8','canada')-.1,K_SONG)
        if k: pill(c,'Canada: SOUTH bank',W/2,500,48,'#e23b3b',k=k)
        k=pop(tm,K_SD,K_SONG)
        if k:
            p=S(*WIN);c.save();c.translate(p[0],p[1]-40);c.rotate(-.12);pill(c,'"SOUTH DETROIT"',0,0,70,'#ffd23f','#111111',k=k);c.restore()
    # s12-s14 weirder + Middle Island
    k=pop(tm,K_WEIRD,w('s13','canada'))
    if k: text(c,'IT GETS WEIRDER',W/2,H*.42,100,'#ffd23f',k=k);stk(c,'eyebrow',W/2,H*.42-190,170,k,0,tm)
    if w('s13','canada')-.1<tm<K_PEL:
        k=pop(tm,w('s13','southernmost')-.1,K_MID)
        if k: pill(c,"Canada's southernmost point?",W/2,290,48,'#e23b3b',k=k)
        p=S(*MID)
        if tm>K_MID-.2 and ok(p):
            stk(c,'pin',p[0],p[1]-70,130,pop(tm,K_MID-.2,K_PEL),0,tm);ring(c,p[0],p[1],K_MID,tm,'#ffffff',260,1.)
            k=pop(tm,K_MID,t('s15'))
            if k: text(c,'MIDDLE ISLAND',W/2,290,96,'#ffffff',k=k)
            if HAS('middleisl'): card(c,'middleisl',W*.70,H*.47,380,pop(tm,K_MID+.3,t('s15')),-.05,tm=tm)
        if tm>t('s15')-.1:
            y=S(-95,41.682)[1];x0=S(-95,41.682)[0];x1=S(-80,41.682)[0];u=sm(t('s15'),t('s15')+.9,tm)
            c.set_source_rgba(1,.82,.25,1);c.set_line_width(7);c.set_dash([22,14]);c.move_to(S(*MID)[0],y);c.line_to(S(*MID)[0]+(x0-S(*MID)[0])*u,y);c.stroke();c.set_dash([])
            ch=S(*CHI);dot(c,ch[0],ch[1],tm,'#8fc0ff');pill(c,'Chicago',ch[0],ch[1]-70,40,'#101b2c',k=pop(tm,K_CHI-.1,K_PEL))
            k=pop(tm,K_CHI,K_PEL)
            if k: pill(c,'farther south than Chicago',W/2,290,52,'#e23b3b',k=k)
    # s17-s18 Toronto vs Minneapolis
    if K_TOR<tm<K_END:
        for (lo,la),nm,col,a in ((TOR,'Toronto 43.7°N','#ff8a8a',K_TOR+.1),(MSP,'Minneapolis 45.0°N','#8fc0ff',w('s18','minneapolis')-.1)):
            p=S(lo,la)
            if tm>a:
                u=sm(a,a+.6,tm);c.set_source_rgba(*rgb(col),.9);c.set_line_width(5);c.set_dash([18,12]);c.move_to(p[0]-600*u,p[1]);c.line_to(p[0]+600*u,p[1]);c.stroke();c.set_dash([])
                dot(c,p[0],p[1],tm,col);pill(c,nm,p[0],p[1]+(70 if 'Toronto' in nm else -70),40,'#101b2c',col,k=pop(tm,a,K_END))
        k=pop(tm,w('s18','south')-.1,K_END)
        if k: pill(c,'Toronto is farther SOUTH',W/2,290,54,'#e23b3b',k=k)
    # outro
    if tm>K_END:
        d=S(*DET);wn=S(*WIN)
        k=pop(tm,w('s19','frozen')-.1,w('s19','remember'))
        if k: pill(c,'"the frozen north"',W/2,290,58,'#ffffff','#111111',k=k);stk(c,'flake',W/2+330,180,140,k,.1,tm)
        a=w('s19','south')-.15
        wn=(d[0],d[1]+300)
        if tm>w('s19','remember')-.1: arc(c,d,wn,sm(w('s19','remember'),w('s19','remember')+.6,tm),'#ffd23f',0,14,True,False)
        k=pop(tm,a)
        if k: text(c,"IT'S SOUTH.",W/2,300,120,'#ffd23f',k=k);stk(c,'compass',W/2+330,180,160,k,0,tm)
    caption(c,tm);sf.flush();return buf
if __name__=='__main__': main(frame)
