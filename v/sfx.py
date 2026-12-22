# action-matched sound effects, cued to narration words
import numpy as np,re
def build(ns):
    g=ns;SR=g['SR'];tt=g['tt'];bp=g['bp'];lp=g['lp'];rg=g['rg'];hz=g['hz']
    def tick(): t=tt(.05);return bp(rg.normal(size=len(t)),2500,6000)*np.exp(-90*t)
    def clock(n=4,gap=.5): x=np.zeros(int(n*gap*SR)+2400)
    def clockrun(n=4,gap=.5):
        x=np.zeros(int(n*gap*SR)+int(.06*SR))
        for i in range(n): k=tick()*(1 if i%2==0 else .6);s=int(i*gap*SR);x[s:s+len(k)]+=k
        return x
    def rip(): t=tt(.45);return bp(rg.normal(size=len(t)),800,6000)*(np.abs(np.sin(t*90))**.3)*np.minimum(1,t/.03)*np.exp(-5*t)
    def flip(): t=tt(.18);return bp(rg.normal(size=len(t)),1500,7000)*np.exp(-22*t)*np.minimum(1,t/.01)
    def stamp(): return g['thud']()+.4*flip()[:int(.35*SR)].__array__() if False else g['thud']()
    def bell(): return sum(g['ding'](m)*a for m,a in((76,1),(83,.5),(88,.3)))
    def sleigh(): t=tt(1.2);x=np.zeros(len(t))
    def jingle():
        x=np.zeros(int(1.3*SR))
        for i in range(14): k=g['ding'](96+rg.integers(-2,3))[:int(.25*SR)]*.35;s=int(i*.08*SR);x[s:s+len(k)]+=k[:len(x)-s]
        return x
    def horn(): t=tt(1.3);f=hz(45);return lp(np.tanh(2*sum(np.sin(6.283*f*h*t)/h for h in(1,2,3,4))),900)*np.minimum(1,t/.15)*np.minimum(1,(1.3-t)/.3)
    def waves(): t=tt(2.2);return lp(rg.normal(size=len(t)),700)*(.5+.5*np.sin(t*2.6-1.5))*np.minimum(1,t/.4)*np.minimum(1,(2.2-t)/.6)
    def sizzle(): t=tt(1.2);return bp(rg.normal(size=len(t)),3000,9000)*(.6+.4*rg.random(len(t)))*np.minimum(1,t/.1)*np.minimum(1,(1.2-t)/.3)
    def ac(): t=tt(1.6);return (lp(rg.normal(size=len(t)),400)+.3*np.sin(6.283*120*t))*np.minimum(1,t/.2)*np.minimum(1,(1.6-t)/.4)
    def engine(d=2.5): t=tt(d);f=38+6*np.sin(t*.8);ph=np.cumsum(f)/SR;return lp(np.tanh(3*np.sin(6.283*ph)),500)*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.5)
    def phone(): t=tt(.35);return (np.sin(6.283*1320*t)+np.sin(6.283*1760*t))*.5*np.exp(-9*t)
    def chop(): t=tt(.3);return g['thud']()[:len(t)]*1.2+bp(rg.normal(size=len(t)),1200,4000)*np.exp(-40*t)
    def sun(): t=tt(1.4);return sum(np.sin(6.283*hz(m)*t) for m in(72,76,79,84))/4*np.minimum(1,t/.4)*np.exp(-1.5*t)
    def typing(): return clockrun(6,.07)
    return dict(tick=tick,clock=clockrun,rip=rip,flip=flip,stamp=g['thud'],bell=bell,jingle=jingle,horn=horn,waves=waves,
        sizzle=sizzle,ac=ac,engine=engine,phone=phone,chop=chop,sun=sun,pop=g['pop'],ding=g['ding'],boom=g['boom'],
        coin=g['coin'],whoosh=g['whoosh'],wood=g['wood'],typing=typing)
# cues: (word to find, nth occurrence, sound, gain, offset s)
CUES={
'xmas':[('Christmas',1,'jingle',.10,0),('December',1,'flip',.12,0),('Cute',1,'boom',.07,0),('argument',1,'stamp',.10,0),('Caesar',1,'stamp',.12,0),
 ('perfect',1,'ding',.06,0),('twist',1,'boom',.08,0),('eleven',1,'clock',.10,0),('cares',1,'pop',.08,0),('added',1,'typing',.08,0),('drifted',1,'whoosh',.07,-.2),
 ('vacation',1,'coin',.07,0),('Gregory',1,'bell',.09,0),('deleted',1,'rip',.12,0),('October',1,'flip',.12,0),('15th',1,'flip',.12,0),('bed',1,'pop',.08,0),
 ('waking',1,'boom',.06,0),('Halloween',1,'pop',.09,0),('refused',1,'stamp',.13,0),('1752',1,'flip',.10,0),('Russia',3,'stamp',.10,0),('thirteen',1,'rip',.12,0),
 ('travel',1,'whoosh',.09,-.1),('never',1,'boom',.07,0),('January',1,'jingle',.09,0),('early',2,'jingle',.09,0)],
'nordic':[('Finland',1,'pop',.10,0),('no',1,'boom',.08,0),('word',1,'typing',.08,0),('less',1,'whoosh',.06,-.1),('Norway',1,'pop',.10,0),('Sweden',1,'pop',.10,0),('Denmark',1,'pop',.10,0),
 ('it',1,'stamp',.08,0),('Viking',1,'horn',.09,0),('languages',1,'pop',.08,0),('chatting',1,'pop',.07,0),('joke',1,'ding',.07,0),('Finland',2,'boom',.07,0),
 ('Swedish',1,'stamp',.09,0),('Estonian',1,'pop',.09,0),('Hungarian',1,'pop',.09,0),('twist',1,'boom',.09,0),('Iceland',1,'pop',.09,0),('Atlantic',1,'waves',.08,0),
 ('Nordic',1,'coin',.08,0),('Finland',4,'pop',.09,0),('Iceland',2,'pop',.09,0),('bonus',1,'coin',.07,0),('Greenland',1,'pop',.10,0),('Faroe',1,'pop',.10,0),('Denmark',2,'whoosh',.07,-.1),
 ('Åland',1,'pop',.10,0),('twist',2,'boom',.09,0),("isn't",2,'stamp',.10,0),('slice',1,'chop',.10,0),('not',1,'stamp',.09,0),('not',2,'stamp',.09,0),('no',2,'boom',.09,0)],
'detroit':[('south',1,'whoosh',.08,-.1),('Canada?',1,'boom',.08,0),('backwards,',1,'pop',.07,0),('north.',1,'pop',.08,0),('Windsor,',1,'pop',.09,0),
 ('south',2,'stamp',.10,0),('River.',1,'waves',.07,0),('bends,',1,'whoosh',.06,-.1),('Detroit."',1,'stamp',.10,0),('song',1,'ding',.07,0),('Canada.',2,'boom',.08,0),
 ('weirder.',1,'boom',.08,0),('Middle',1,'pop',.10,0),('Chicago.',1,'pop',.09,0),('Rome.',1,'ding',.08,0),('Minneapolis.',1,'pop',.09,0),('north…',1,'whoosh',.06,-.1),('south.',1,'stamp',.11,0)],
'arizona':[('clocks',1,'clock',.11,0),('March',1,'flip',.11,0),('bother',1,'boom',.07,0),('hot',1,'sizzle',.07,0),('1967',1,'flip',.11,0),('saving',1,'tick',.12,0),
 ('desert',1,'whoosh',.07,-.1),('sun',1,'sun',.07,0),('heat',1,'sizzle',.06,0),('conditioning',1,'ac',.07,0),('1968',1,'flip',.11,0),('opted',1,'stamp',.12,0),('same',1,'clock',.09,0),
 ('Denver',1,'pop',.10,0),('Los',1,'pop',.10,0),('move',1,'stamp',.09,0),('around',1,'clock',.08,0),('weirder',1,'boom',.08,0),('Navajo',1,'whoosh',.07,-.1),('clocks',2,'tick',.11,0),
 ('Hopi',1,'pop',.10,0),("doesn't",3,'wood',.10,0),('inside',1,'pop',.08,0),('inside',2,'pop',.08,0),('drive',1,'engine',.06,0),('phone',1,'phone',.08,0),('four',1,'phone',.08,.25),
 ('leaving',1,'phone',.07,0),('trip',1,'boom',.06,0),('speedrun',1,'whoosh',.09,-.1),('forward',1,'tick',.10,0),('put',1,'stamp',.10,0)],
}
def place(s,ns,vid,lines,dur):
    S=build(ns);W=[(re.sub(r"[^\w'Åå]","",w['w']).lower(),w['t0']) for l in lines for w in l['words']]
    for word,n,snd,gain,off in CUES.get(vid,[]):
        if not snd: continue
        hits=[t for w,t in W if w==word.lower().replace('.','')]
        if len(hits)>=n: s.add(S[snd](),max(0,hits[n-1]+off),gain)
        else: print('cue miss',vid,word,n)
