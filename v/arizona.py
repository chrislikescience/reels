import os,sys;os.environ['VID']='arizona';os.environ['MAPPRE']='am_';os.environ['MAPL0']='-240';sys.path.insert(0,'.')
from engine import *
import scenes as SC
from shapely.geometry import Polygon
us=ctry('United States of America');reg('us',[r for r in us if -126<np.mean(np.array(r)[:,0])<-60 and np.mean(np.array(r)[:,1])<50])
for n,k in (('Arizona','az'),('Utah','ut'),('New Mexico','nm'),('Colorado','co'),('California','ca'),('Nevada','nv')): reg(k,state(n,'United States of America'))
NAV=[(-111.6,36.0),(-111.78,36.4),(-111.65,36.95),(-111.0,37.0),(-110.5,37.0),(-110.6,37.2),(-110.0,37.3),(-109.3,37.2),(-109.05,37.0),(-108.5,36.98),(-108.15,36.6),(-107.7,36.0),(-108.1,35.7),(-108.6,35.55),(-109.05,35.4),(-109.5,35.15),(-110.2,35.2),(-110.9,35.4),(-111.3,35.7)]
regpoly('nav',NAV)
regpoly('hopi',[(-110.99,36.15),(-110.0,36.15),(-110.0,35.75),(-110.45,35.6),(-110.99,35.75)])
t=lambda k,i=0:T[k][i]
AZC=SC.landcut('Arizona',[Polygon(np.array(r)[:,:2]) for r in state('Arizona','United States of America')],700)
# ---------------- keywords
K_HOT=t('s1')-.05; K_67=w('s2','1967')-.15; K_DES=w('s4','desert')-.15; K_68=w('s7','1968')-.15
K_DEN=w('s8','denver')-.15; K_LA=w('s9','los')-.15; K_MOVE=t('s10')-.05; K_WEIRD=t('s12')-.05
K_NAV=w('s13','navajo')-.15; K_HOPI=w('s14','hopi')-.15; K_NEST=t('s15')-.05; K_DRIVE=w('s16','drive')-.15
K_RUN=t('s17')-.05; K_END=t('s19')-.05
DEN=(-104.99,39.74); LA=(-118.24,34.05); PHX=(-112.07,33.45)
shots([(0,-97,38.5,10.5,-2,14),
 (w('s0','america')-.15,-98,38,12.5,2,14),
 (w('s0','march')-.15,-95,39,14,-2,16),
 (w('s0','arizona')-.15,-111.7,34.3,30,0,16,'crash'),
 (K_67,-111.7,34.4,40,0,16,'crash'),
 (t('s3')-.05,-111.9,34,48,2,16),
 (t('s5')-.05,-112.07,33.5,80,0,16,'cloud'),
 (w('s5','heat')-.15,-112.07,33.45,100,-2,18),
 (w('s6','air')-.15,-112,33.5,90,2,16,'blur'),
 (K_DEN,-108,37.5,22,0,14,'cloud'),
 (K_LA,-114.5,35,22,2,14,'diag'),
 (K_MOVE,-104,37,11,0,14,'crash'),
 (w('s11','around')-.15,-105,38,12,-2,14),
 (K_WEIRD,-110,36,40,0,16,'blur'),
 (w('s13','corner')-.15,-109.6,36.2,70,2,16),
 (w('s13','utah')-.15,-110,37,55,-2,16),
 (w('s13','mexico')-.15,-108.6,36,58,2,16),
 (K_HOPI,-110.5,35.9,110,0,18,'crash'),
 (K_NEST,-110.5,35.9,140,0,18),
 (w('s15','time',)-.15,-110,36.2,70,2,16),
 (w('s15','state')-.15,-111.7,34.4,36,0,16),
 (K_DRIVE,-110.1,35.8,80,0,16,'cloud'),
 (w('s16','four')-.15,-110.2,35.8,90,2,16),
 (K_END,-100,38,11,0,14,'cloud'),
 (w('s19','arizona')-.15,-111.7,34.3,26,0,16,'crash')])
def clock(c,x,y,r,hh,mm,k=1,face='#ffffff'):
    if k<.02: return
    c.save();c.translate(x,y);c.scale(k,k);f=lambda:c.arc(0,0,r,0,7);shadow(c,f);f();c.set_source_rgb(*rgb(face));c.fill_preserve();c.set_source_rgb(*rgb('#1a1f2b'));c.set_line_width(r*.1);c.stroke()
    c.set_line_cap(C.LINE_CAP_ROUND)
    for i in range(12): a=i*math.pi/6;c.move_to(.78*r*math.sin(a),-.78*r*math.cos(a));c.line_to(.88*r*math.sin(a),-.88*r*math.cos(a));c.set_line_width(r*.05);c.stroke()
    ah=(hh%12+mm/60)*math.pi/6;am=mm*math.pi/30
    c.set_line_width(r*.12);c.move_to(0,0);c.line_to(.5*r*math.sin(ah),-.5*r*math.cos(ah));c.stroke()
    c.set_line_width(r*.07);c.move_to(0,0);c.line_to(.75*r*math.sin(am),-.75*r*math.cos(am));c.stroke();c.arc(0,0,r*.08,0,7);c.fill();c.restore()
def spring(tm,a,d=.7):  # minutes advanced for a clock springing forward at a
    return 60*sm(a,a+d,tm)
# ---------------- breakaways
def _hot(tm):
    def ex(c,q):
        stk(c,'thermo',W/2+300,H*.44-250,200,pop(q,w('s1','hot')-.1),.1,q);stk(c,'fire',W/2-300,H*.44+250,190,pop(q,w('s1','hot')),0,q)
        k=pop(q,w('s1','experiment')-.1)
        if k: pill(c,'one hot experiment',W/2,H*.44+340,54,'#e0303a',k=k)
    return SC.spotlight(tm,K_HOT,AZC,'ARIZONA',None,col='#ff8a3a',size=760,extra=ex)
def _desert(tm): return SC.photo_scene(tm,K_DES,'phoenix',zoom=(1.05,1.25),pan=(60,-40),label='THE DESERT',sub='Phoenix, Arizona',dur=1.6)
def _68(tm):
    def cnt(q):
        a=w('s7','same')-.1;u=sm(a,w('s7','since')+.4,q);return 1968+int(round(58*u))
    def ex(c,q):
        k=pop(q,w('s7','opted')-.1)
        if k: c.save();c.translate(W/2,H*.44);c.rotate(-.12);pill(c,'OPTED OUT',0,0,84,'#e23b3b',k=k);c.restore()
        k=pop(q,w('s7','same')-.1)
        if k: clock(c,W/2+300,H*.44+250,95,7,0,k);pill(c,'same time all year',W/2,420,50,'#101b2c',k=k)
    return SC.spotlight(tm,K_68,AZC,None,cnt,col='#ffd23f',size=560,extra=ex)
def _monument(tm): return SC.photo_scene(tm,K_NAV,'monument',zoom=(1.0,1.12),pan=(-120,0),label='Navajo Nation',sub='northeast Arizona',dur=2.5)
def _run(tm):
    b=SC.darkbg(tm,(40,14,34));buf,sf,c=SC._surf(b);k=SC.enter(tm,K_RUN);u=tm-K_RUN
    clock(c,W/2,H*.40,230,(u*40)%12,(u*480)%60,min(k,1.05))
    k2=pop(tm,w('s17','road')-.1,t('s18'))
    if k2: pill(c,'not a road trip',W/2,250,66,'#ffffff','#111111',k=k2);stk(c,'car',W/2-330,H*.40+300,190,k2,0,tm)
    k3=pop(tm,t('s18')-.05)
    if k3: text(c,'TIME-TRAVEL',W/2,240,104,'#c9a7ff',k=k3);text(c,'SPEEDRUN',W/2,H*.40+320,104,'#ffd23f',k=pop(tm,w('s18','speedrun')-.1));stk(c,'rocket',W/2+330,H*.40-260,190,k3,.2,tm)
    sf.flush();return buf
SEG[:]=[(K_HOT,K_67,_hot),(K_DES,t('s5')-.05,_desert),(K_68,K_DEN,_68),(K_NAV,w('s13','corner')-.15,_monument),(K_RUN,K_END,_run)]
for a_,kind in ((K_HOT,'blur'),(K_DES,'diag'),(K_68,'wipe'),(K_NAV,'crash'),(K_RUN,'crash')):
    TR[:]=[r for r in TR if abs(r[0]-a_)>.6];TR.append((a_,kind,{'crash':.42,'cloud':1.0,'blur':.45}.get(kind,.8)))
TR.sort()
ROUTE=[(-111.65,35.2),(-111.24,36.13),(-110.62,35.87),(-110.3,35.82),(-109.54,35.71),(-108.74,35.53)]
PINGS=[(-111.0,35.95,'+1h'),(-110.5,35.87,'\u22121h'),(-109.95,35.78,'+1h'),(-109.3,35.66,'\u22121h')]
def frame(tm):
    Hm,z=homog(tm);im=base(Hm,z);S=lambda lo,la:tuple(prj(Hm,[LL(lo,la)])[0])
    im=fill(im,Hm,z,'us','#2d7ff0',.7*max(win(tm,w('s0','america')-.1,w('s0','arizona'),.3,.3),win(tm,K_MOVE,K_WEIRD,.3,.3),win(tm,K_END,DUR+9,.4,.3)))
    azA=max(win(tm,w('s0','arizona')-.1,K_HOT,.25,.3),win(tm,K_67,K_68,.25,.3),win(tm,K_DEN,K_WEIRD,.3,.3),win(tm,w('s15','state')-.1,K_DRIVE,.3,.3),win(tm,w('s19','arizona')-.1,DUR+9,.25,.3))
    im=fill(im,Hm,z,'az','#e23b3b',.85*azA)
    im=fill(im,Hm,z,'co','#2d7ff0',.8*win(tm,K_DEN,K_LA+.2,.3,.3))
    im=fill(im,Hm,z,'ca','#ffc83a',.8*win(tm,K_LA,K_MOVE,.3,.3))
    for k_,word in (('ut','utah'),('nm','mexico')): im=fill(im,Hm,z,k_,'#2d7ff0',.6*win(tm,w('s13',word)-.1,K_HOPI,.3,.3))
    navA=max(win(tm,w('s13','corner')-.15,K_DRIVE+1.2,.3,.3),win(tm,w('s15','time')-.1,K_DRIVE,.2,.3))
    im=fill(im,Hm,z,'nav','#2bd4a4',.85*navA)
    im=fill(im,Hm,z,'hopi','#ffb000',.95*win(tm,K_HOPI,K_DRIVE+1.2,.25,.3))
    im=fill(im,Hm,z,'az','#e23b3b',.35*win(tm,K_DRIVE,K_RUN,.3,.3),edge=.5)
    im=heat(im,win(tm,w('s5','heat')-.15,K_DEN,.4,.3))
    im=darken(im,.7*win(tm,K_WEIRD,K_NAV,.2,.2))
    im=ttext(im,Hm,'ARIZONA',-111.7,34.0,4.4,.9*max(win(tm,w('s0','arizona'),K_HOT,.3,.3),win(tm,K_67+.2,t('s5'),.3,.3),win(tm,w('s19','arizona'),DUR+9,.3,.3)))
    im=ttext(im,Hm,'NAVAJO NATION',-109.4,36.75,2.6,.9*win(tm,w('s13','corner'),K_HOPI,.3,.3),'#bfffe9')
    im=ttext(im,Hm,'UTAH',-111.5,39.3,3.2,.9*win(tm,w('s13','utah'),K_HOPI,.3,.3));im=ttext(im,Hm,'NEW MEXICO',-106.1,34.4,3.4,.9*win(tm,w('s13','mexico'),K_HOPI,.3,.3))
    buf,sf,c=surface(im)
    ok=lambda p:-150<p[0]<W+150 and -150<p[1]<H+150
    # s0 hook: clocks across the US spring forward on 'march'; Arizona's stays
    if .2<tm<K_HOT:
        a=w('s0','march')-.05
        for i,(lo,la) in enumerate(((-122,45),(-87.6,41.9),(-74,40.7),(-95.4,29.8),(-84.4,33.7))):
            p=S(lo,la)
            if ok(p): clock(c,p[0],p[1]-60,58,1,spring(tm,a+.08*i),pop(tm,w('s0','clocks')-.1+.08*i,K_HOT))
        k=pop(tm,w('s0','march')-.1,w('s0','arizona'))
        if k: calcard(c,W/2,300,'MAR',9,k,'#2d7ff0',-.05);text(c,'+1 HOUR',W/2,460,64,'#8fc0ff',k=k)
        k=pop(tm,w('s0','arizona')-.05,K_HOT)
        if k:
            p=S(-111.7,34.3);clock(c,p[0],p[1]-180,90,1,0,k,'#ffe0e0')
            k2=pop(tm,w('s0','bother')-.1,K_HOT)
            if k2: pill(c,"doesn't bother",W/2,300,62,'#e23b3b',k=k2);stk(c,'sleep',p[0]+130,p[1]-280,150,k2,.1,tm)
    # s2 1967
    k=pop(tm,K_67,t('s4'))
    if k: text(c,'1967',W/2,280,140,'#ffd23f',k=k)
    k=pop(tm,w('s2','daylight')-.1,t('s3'))
    if k: pill(c,'daylight saving time',W/2,410,52,'#2d7ff0',k=k);p=S(-111.7,34.3);clock(c,p[0],p[1]-170,90,1,spring(tm,w('s2','saving')),k)
    k=pop(tm,t('s3')-.05,K_DES)
    if k: pill(c,'sounds harmless, right?',W/2,410,50,'#ffffff','#111111',k=k);stk(c,'think',W/2+330,560,150,k,.1,tm)
    # s5-s6 Phoenix: evening sun + heat + AC meter
    if t('s5')-.1<tm<K_68:
        p=S(*PHX);u=sm(w('s5','evening')-.1,w('s5','heat'),tm)
        stk(c,'sun',p[0]-260+520*u,p[1]-430+150*u**2,200,pop(tm,t('s5')-.05,K_68),0,tm)
        k=pop(tm,w('s5','extra')-.1,t('s6'))
        if k: pill(c,'+1 hour of evening sun',W/2,280,50,'#ffc83a','#111111',k=k)
        k=pop(tm,w('s5','heat')-.1,K_68)
        if k: pill(c,'+1 hour of HEAT',W/2,390,62,'#e23b3b',k=k);stk(c,'hot2',p[0]+200,p[1]-40,190,k,.06,tm);stk(c,'thermo',p[0]-220,p[1]+10,170,k,-.08,tm)
        k=pop(tm,w('s6','air')-.1,K_68)
        if k: meter(c,W/2,620,f'{int(100+80*sm(w("s6","air"),w("s6","conditioning")+.5,tm))}%','air conditioning',.4+.6*sm(w('s6','air'),w('s6','conditioning')+.5,tm),k,'#8fc0ff',420);stk(c,'ice',W/2+250,520,130,k,.1,tm)
    # s8-s9 Denver / LA
    for (lo,la),s_,a,b,col,sub in ((DEN,'Denver',K_DEN,K_LA,'#8fc0ff','winter'),(LA,'Los Angeles',K_LA,K_MOVE,'#ffe08a','summer')):
        if a<tm<b:
            p=S(lo,la);q=S(-111.7,34.3);dot(c,p[0],p[1],tm,col);pill(c,s_,p[0],p[1]-70,42,'#101b2c',k=pop(tm,a,b))
            arc(c,q,p,sm(a+.2,a+.7,tm),col,.25,9,True,True)
            k=pop(tm,a+.1,b)
            if k: clock(c,W/2-150,330,95,7,0,k,'#ffe0e0');text(c,'=',W/2,345,90,'#ffffff',k=k);clock(c,W/2+150,330,95,7,0,k);text(c,f'Arizona = {s_}',W/2,480,52,col,k=k)
            k=pop(tm,w('s8','half')-.1 if s_=='Denver' else w('s9','other')-.1,b)
            if k: pill(c,'half the year' if s_=='Denver' else 'the other half',W/2,580,44,'#101b2c',k=k)
    # s10-s11 Arizona doesn't move; everyone else moves around it (orbiting clocks)
    if K_MOVE<tm<K_WEIRD:
        q=S(-111.7,34.3);stk(c,'pin',q[0],q[1]-70,130,pop(tm,K_MOVE,K_WEIRD),0,tm)
        k=pop(tm,K_MOVE,K_WEIRD)
        if k: pill(c,"Arizona doesn't move",W/2,280,58,'#e23b3b',k=k)
        a=w('s11','everyone')-.1;kk=pop(tm,a,K_WEIRD)
        if kk:
            for i in range(6):
                an=i/6*6.283+1.2*(tm-a);x=q[0]+330*math.cos(an);y=q[1]+200*math.sin(an)
                clock(c,x,y,52,(tm-a)*3+i,((tm-a)*240+i*10)%60,kk)
            pill(c,'everyone else moves around it',W/2,390,44,'#101b2c',k=kk)
    # s12 weirder
    k=pop(tm,K_WEIRD,K_NAV+.1)
    if k: text(c,'IT GETS WEIRDER',W/2,H*.42,100,'#ffd23f',k=k);stk(c,'eyebrow',W/2,H*.42-190,170,k,0,tm)
    # s13 Navajo changes clocks to sync with Utah/NM
    if w('s13','corner')-.15<tm<K_HOPI:
        p=S(-109.6,36.3)
        k=pop(tm,w('s13','change')-.1,K_HOPI)
        if k: pill(c,'DOES change its clocks',W/2,280,54,'#1f9e7a',k=k);clock(c,p[0],p[1]-150,80,1,spring(tm,w('s13','clocks')),k)
        k=pop(tm,w('s13','sync')-.1,K_HOPI)
        if k:
            pill(c,'in sync with its land in Utah & New Mexico',W/2,390,36,'#101b2c',k=k)
            arc(c,S(-109.8,36.7),S(-110.4,37.6),sm(w('s13','utah')-.1,w('s13','utah')+.4,tm),'#ffffff',.25,8,True,True)
            arc(c,S(-109.2,36.0),S(-107.6,35.6),sm(w('s13','mexico')-.1,w('s13','mexico')+.4,tm),'#ffffff',-.25,8,True,True)
    # s14 Hopi doesn't
    if K_HOPI<tm<K_NEST:
        p=S(-110.5,35.92);ring(c,p[0],p[1],K_HOPI+.1,tm,'#ffb000',260,.9)
        k=pop(tm,K_HOPI,K_NEST)
        if k: pill(c,'Hopi Reservation',W/2,280,56,'#d97a0a',k=k)
        k=pop(tm,w('s14',"doesn't")-.1,K_NEST)
        if k: pill(c,"\u2026which doesn't",W/2,390,52,'#ffffff','#111111',k=k);clock(c,p[0],p[1]-150,70,1,0,k,'#ffe9c7');stk(c,'cross',p[0]+80,p[1]-210,100,k,0,tm)
    # s15 nested zones
    if K_NEST<tm<K_DRIVE:
        labs=[('Hopi',K_NEST,'#ffb000'),('inside Navajo Nation',w('s15','inside')-.1,'#2bd4a4'),('inside Arizona',w('s15','state')-.25,'#ff6b6b')]
        for i,(s_,a,col) in enumerate(labs):
            k=pop(tm,a,K_DRIVE)
            if k: pill(c,s_,W/2,260+i*105,50,'#101b2c',col,k=k)
        p=S(-110.5,35.92);ring(c,p[0],p[1],K_NEST,tm,'#ffb000',180,.7)
        q=S(-109.6,36.3);ring(c,q[0],q[1],w('s15','inside')-.1,tm,'#2bd4a4',380,.8)
    # s16 drive: route with car + 4 phone pings
    if K_DRIVE<tm<K_RUN:
        a=w('s16','drive');P=[S(*p) for p in ROUTE];L=np.cumsum([0]+[math.dist(P[i],P[i+1]) for i in range(len(P)-1)])
        kk=sm(a,w('s16','times')+.2,tm)*L[-1];pts=[P[0]]+[P[i] for i in range(1,len(P)) if L[i]<=kk];j=min(len(P)-1,int(np.searchsorted(L,kk)))
        if j>0 and L[j]>kk: u=(kk-L[j-1])/(L[j]-L[j-1]);pts.append(tuple(np.array(P[j-1])+u*(np.array(P[j])-np.array(P[j-1]))))
        c.set_line_cap(C.LINE_CAP_ROUND)
        for wd,col in ((16,(0,0,0,.5)),(9,(1,1,1,1))):
            c.set_source_rgba(*col);c.set_line_width(wd);c.set_dash([22,16]);c.move_to(*pts[0]);[c.line_to(*p) for p in pts[1:]];c.stroke();c.set_dash([])
        x,y=pts[-1];stk(c,'car',x,y-40,130,1,0,tm,0)
        n=0
        for i,(lo,la,s_) in enumerate(PINGS):
            pp=S(lo,la);d=min(range(len(P)),key=lambda m:0)
            # ping when the car passes this longitude
            frac=(lo-ROUTE[0][0])/(ROUTE[-1][0]-ROUTE[0][0]);tp=a+frac*(w('s16','times')+.2-a)
            if tm>tp:
                n+=1;oy=-170 if i%2==0 else 150;stk(c,'phone',pp[0],pp[1]+oy,100,pop(tm,tp,K_RUN),0,tm);pill(c,s_,pp[0],pp[1]+oy-95,38,'#e23b3b' if s_[0]=='+' else '#2d7ff0',k=pop(tm,tp+.05,K_RUN));burst(c,pp[0],pp[1]+oy,tp,tm)
        k=pop(tm,w('s16','summer')-.1,K_RUN)
        if k: pill(c,'summer road trip',W/2,260,50,'#ffc83a','#111111',k=k)
        if n: text(c,f'{n} TIME CHANGE{"S" if n>1 else ""}',W/2,380,78,'#ffffff')
        k=pop(tm,w('s16','leaving')-.1,K_RUN)
        if k: pill(c,'never leaving the state',W/2,480,44,'#101b2c',k=k)
    # outro: everyone springs forward, Arizona stays put
    if tm>K_END:
        a=w('s19','springs')-.05
        for i,(lo,la) in enumerate(((-122,45),(-87.6,41.9),(-74,40.7),(-95.4,29.8),(-84.4,33.7),(-104.99,39.74))):
            p=S(lo,la)
            if ok(p): clock(c,p[0],p[1]-60,56,1,spring(tm,a+.07*i),pop(tm,K_END+.3+.07*i))
        k=pop(tm,w('s19','springs')-.1,w('s19','arizona'))
        if k: pill(c,'America springs forward',W/2,280,54,'#2d7ff0',k=k)
        k=pop(tm,w('s19','stays')-.1)
        if k: p=S(-111.7,34.3);clock(c,p[0],p[1]-170,90,1,0,k,'#ffe0e0');text(c,'STAYS PUT.',W/2,300,120,'#ff6b6b',k=k);stk(c,'pin',p[0]+120,p[1]-60,130,k,0,tm)
    caption(c,tm);sf.flush();return buf
if __name__=='__main__': main(frame)
