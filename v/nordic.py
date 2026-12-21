import os,sys;os.environ['VID']='nordic';sys.path.insert(0,'.')
from engine import *
import scenes as SC
for n,k in (('Norway','no'),('Sweden','se'),('Denmark','dk'),('Finland','fi'),('Iceland','is'),('Greenland','gl'),('Faroe Islands','fo'),('Aland','ax'),('Estonia','ee'),('Hungary','hu')): reg(k,ctry(n),minA=.0005)
G['no']=shape([r for r in ctry('Norway') if np.mean(np.array(r)[:,1])<72])
regpoly('arm',[(20.55,69.06),(21.6,68.95),(22.4,68.7),(23.9,68.3),(24.9,68.55),(25.8,67.9),(24.6,67.0),(24.0,66.4),(23.65,65.85),(23.5,66.4),(23.6,67.3),(23.4,68.0),(22.3,68.45),(21.0,68.85)])
t=lambda k,i=0:T[k][i]
HAS=lambda n:os.path.exists(f'img/{n}.png')
# ---------------- keywords (each visual lands on the word that names it)
K_WORD=t('s1')-.1; K_THREE=w('s2','three')-.15; K_VIK=w('s4','viking')-.15; K_LANG=w('s4','languages')-.15
K_CHAT=t('s5')-.1; K_FIN=t('s6')-.05; K_TWIST=w('s10','plot')-.1; K_ICE=t('s11')-.05; K_NOR=w('s13','nordic')-.15
K_PLUS=t('s14')-.05; K_BON=w('s15','bonus')-.15; K_GL=w('s15','greenland')-.15; K_FO=w('s15','faroe')-.15
K_AX=w('s15','åland')-.15; K_TW2=t('s17')-.05; K_PEN=t('s18')-.05; K_IN=t('s20')-.1; K_FIN2=t('s21')-.05; K_END=t('s23')-.05
# ---------------- camera (flat; tilt only as a light 14-20 deg feel)
shots([(0,18,62,18,-2,14),
 (w('s0','finland')-.15,25.5,63,30,2,16),
 (w('s0','scandinavian')-.15,17,62,22,-2,14,'blur'),
 (w('s0','actually')-.15,25.5,63.5,34,0,16),
 (t('s2')-.05,14,61,24,0,14,'cloud'),
 (t('s3')-.05,13,61,27,2,16),
 (K_LANG,14,60,30,-2,16,'wipe'),
 (K_FIN,25.5,63,32,0,16,'crash'),
 (w('s8','swedish')-.15,21,62.5,26,2,16),
 (w('s9','estonian')-.15,25,60,30,-2,16),
 (w('s9','hungarian')-.15,22,53,14,2,14),
 (K_ICE,-19,64.9,40,0,16,'crash'),
 (w('s12','atlantic')-.15,-18,62,16,-2,14),
 (K_PLUS,10,63,17,0,14,'cloud'),
 (w('s14','finland')-.15,17,63,19,2,14),
 (K_GL,-42,72,11,0,12,'crash'),
 (K_FO,-7,62,48,2,16,'crash'),
 (w('s15','denmark')-.15,-15,64,14,-2,12),
 (K_AX,20,60.2,64,0,16,'crash'),
 (w('s15','swedish')-.15,18.5,60,40,2,14),
 (t('s16')-.05,16,61,24,0,14,'blur'),
 (K_PEN,15,62,22,0,14,'cloud'),
 (w('s18','peninsula')-.15,16,63,20,2,14),
 (w('s19','slice')-.15,21,66,28,-2,16),
 (K_END,18,62,20,0,14,'cloud'),
 (w('s23','close')-.15,25.5,63,30,2,16)])
# ---------------- cutouts for breakaways
CUT=lambda name,**kw:SC.landcut(name,SC.region(**kw),700)
NO=CUT('Norway_m',countries=['Norway'],clip=(-5,55,35,72)); SE=CUT('Sweden',countries=['Sweden'],main=True)
DK=CUT('Denmark',countries=['Denmark'],clip=(7,54,16,58)); FI=CUT('Finland_m',countries=['Finland'],main=True)
IS=CUT('Iceland',countries=['Iceland'],main=True)
NORD=CUT('Nordic5',countries=['Norway','Sweden','Denmark','Finland','Iceland'],clip=(-25,54,35,72),minarea=.05)
PEN=CUT('Peninsula',countries=['Norway','Sweden'],clip=(4,55,32,72),minarea=.3)
def _word(tm):
    """blueprint: the one word, big - then it shrinks on 'less'"""
    b=SC.blueprint(tm-K_WORD);buf,sf,c=SC._surf(b);k=SC.enter(tm,K_WORD)
    sh=1-.45*sm(w('s1','less')-.1,w('s1','less')+.45,tm)
    text(c,'SCANDINAVIA',W/2,H*.40,118*sh*min(k,1.05),'#ffd23f')
    k2=pop(tm,w('s1','word')-.1)
    if k2: text(c,'one word',W/2,H*.40-160,54,'#cfe3ff',k=k2)
    k3=pop(tm,w('s1','less')-.1)
    if k3: pill(c,'means less than you think',W/2,H*.40+150,46,'#101b2c',k=k3);stk(c,'think',W/2+330,H*.40-230,170,k3,.08,tm)
    sf.flush();return buf
def _three(tm):
    it=[('Norway','',NO,w('s2','norway')-.12),('Sweden','',SE,w('s2','sweden')-.12),('Denmark','',DK,w('s2','denmark')-.12)]
    return SC.ranked_board(tm,K_THREE,it,title='SCANDINAVIA',cap=False)
def _viking(tm):
    if HAS('viking'): return SC.photo_scene(tm,K_VIK,'viking',zoom=(1.0,1.12),pan=(0,-260),film=True,sepia=True,label='Viking history',sub='shared',dur=3.)
    b=SC.paper(tm);buf,sf,c=SC._surf(b);k=SC.enter(tm,K_VIK)
    stk(c,'boat',W/2,H*.42,420,min(k,1.05),.05*math.sin(tm*2),tm);stk(c,'swords',W/2+260,H*.30,200,pop(tm,K_VIK+.2),.1,tm)
    text(c,'Viking history',W/2,300,90,'#2a2f3a',out=0,k=min(k,1.05));sf.flush();return buf
def _chat(tm):
    a=K_CHAT
    nodes=[(W*.25,H*.30,'p','Norwegian',a+.05),(W*.75,H*.30,'p','Swede',a+.2),(W*.5,H*.54,'p','Dane',a+.35)]
    edges=[(0,1,w('s5','chatting')),(1,2,w('s5','different')),(2,0,w('s5','language'))]
    buf=SC.paper_diagram(tm,a,nodes,edges,title='different languages')
    sf=C.ImageSurface.create_for_data(memoryview(buf).cast('B'),C.FORMAT_RGB24,W,H,W*4);c=C.Context(sf)
    for i,(x,y,*_) in enumerate(nodes): stk(c,'speech',x+90,y-110,120,pop(tm,w('s5','chatting')+.15*i),.1,tm)
    k=pop(tm,w('s5','joke')-.1)
    if k: stk(c,'joy',W/2,H*.40,240,k,0,tm);burst(c,W/2,H*.40,w('s5','joke')-.1,tm)
    sf.flush();return buf
def _cousins(tm):
    """paper diagram family: Finnish -> Estonian, Hungarian (+ Swedish crossed out)"""
    a=K_TWIST
    nodes=[(W*.5,H*.24,'p','Finnish',a),(W*.25,H*.52,'p','Estonian',a+.25),(W*.75,H*.52,'p','Hungarian',a+.45)]
    edges=[(0,1,a+.35),(0,2,a+.55)]
    buf=SC.paper_diagram(tm,a,nodes,edges,title='PLOT TWIST')
    sf=C.ImageSurface.create_for_data(memoryview(buf).cast('B'),C.FORMAT_RGB24,W,H,W*4);c=C.Context(sf)
    k=pop(tm,w('s10','cousins')-.1)
    if k: pill(c,'language cousins',W/2,H*.70,52,'#2d7ff0',k=k)
    k=pop(tm,w('s10','central')-.1)
    if k: pill(c,'in Central Europe',W/2,H*.79,46,'#101b2c',k=k);stk(c,'exq',W*.5+300,H*.24-40,150,k,.1,tm)
    sf.flush();return buf
def _nordic(tm):
    def ex(c,q):
        k=pop(q,w('s13','bigger')-.1)
        if k: text(c,'a bigger name',W/2,250,60,'#cfe3ff',k=k)
    return SC.spotlight(tm,K_NOR,NORD,'THE NORDIC COUNTRIES',None,col='#2bd4a4',size=860,extra=ex)
def _inon(tm,cut,name,yes,no,t_no,col):
    def L(q):
        b=SC.blueprint(q-tm);b=SC.blit(b,cut,W*.27,H*.44,380/max(cut.shape[:2]),1.)
        buf,sf,c=SC._surf(b);text(c,name,W*.27,H*.44-260,64,col);text(c,yes,W*.27,H*.44+230,62,'#ffffff')
        stk(c,'check',W*.27+170,H*.44-170,150,1,0,q);sf.flush();return buf
    def R(q):
        b=SC.darkbg(q,(40,14,20));b=SC.blit(b,cut,W*.75,H*.44,380/max(cut.shape[:2]),1.)
        buf,sf,c=SC._surf(b);text(c,name,W*.75,H*.44-260,64,col);text(c,no,W*.75,H*.44+230,62,'#ffffff')
        stk(c,'cross',W*.75+170,H*.44-170,150,pop(q,t_no),0,q);sf.flush();return buf
    return L,R
def _dk(tm):
    L,R=_inon(K_IN,DK,'DENMARK','IN Scandinavia','ON it?',w('s20','not')-.1,'#ffd23f')
    return SC.slash_split(tm,K_IN,L,R,w('s20','but')-.1)
def _fi(tm):
    L,R=_inon(K_FIN2,FI,'FINLAND','ON it','IN it?',w('s22','not')-.1,'#8fc0ff')
    return SC.slash_split(tm,K_FIN2,L,R,w('s22','but')-.1)
SEG[:]=[(K_WORD,t('s2')-.05,_word),(K_THREE,t('s3')-.05,_three),(K_VIK,K_LANG,_viking),(K_CHAT,K_FIN,_chat),
 (K_TWIST,K_ICE,_cousins),(K_NOR,K_PLUS,_nordic),(K_IN,K_FIN2,_dk),(K_FIN2,K_END,_fi)]
for a_,kind in ((K_WORD,'blur'),(K_THREE,'crash'),(K_VIK,'diag'),(K_CHAT,'wipe'),(K_TWIST,'crash'),(K_NOR,'cloud'),(K_IN,'wipe'),(K_FIN2,'diag')):
    TR[:]=[r for r in TR if abs(r[0]-a_)>.6];TR.append((a_,kind,{'crash':.42,'cloud':1.0,'blur':.45}.get(kind,.8)))
TR.sort()
CAP={'no':(10.75,59.91),'se':(18.07,59.33),'dk':(12.57,55.68),'fi':(24.94,60.17),'is':(-21.9,64.14),'ee':(24.75,59.44),'hu':(19.04,47.5)}
# ---------------- map frame
def frame(tm):
    Hm,z=homog(tm);im=base(Hm,z);S=lambda lo,la:prj(Hm,[LL(lo,la)])[0]
    # Finland (blue) intro + outro
    fiA=max(win(tm,w('s0','finland')-.1,t('s1'),.3,.3),win(tm,K_FIN,K_ICE,.25,.3),win(tm,K_END,DUR+9,.4,.3))
    im=fill(im,Hm,z,'fi','#2d7ff0',.85*fiA)
    # Scandinavia yellow (s0 tag moment, s3-s4 'that's it', s14 again)
    for k_,word in (('no','norway'),('se','sweden'),('dk','denmark')):
        a=max(win(tm,w('s0','scandinavian')-.1,w('s0','actually'),.3,.3),win(tm,t('s3')-.1,K_VIK,.25,.3),win(tm,K_LANG,K_CHAT,.2,.3),win(tm,K_PLUS,K_TW2,.3,.3))
        im=fill(im,Hm,z,k_,'#ffc83a',.85*a)
    im=fill(im,Hm,z,'se','#ffc83a',.6*win(tm,w('s8','swedish')-.1,w('s9','estonian'),.3,.3))
    im=fill(im,Hm,z,'ee','#2d7ff0',.85*win(tm,w('s9','estonian')-.1,K_TWIST,.3,.3))
    im=fill(im,Hm,z,'hu','#2d7ff0',.85*win(tm,w('s9','hungarian')-.1,K_TWIST,.3,.3))
    im=fill(im,Hm,z,'is','#e23b3b',.85*win(tm,K_ICE+.1,K_NOR,.3,.3))
    # Nordic: finland + iceland join in green
    im=fill(im,Hm,z,'fi','#2bd4a4',.85*win(tm,w('s14','finland')-.1,K_TW2,.3,.3))
    im=fill(im,Hm,z,'is','#2bd4a4',.85*win(tm,w('s14','iceland')-.1,K_TW2,.3,.3))
    for k_,word in (('gl','greenland'),('fo','faroe'),('ax','åland')): im=fill(im,Hm,z,k_,'#9b5de5',.9*win(tm,w('s15',word)-.1,K_TW2,.3,.3))
    # peninsula
    pen=win(tm,w('s18','peninsula')-.1,K_IN,.3,.3)
    im=fill(im,Hm,z,'no','#ffc83a',.85*max(pen,win(tm,w('s19','norway')-.1,K_IN,.3,.3)))
    im=fill(im,Hm,z,'se','#ffc83a',.85*max(pen,win(tm,w('s19','sweden')-.1,K_IN,.3,.3)))
    im=fill(im,Hm,z,'arm','#ffc83a',.9*win(tm,w('s19','slice')-.1,K_IN,.3,.3))
    im=fill(im,Hm,z,'dk','#e23b3b',.85*win(tm,w('s18','denmark')-.1,K_IN,.3,.3))
    # terrain names
    im=ttext(im,Hm,'FINLAND',26.5,64.2,7,.9*max(win(tm,w('s0','finland'),t('s1'),.3,.3),win(tm,K_FIN+.2,w('s9','estonian'),.3,.3),win(tm,K_END+.3,DUR+9,.3,.3)))
    im=ttext(im,Hm,'ESTONIA',25.8,58.6,3.4,.9*win(tm,w('s9','estonian'),K_TWIST,.3,.3))
    im=ttext(im,Hm,'HUNGARY',19.4,47.1,4.6,.9*win(tm,w('s9','hungarian'),K_TWIST,.3,.3))
    im=ttext(im,Hm,'ICELAND',-18.6,64.9,5,.9*win(tm,K_ICE+.3,K_NOR,.3,.3))
    im=ttext(im,Hm,'ATLANTIC',-28,58,16,.75*win(tm,w('s12','atlantic')-.1,K_NOR,.3,.3),'#bfe3ff')
    im=ttext(im,Hm,'GREENLAND',-41,74,22,.9*win(tm,K_GL+.2,K_FO+.1,.3,.2))
    im=ttext(im,Hm,'SCANDINAVIAN PENINSULA',17,64.5,15,.9*win(tm,w('s18','peninsula'),w('s19','norway'),.3,.3),'#ffd23f')
    im=darken(im,.7*win(tm,K_TW2,K_PEN+.4,.2,.3))
    buf,sf,c=surface(im)
    def at(lo,la): return tuple(S(lo,la))
    def ok(p): return -150<p[0]<W+150 and -150<p[1]<H+150
    # s0
    k=pop(tm,w('s0','scandinavian')-.1,w('s0','actually'))
    if k: pill(c,'Scandinavian?',W/2,300,62,'#ffc83a','#111111',k=k)
    k=pop(tm,w('s0','actually')-.1,t('s1')+.1)
    if k: pill(c,'"Actually, no."',W/2,300,62,'#ffffff','#111111',k=k);p=at(*CAP['fi']);stk(c,'cross',p[0]+40,p[1]-120,170,pop(tm,w('s0','no')-.1,t('s1')+.1),0,tm)
    # s3 that's it
    k=pop(tm,t('s3')-.1,K_VIK)
    if k:
        text(c,"THAT'S IT.",W/2,300,110,'#ffd23f',k=k)
        for i,(k_,n) in enumerate((('no','1'),('se','2'),('dk','3'))):
            p=at(*CAP[k_])
            if ok(p): pill(c,n,p[0],p[1]-60,54,'#111111','#ffd23f',k=pop(tm,t('s3')+.1*i,K_VIK))
    # s4 languages: speech hops between capitals
    if K_LANG<tm<K_CHAT:
        pts=[at(*CAP[k_]) for k_ in ('no','se','dk')]
        for i,(p,q) in enumerate(((0,1),(1,2),(2,0))):
            a=w('s4','close')-.1+.2*i;arc(c,pts[p],pts[q],sm(a,a+.5,tm),'#ffffff',.25,8,True,True,1-sm(K_CHAT-.3,K_CHAT,tm))
        for i,p in enumerate(pts): stk(c,'speech',p[0],p[1]-90,120,pop(tm,K_LANG+.12*i,K_CHAT),.08,tm)
        k=pop(tm,w('s4','understand')-.1,K_CHAT)
        if k: pill(c,'mostly understand each other',W/2,300,46,'#101b2c',k=k)
    # s6-s9 Finland
    k=pop(tm,K_FIN,t('s8'))
    if k: text(c,'FINLAND?',W/2,280,110,'#8fc0ff',k=k);p=at(*CAP['fi']);stk(c,'think',p[0]+130,p[1]-230,170,k,.08,tm)
    k=pop(tm,t('s7')-.05,t('s8'))
    if k: pill(c,'different story',W/2,410,48,'#101b2c',k=k)
    if t('s8')-.1<tm<K_TWIST:
        p=at(*CAP['fi']);q=at(*CAP['se']);a=w('s8','related')-.1
        if tm<w('s9','estonian')+.2:
            arc(c,p,q,sm(a,a+.5,tm),'#ffffff',.3,9,False,True);cross(c,(p[0]+q[0])/2,(p[1]+q[1])/2-50,46,pop(tm,w('s8','swedish')-.05))
            k=pop(tm,t('s8')-.05,w('s9','estonian'))
            if k: pill(c,'Finnish \u2260 Swedish',W/2,300,58,'#e23b3b',k=k)
        a=w('s9','estonian')-.05;e=at(*CAP['ee']);arc(c,p,e,sm(a,a+.45,tm),'#8fc0ff',-.3,9,True,False)
        a=w('s9','hungarian')-.05;h=at(*CAP['hu']);arc(c,p,h,sm(a,a+.7,tm),'#8fc0ff',.2,9,True,True)
        k=pop(tm,w('s9','closer')-.1,K_TWIST)
        if k: pill(c,'closer to Estonian',W/2,300,54,'#2d7ff0',k=k)
        k=pop(tm,w('s9','distantly')-.1,K_TWIST)
        if k: pill(c,'distantly: Hungarian',W/2,410,46,'#101b2c',k=k)
    # s11-s12 Iceland
    k=pop(tm,K_ICE,t('s12'))
    if k: text(c,'ICELAND?',W/2,280,110,'#ff8a8a',k=k)
    if t('s12')-.1<tm<K_NOR:
        p=at(-18.6,64.9);ring(c,p[0],p[1],w('s12','alone')-.1,tm,'#ffffff',300,1.)
        k=pop(tm,w('s12','alone')-.1,K_NOR)
        if k: pill(c,'all alone',W/2,280,62,'#e23b3b',k=k)
        stk(c,'wave',p[0]-260,p[1]+160,150,pop(tm,w('s12','atlantic')-.1,K_NOR),0,tm);stk(c,'wave',p[0]+250,p[1]+210,130,pop(tm,w('s12','atlantic'),K_NOR),0,tm)
    # s14 Nordic = Scandinavia + Finland + Iceland
    k=pop(tm,K_PLUS,K_BON)
    if k: pill(c,'Scandinavia',W/2,280,56,'#ffc83a','#111111',k=k)
    k=pop(tm,w('s14','finland')-.1,K_BON)
    if k: pill(c,'+ Finland',W*.3,400,50,'#2bd4a4','#0a1420',k=k)
    k=pop(tm,w('s14','iceland')-.1,K_BON)
    if k: pill(c,'+ Iceland',W*.7,400,50,'#2bd4a4','#0a1420',k=k)
    # s15 bonus pieces with numbered pins and ownership arrows
    k=pop(tm,K_BON,K_GL+.2)
    if k: text(c,'+3 BONUS PIECES',W/2,290,90,'#c9a7ff',k=k);stk(c,'puzzle',W/2+340,170,150,k,.1,tm)
    for i,(k_,lo,la,word) in enumerate((('gl',-41,72.5,'greenland'),('fo',-6.9,62,'faroe'),('ax',20,60.2,'åland'))):
        a=w('s15',word)-.1;p=at(lo,la)
        if a<tm<K_TW2 and ok(p):
            stk(c,'pin',p[0],p[1]-60,120,pop(tm,a,K_TW2),0,tm);pill(c,str(i+1),p[0],p[1]-170,46,'#9b5de5',k=pop(tm,a+.1,K_TW2));burst(c,p[0],p[1],a,tm,'#c9a7ff')
    lbl=[('Greenland',K_GL,K_FO),('Faroe Islands',K_FO,w('s15','denmark')-.1),('Åland',K_AX,t('s16'))]
    for s_,a,b in lbl:
        k=pop(tm,a,b)
        if k: text(c,s_,W/2,290,96,'#ffffff',k=k)
    a=w('s15','denmark')-.15
    if a<tm<K_AX:
        d=at(*CAP['dk'])
        for j,(lo,la) in enumerate(((-41,72.5),(-6.9,62))): mover(c,at(lo,la),d,tm,a+.15*j,a+.15*j+.6,'crown',80,.2,'#c9a7ff',hold=K_AX-a-.8)
        k=pop(tm,a,K_AX)
        if k: pill(c,'belong to Denmark',W/2,290,56,'#9b5de5',k=k)
    if K_AX<tm<t('s16')-.05:
        p=at(20,60.2)
        k=pop(tm,w('s15','finland')-.1,t('s16'))
        if k: pill(c,'belongs to Finland',W/2,400,48,'#2d7ff0',k=k);mover(c,at(24.94,60.6),p,tm,w('s15','finland')-.1,w('s15','finland')+.4,None,0,.25,'#8fc0ff',hold=3)
        k=pop(tm,w('s15','swedish')-.1,t('s16'))
        if k: pill(c,'speaks Swedish',W/2,510,48,'#ffc83a','#111111',k=k);stk(c,'speech',p[0]+120,p[1]-150,130,k,.1,tm)
    k=pop(tm,t('s16')-.05,K_TW2)
    if k: pill(c,'because of course they do',W/2,290,46,'#ffffff','#111111',k=k);stk(c,'eyebrow',W/2+330,420,150,k,.1,tm)
    # s17 twist
    k=pop(tm,K_TW2,K_PEN+.3)
    if k: text(c,'TWIST',W/2,H*.42,150,'#ffd23f',k=k);stk(c,'exq',W/2,H*.42-200,170,k,0,tm)
    # s18-s19 peninsula
    if K_PEN<tm<K_IN:
        p=at(*CAP['dk'])
        k=pop(tm,w('s18','denmark')-.1,K_IN)
        if k and ok(p): stk(c,'cross',p[0],p[1]-110,130,pop(tm,w('s18','isn')-.1,K_IN),0,tm)
        k=pop(tm,K_PEN,w('s19','norway'))
        if k: pill(c,"Denmark: not on it",W/2,290,56,'#e23b3b',k=k)
        for i,(s_,word) in enumerate((('Norway','norway'),('Sweden','sweden'),('a slice of Finland','slice'))):
            k=pop(tm,w('s19',word)-.1,K_IN)
            if k: pill(c,s_,W/2,290+i*100,50,'#ffc83a','#111111',k=k)
    # outro
    k=pop(tm,w('s23','scandinavian')-.1,w('s23','close'))
    if k: pill(c,'Scandinavian?',W/2,300,62,'#ffc83a','#111111',k=k)
    k=pop(tm,w('s23','close')-.1)
    if k: pill(c,'close\u2026',W/2,300,66,'#ffffff','#111111',k=k)
    k=pop(tm,w('s23','no')-.1)
    if k: text(c,'BUT NO.',W/2,440,120,'#ff6b6b',k=k);p=at(*CAP['fi']);stk(c,'cross',p[0]+40,p[1]-120,170,k,0,tm)
    caption(c,tm);sf.flush();return buf
if __name__=='__main__': main(frame)
