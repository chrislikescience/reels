import os,sys;os.environ['VID']='xmas';sys.path.insert(0,'.')
from engine import *
import scenes as SC
def shiftru(rs): return [np.array([[x+360 if x<-100 else x,y] for x,y,*_ in r]) for r in rs]
reg('ru',shiftru(ctry('Russia')))
for n,k in (('Italy','it'),('Spain','es'),('Portugal','pt'),('Poland','pl'),('France','fr'),('United Kingdom','uk')): reg(k,ctry(n))
t=lambda k,i=0:T[k][i]
def ease_(u): return u*u*(3-2*u)
# ---------------- camera (map home-base shots; many on a steep angle)
shots([(0,25,50,6.5,-4,20),
 (w('s0','christmas')-.2,8,48,11,3,22),
 (w('s0','25th')-.1,5,47,14,-2,26),
 (w('s0','russia')-.3,45,57,9,2,22),
 (w('s0','cute')-.2,40,56,11,-3,26,'blur'),
 (t('s2'),12.5,41.9,34,-8,22,'crash'),
 (w('s2','calendar')-.2,12.5,42,44,6,26),
 (t('s13'),12.45,41.95,40,0,22,'crash'),
 (w('s13','gregory'),10,44,14,-6,26),
 (w('s14','catholic')-.2,4,45,11,4,22),
 (t('s18'),-2.5,54,24,-5,26,'cloud'),
 (t('s22')-.05,60,58,5.5,-6,22,'crash'),
 (w('s22','time')-.1,60,54,8,6,26),
 (t('s25'),20,52,7,0,30,'cloud'),
 (w('s25','december')-.1,12,49,10,-4,26),
 (w('s25','russia')-.2,40,56,7.5,4,22),
 (w('s25','early'),32,54,6.5,0,26)])
# ---------------- breakaways
RU=SC.landcut('Russia_m',SC.region(countries=['Russia'],clip=(20,40,180,82)),900)
def year_at(q):
    a=w('s8','centuries')-.2;b=t('s10');u=cl((q-a)/(b-a));return int(-46+(1500+46)*u**1.6)
def orbit_phase(q):
    a=w('s8','centuries')-.2;base_=(q-t('s3'))*.55
    return base_+(max(0,q-a)**2)*2.2
def orbit_lab(c,tm):
    k=pop(tm,t('s3')-.1,w('s4','plot')-.05)
    if k: text(c,'365\u00bc days',W/2,230,100,'#ffd23f',k=k);stk(c,'check',W/2+330,1170,170,pop(tm,w('s3','perfect')-.1,t('s4')),.08,tm)
    k=pop(tm,w('s4','plot')-.1,t('s5')+.1)
    if k: text(c,'PLOT TWIST',W/2,230,100,'#ff6b6b',k=k);stk(c,'cross',W/2+330,1170,170,k,0,tm)
    k=pop(tm,t('s5')+.2,t('s8'))
    if k: text(c,'real year: 365.2422 days',W/2,1060,44,'#cfe3ff',k=k)
    k=pop(tm,w('s6','nothing')-.1,t('s7')+.1)
    if k: pill(c,'11 min = nothing?',W/2,230,48,'#101b2c',k=k)
    k=pop(tm,t('s7')-.05,t('s8')+.1)
    if k: stk(c,'think',W/2+320,1150,200,k,.06,tm)
    if tm>t('s10')-.05:
        text(c,'1500s',W/2,230,120,'#ffd23f',k=pop(tm,t('s10')-.05));return
    if tm>w('s8','centuries')-.2:
        y=year_at(tm);text(c,f'{abs(y)} {"BC" if y<0 else "AD"}',W/2,230,110,'#ffffff',k=pop(tm,w('s8','centuries')-.2))
        n=int(10*cl((tm-(w('s8','centuries')))/(t('s10')-w('s8','centuries'))))
        if n>0: text(c,f'{n} DAY{"S" if n>1 else ""} OFF',W/2,1080,80,'#ff6b6b')
def _orbit(tm):
    def lab(c,q):
        orbit_lab(c,q)
        k=pop(q,w('s5','eleven')-.1,w('s8','centuries'))
        if k: text(c,'\u221211 min',W/2,330,96,'#ff6b6b',k=k);stk(c,'stopwatch',W/2-330,1170,170,k,-.08,q)
    return SC.earth_scene(tm,t('s3')-.1,lab,spin=25+60*max(0,tm-w('s8','centuries'))**1.5)
def _vsL(tm):
    b=SC.blueprint(tm-K_VS);b=SC.blit(b,SC.landcut('Italy_m',SC.region(countries=['Italy'],main=True),700,flat='#ffc83a'),W*.32,H*.47,1.,1.)
    buf,sf,c=SC._surf(b);text(c,'CAESAR',W*.3,300,70,'#ffd23f');text(c,'365\u00bc days',W*.3,1110,64,'#ffffff');sf.flush();return buf
def _vsR(tm):
    b=SC.stars(tm);b=SC.blit(b,SC.globe(420,20+(tm-K_VS)*25,15),W*.72,H*.47,1.,1.,shadow=False)
    buf,sf,c=SC._surf(b);text(c,'REAL YEAR',W*.72,300,64,'#8fc0ff');text(c,'365.2422 days',W*.72,1110,58,'#ffffff');sf.flush();return buf
def _vs(tm): return SC.slash_split(tm,K_VS,_vsL,_vsR,w('s1','argument')-.1)
def _driftx(c,tm):
    k=pop(tm,w('s11','rounding')-.1,t('s12'))
    if k: pill(c,'not a rounding error',W/2,1150,46,'#101b2c',k=k)
    k=pop(tm,t('s12'),t('s13')+.2)
    if k: pill(c,'a whole vacation',W/2,1150,50,'#2bd4a4','#0a1420',k=k);stk(c,'beach',W/2,1560,280,k,0,tm)
def _drift(q):
    def dx(c,tm):
        n=int(round(10*cl((tm-K_DR-.3)/(t('s11')-K_DR-.3))));text(c,f'{n} DAYS OFF',W/2,250,110,'#ff6b6b') if n else None;text(c,'spring arrives',W/2,1060,46,'#cfe3ff',k=pop(tm,K_DR))
    buf=SC.board_card(q,K_DR,'MAR',lambda tm:21-int(round(10*cl((tm-K_DR-.3)/(t('s11')-K_DR-.3)))),'#2bd4a4','sun',dx)
    sf=C.ImageSurface.create_for_data(memoryview(buf).cast("B"),C.FORMAT_RGB24,W,H,W*4);c=C.Context(sf);_driftx(c,q);sf.flush();return buf
def _calx(c,tm):
    k=pop(tm,w('s15','15th')-.1,t('s18'))
    if k: text(c,'10 DAYS DELETED',W/2,290,78,'#ff6b6b',k=k)
    k=pop(tm,w('s16','bed')-.1,t('s17'));(stk(c,'bed',300,1580,230,k,-.06,tm),stk(c,'sleep',300,1460,140,k,0,tm)) if k else None
    k=pop(tm,w('s16','waking')-.1,t('s17'));stk(c,'scream',780,1560,220,k,.06,tm) if k else None
    k=pop(tm,t('s17'),t('s18'))
    if k: stk(c,'pumpkin',W/2,1560,260,k,0,tm);stk(c,'cross',W/2+170,1480,150,pop(tm,w('s17','halloween'),t('s18')),0,tm)
def _cal(tm): return SC.calendar_page(tm,t('s15')-.1,cross=range(5,15),cross_t=w('s15','followed')-.1,cross_dt=.11,extra=_calx)
def _hog(tm): return SC.photo_scene(tm,K_HOG,'hogarth',zoom=(1.05,1.25),pan=(-90,30),film=True,sepia=True,label='1752',sub='"Give us our eleven days"',dur=3.8)
def _rux(c,tm):
    k=pop(tm,w('s20','longer')-.3,t('s21')+.1)
    if k: stk(c,'stopwatch',W/2,1570,230,k,.1,tm)
def _ru(tm): return SC.spotlight(tm,K_RU,RU,'RUSSIA',None,col='#ff6b6b',size=880,extra=_rux)
def _tearx(c,tm):
    n=int(cl((tm-(w('s21','1918')+.4))/.22,0,13)) if tm>w('s21','1918')+.4 else 0
    if n: text(c,f'\u2212{n} DAYS',W/2,1210,96,'#ff6b6b')
def _tear(tm): return SC.spotlight(tm,K_RU,RU,'RUSSIA',lambda q:('1918' if q<w('s21','thirteen')-.3 else '\u2212'+str(int(round(13*sm(w('s21','thirteen')-.3,w('s21','thirteen')+.4,q))))+' DAYS'),col='#ff6b6b',size=880)
def _tun(tm): return SC.time_tunnel(tm,K_TU,['1918','1752','1582','46 BC'])
def _cat(tm): return SC.photo_scene(tm,K_CA,'cathedral',zoom=(1.12,1.35),pan=(90,20),label='Orthodox Church',sub='never switched',dur=3.8)
PU=None
def _spL(tm):
    b=SC.darkbg(tm,(40,14,34));b=SC.blit(b,RU,W*.25,H*.47,430/RU.shape[1],1.);buf,sf,c=SC._surf(b);calcard(c,W*.25,H*.25,'DEC',25,pop(tm,K_SP+.2),'#6a3fb5',-.05);text(c,'old calendar',W*.25,H*.25+170,44,'#e6d5ff',k=pop(tm,K_SP+.3));sf.flush();return buf
def _spR(tm):
    b=SC.blueprint(tm-K_SP);b=SC.blit(b,SC.landcut('WEurope2',SC.region(countries=['France','Germany','Spain','Italy','United Kingdom','Poland','Portugal','Belgium','Netherlands','Switzerland','Austria','Czechia','Denmark','Ireland'],clip=(-11,35,25,60),minarea=.3),700),W*.75,H*.48,470/700,1.);buf,sf,c=SC._surf(b);kk=pop(tm,w('s24','january')-.2);calcard(c,W*.75,H*.25,'JAN',7,kk,'#e0303a',.05);text(c,'our calendar',W*.75,H*.25+170,44,k=kk);sf.flush();return buf
def _split(tm): return SC.yellow_split(tm,K_SP,_spL,_spR)
K_VS=w('s1','calendar')-.15;K_DR=w('s10','drifted')-.15;K_CAL=t('s15')-.1;K_HOG=w('s19','1752')-.15;K_RU=w('s20','russia')-.1;K_TE=w('s21','1918')-.2
K_TU=t('s22')-.05;K_CA=w('s23','russian')-.1;K_SP=w('s24','old')-.15
SEG[:]=[(K_VS,t('s2'),_vs),(t('s3')-.1,K_DR,_orbit),(K_DR,t('s13'),_drift),(K_CAL,t('s18'),_cal),
 (K_HOG,K_RU,_hog),(K_RU,K_TE,_ru),(K_TE,K_TU,_tear),(K_CA,K_SP,_cat),(K_SP,t('s25'),_split)]
for a_,kind in ((K_VS,'cloud'),(t('s3')-.1,'blur'),(K_DR,'wipe'),(K_CAL,'crash'),(K_HOG,'diag'),(K_RU,'crash'),(K_TE,'wipe'),(K_CA,'cloud'),(K_SP,'diag'),(w('s23','twist')-.1,'blur')):
    TR[:]=[r for r in TR if abs(r[0]-a_)>.6];TR.append((a_,kind,{'crash':.42,'cloud':1.0,'blur':.45}.get(kind,.8)))
TR.sort()
# ---------------- map frame (home base) - always something moving
TREES=[(-3.5,40.2),(2.3,46.8),(10.4,51.2),(12.5,42.8),(-8,39.6),(19.2,52.1),(4.6,50.6),(14.5,47.6),(-2,53.5),(16,62),(25,64.5),(9,56)]
ROME=(12.45,41.9);CATH={'es':(-3.7,40.4),'pt':(-8.2,39.6),'fr':(2.3,46.6),'pl':(19.2,52),'it':(12.6,42.9)}
def frame(tm):
    Hm,z=homog(tm);im=base(Hm,z);S=lambda lo,la:prj(Hm,[LL(lo,la)])[0]
    ru=max(win(tm,0,t('s1'),.3,.3),win(tm,t('s25')-.3,DUR+9,.4,.3))
    ru=max(ru,win(tm,K_TU,K_CA,.2,.2))
    rf=sm(w('s0','russia')-.1,w('s0','russia')+.3,tm) if tm<t('s5') else 1
    im=fill(im,Hm,z,'ru','#e23b3b' if tm<t('s5') else '#9b5de5',.8*ru*rf)
    for i,(k_,p) in enumerate(CATH.items()):
        ta=w('s14','catholic')+.25*i;im=fill(im,Hm,z,k_,'#ffc83a',.85*win(tm,ta+.6,t('s15'),.25,.3))
    im=fill(im,Hm,z,'uk','#2d7ff0',.9*win(tm,t('s18')+.3,t('s19')+.3,.3,.3))
    im=ttext(im,Hm,'RUSSIA',88,62,46,.9*max(win(tm,w('s0','russia')-.1,t('s1'),.3,.3),win(tm,w('s25','russia')-.2,DUR+9,.3,.3)))
    im=ttext(im,Hm,'EUROPE',12,49.5,24,.85*win(tm,.3,w('s0','russia'),.4,.3))
    im=ttext(im,Hm,'ROME',12.5,41.6,4.2,.95*max(win(tm,t('s2')+.3,t('s3'),.3,.3),win(tm,t('s13')+.2,w('s13','gregory')+.4,.3,.3)),'#ffd23f')
    im=ttext(im,Hm,'TIME TRAVEL',62,52,44,.95*win(tm,w('s22','time'),K_CA,.3,.2),'#c9a7ff')
    im=ttext(im,Hm,'BRITAIN',-2,54.6,9,.9*win(tm,t('s18')+.2,t('s19')+.3,.3,.3))
    im=darken(im,.75*win(tm,w('s2','caesar')-.1,t('s3'),.3,.3))
    buf,sf,c=surface(im)
    def MS(n,lo,la,size,a,b,dx=0,dy=0,rot=0,bur=True):
        k=pop(tm,a,b)
        if k:
            x,y=S(lo,la)
            if not(-200<x<W+200 and -200<y<H+200): return
            stk(c,n,x+dx,y+dy,size,k,rot,tm)
            if bur: burst(c,x+dx,y+dy,a,tm)
    snow(c,tm,.55*max(win(tm,0,t('s1'),.3,.5),win(tm,t('s25')-.2,DUR+9,.5,.3)),110)
    for i,(lo,la) in enumerate(TREES):
        MS('tree',lo,la,95,w('s0','christmas')+.09*i,t('s1'),0,-30,0,i%3==0)
    k=pop(tm,w('s0','december')-.1,t('s1'))
    if k: x,y=S(6,47);calcard(c,x,y-150,'DEC',25,k*.9,'#2d7ff0',-.08)
    a=w('s0','russia')-.2
    if a<tm<t('s1'):
        u=ease_(cl((tm-a)/.7));p=S(6,47);q=S(52,58);x=p[0]+(q[0]-p[0])*u;y=p[1]-150+(q[1]-p[1])*u-260*math.sin(math.pi*u)
        calcard(c,x,y,'JAN' if u>.5 else 'DEC',7 if u>.5 else 25,1.,'#e0303a' if u>.5 else '#2d7ff0',.1*math.sin(u*6))
        if u>=1: burst(c,x,y,a+.7,tm,'#ff6b6b')
    k=pop(tm,w('s0','cute')-.1,t('s1'))
    if k: pill(c,'"Cute \u2014 but you\u2019re early"',W/2,300,50,'#ffffff','#111111',k=k);stk(c,'eyebrow',W/2+340,440,160,k,.1,tm)
    r=slidein(tm,w('s2','caesar')-.1,t('s3'),-1)
    if r: o,al=r;card(c,'caesar',300+o*W*.7,900,560,al,0,frame=False,drift=.05*(tm-t('s2')))
    k=pop(tm,w('s2','ago')-.1,t('s3'))
    if k: text(c,'46 BC',W/2+230,620,110,'#ffd23f',k=k)
    k=pop(tm,w('s2','365')-.1,t('s3'))
    if k: text(c,'365\u00bc days',W/2+200,760,70,'#ffffff',k=k)
    r=slidein(tm,w('s13','gregory')-.1,w('s14','catholic'),1)
    if r: o,al=r;card(c,'gregory',W-320+o*W*.7,900,560,al,0,frame=False,drift=.05*(tm-t('s13')))
    k=pop(tm,w('s13','1582')-.1,t('s15'))
    if k: text(c,'1582',W/2,260,140,'#ffd23f',k=k);text(c,'Pope Gregory XIII',W/2,370,52,k=k)
    for i,(k_,p) in enumerate(CATH.items()):
        ta=w('s14','catholic')+.25*i
        if ta<tm<t('s15'):
            mover(c,tuple(S(*ROME)),tuple(S(*p)),tm,ta,ta+.6,'scroll',90,.25,'#ffd23f',hold=t('s15')-ta-.6)
            if tm>ta+.6: burst(c,*S(*p),ta+.6,tm,'#ffd23f')
    MS('scissors',2,47,170,w('s14','deleted')-.1,t('s15'),0,-160,.2)
    k=pop(tm,w('s22','time')-.1,K_CA)
    if k: text(c,'TIME TRAVEL',W/2,300,120,'#c9a7ff',k=k)
    k=pop(tm,w('s18','refused')-.15,t('s19')+.1,.25)
    if k: c.save();c.translate(W/2,330);c.rotate(-.12);pill(c,'REFUSED',0,0,80,'#e23b3b',k=k);c.restore()
    MS('pin',-0.1,51.5,140,t('s18')+.1,t('s19')+.3,0,-70,0)
    for i,(lo,la) in enumerate(TREES[:8]):
        MS('tree',lo,la,90,w('s25','december')+.08*i,DUR+9,0,-30,0,False)
    k=pop(tm,w('s25','december')-.1)
    if k: x,y=S(6,47);calcard(c,x,y-150,'DEC',25,k*.9,'#2d7ff0',-.08)
    k=pop(tm,w('s25','russia')-.1)
    if k: x,y=S(52,58);calcard(c,x,y-150,'JAN',7,k*.9,'#9b5de5',.08);stk(c,'gift',W/2,1560,220,pop(tm,w('s25','early')-.1),.06,tm)
    caption(c,tm);sf.flush();return buf
if __name__=='__main__': main(frame)
