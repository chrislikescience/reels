import numpy as np,json,soundfile as sf,subprocess,sys
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
SR=48000;rg=np.random.default_rng(4)
def bp(x,lo,hi,o=2):
    return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def tt(d): return np.arange(int(d*SR))/SR
def hz(m): return 440*2**((m-69)/12)
class Mix:
    def __init__(s,d): s.n=int(d*SR);s.b=np.zeros((s.n,2))
    def add(s,x,t,g=1,pan=0):
        i=int(t*SR)
        if i<0: x=x[-i:];i=0
        x=x[:max(0,s.n-i)];s.b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.414;s.b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.414
def pluck(m,d=.5,br=1.): t=tt(d);f=hz(m);return (np.sin(6.283*f*t)+.45*br*np.sin(12.566*f*t)*np.exp(-9*t)+.2*br*np.sin(18.85*f*t)*np.exp(-16*t))*np.exp(-6.5*t)*np.minimum(1,t/.004)
def bass(m,d=.4): t=tt(d);f=hz(m);return np.tanh(1.6*np.sin(6.283*f*t))*np.exp(-4*t)*np.minimum(1,t/.006)
def pad(ms,d): t=tt(d);x=sum(np.sin(6.283*hz(m)*(1+q)*t+i) for i,m in enumerate(ms) for q in(-.002,.002));return lp(x,1400)*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)/len(ms)
def kick(): t=tt(.28);return np.sin(6.283*(48*t+26*(1-np.exp(-28*t))/7))*np.exp(-13*t)
def hat(): t=tt(.06);return bp(rg.normal(size=len(t)),7000,14000)*np.exp(-70*t)
def snap(): t=tt(.13);return bp(rg.normal(size=len(t)),1300,5000)*np.exp(-34*t)
def pop(f=500): t=tt(.12);return np.sin(6.283*(f*t+f*3.*t*t))*np.exp(-32*t)*np.minimum(1,t/.002)
def whoosh(d=.7):
    t=tt(d);x=rg.normal(size=len(t));e=np.sin(np.pi*t/d)**2;return (bp(x,300,1200)*(1-t/d)+bp(x,900,4000)*(t/d))*e
def wood(f=900): t=tt(.12);return (np.sin(6.283*f*t)+.6*np.sin(6.283*f*2.7*t))*np.exp(-48*t)
def boom(): t=tt(1.4);return (np.sin(6.283*(38*t+20*(1-np.exp(-9*t))/3))*np.exp(-3*t)+.25*lp(rg.normal(size=len(t)),300)*np.exp(-6*t))
def ding(m=88): t=tt(1.2);f=hz(m);return (np.sin(6.283*f*t)+.4*np.sin(6.283*2.76*f*t)*np.exp(-5*t))*np.exp(-4*t)
def coin(): return np.concatenate([ding(83)[:int(.07*SR)],ding(88)])
def thud(): t=tt(.35);return np.sin(6.283*(70*t))*np.exp(-16*t)+.5*lp(rg.normal(size=len(t)),900)*np.exp(-26*t)
def fin(name,m,vo,sfx,V,duck=.42):
    v,_=sf.read(vo);v=resample_poly(v,2,1);v=v/np.sqrt(np.mean(v[np.abs(v)>.02]**2))*.14
    v=np.pad(v,(0,max(0,m.n-len(v))))[:m.n]
    env=np.sqrt(np.maximum(0,lp(v**2,5,1)));g=1-(1-duck)*np.clip(env/.05,0,1)
    out=m.b*g[:,None]+sfx.b+v[:,None];out=np.tanh(out*1.15)/1.05
    sf.write(name+'.wav',out,SR)
    subprocess.run(f'ffmpeg -v error -y -i {V} -i {name}.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart {name}_final.mp4',shell=True,check=True)
which=sys.argv[1]
if which=='map':
    D=json.load(open('map.json'));T={l['id']:l for l in D['lines']};a=lambda i:T[i]['t0'];e=lambda i:T[i]['t1'];d=D['dur'];m,s=Mix(d),Mix(d)
    def w(i,k): return next(x['t0'] for x in T[i]['words'] if x['w'].strip('.,?!').lower()==k)
    bpm=104;b=60/bpm;ch=[(45,[57,60,64,69]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,67])];t=0;i=0
    q0,q1=a('late')+1.2,a('last')+1.6
    while t<d:
        r,c=ch[(i//8)%4];quiet=q1-.0<t<a('sided')+.35
        if i%8==0: m.add(pad([x for x in c],b*4.2),t,.035 if not quiet else .02)
        if not quiet:
            m.add(pluck(c[[0,2,1,3,2,1,3,2][i%8]]+12,.45,.8),t,.05,.3*(-1)**i)
            if i%4==0: m.add(kick(),t,.2);m.add(bass(r-12 if r>43 else r,.5),t,.11)
            if i%4==2 and t>a('russia'): m.add(snap(),t,.055)
            if t>a('russia'): m.add(hat(),t,.03,.2)
        t+=b/2;i+=1
    for x in (a('touch')-.15,a('notouch')+.1,a('russia')+.1,a('britain')-.1,a('nosell')-.1,a('deal')+.1,e('deal')-1.4,a('canada'),a('gold')+.2,a('trib'),a('end')+.3): s.add(whoosh(.8),x,.11)
    s.add(whoosh(1.1),a('crimea')-.1,.16);s.add(boom(),.0,.22);s.add(boom(),a('crimea')+1.0,.3);s.add(boom(),e('deal')-.35,.28);s.add(boom(),a('sided')+.35,.3)
    for x,f in ((a('why')+.25,620),(w('far','expensive'),430),(w('far','impossible'),380),(a('nosell')+.75,520),(w('canada','became')-.1,500),(w('canada','july'),640),(a('late'),760),(w('gold','klondike')-.2,600),(w('gold','strip'),520),(w('end','britain')-.15,520),(w('end','britain')+.25,700)): s.add(pop(f),x,.16)
    for k in range(3): s.add(pop(560+k*70),a('us3')+k*.16,.17)
    for k in range(2): s.add(pop(430-k*50),a('ca2')+k*.2,.17)
    x=w('nosell',"wasn't");s.add(thud(),x+.05,.2);s.add(thud(),x+.2,.22)
    x=w('deal','seven')-.1
    for k in range(16): s.add(wood(1500+k*40),x+k*.08,.035)
    s.add(coin(),x+1.3,.1);s.add(coin(),w('acre','two')-.05,.1);s.add(ding(93),w('gold','klondike')-.1,.06)
    fin('map',m,'map_vo.wav',s,'map_v.mp4')
else:
    D=json.load(open('town.json'));T={l['id']:l for l in D['lines']};a=lambda i:T[i]['t0'];e=lambda i:T[i]['t1'];d=D['dur'];m,s=Mix(d),Mix(d)
    w=lambda i,k:next(x['t0'] for x in T[i]['words'] if k in x['w'].lower())
    tap=[e('twice')+.12,e('twice')+.5];tap2=[d-2.6+.55,d-2.6+.95] if 0 else [e('fin2')+.55,e('fin2')+.95]
    stop=a('stopped')+.40;run=e('cases')+.25
    def tune(t0,t1,bpm,g,busy=True):
        b=60/bpm;t=t0;i=0;ch=[(48,[60,64,67,72]),(45,[57,60,64,69]),(41,[60,65,69,72]),(43,[59,62,67,71])];mel=[76,None,79,76,74,None,72,None,74,None,77,74,72,None,71,None]
        while t<t1-.05:
            r,c=ch[(i//8)%4]
            if i%4==0: m.add(bass(r-12 if r>45 else r,.35),t,.10*g)
            if i%2==1: [m.add(pluck(n,.28,1.2),t,.045*g,.25) for n in c[1:]]
            n=mel[i%16]
            if n and busy: m.add(pluck(n+12,.4,.7),t,.05*g,-.3)
            if busy: m.add(hat(),t,.022*g);(i%4==2) and m.add(snap(),t,.05*g)
            t+=b/2;i+=1
    tune(.05,a('taps')-.1,126,1);tune(a('taps')-.1,tap[0]-.35,126,.6,False);tune(a('by'),a('friday')-.2,112,.9);tune(a('friday')-.1,stop-.5,138,.85)
    tune(run,a('fin')-.2,168,1.2);tune(a('fin')+.2,e('fin2')-.1,84,.5,False)
    def engine(t0,t1,g0,g1,pan0=0):
        n=tt(t1-t0);f=62+6*np.sin(n*3);x=np.tanh(2*np.sin(6.283*np.cumsum(f)/SR))*.5+lp(rg.normal(size=len(n)),240)*1.1;s.add(x*(g0+(g1-g0)*(n/n[-1])**2)*np.minimum(1,n/.1)*np.minimum(1,(n[-1]-n)/.15),t0,1,pan0)
    engine(0,3.75,.02,.10,-.3);engine(a('except'),tap[0],.01,.05,-.4);engine(tap[0],a('crazy')-.15,.06,.01);engine(a('friday'),stop,.015,.10,-.2);engine(stop,a('looked'),.018,.018,-.3);engine(run,tap2[1]+.2,.02,.02,-.4);engine(tap2[1]+.2,d,.04,.08,-.4)
    n=tt(.75);s.add((np.sin(6.283*(1900*n-260*n*n))*.4+bp(rg.normal(size=len(n)),1500,3600)*.5)*np.sin(np.pi*n/.75)**1.2,stop-.62,.10)
    def hiss(d=.5): n=tt(d);return bp(rg.normal(size=len(n)),2500,9000)*np.exp(-5*n)*np.minimum(1,n/.02)
    s.add(hiss(.7),stop,.13);s.add(hiss(.5),a('driver')-.65,.14);s.add(thud(),a('driver')-.3,.1);s.add(hiss(.5),tap2[0]-1.0,.1);s.add(thud(),tap2[0]-.62,.12)
    for x in tap+tap2: s.add(wood(780),x,.30);s.add(wood(1150),x,.12)
    for x in (w('walt','two'),w('walt','taps')+.1): s.add(wood(900),x,.16)
    s.add(thud(),w('bell','drops')+.33,.42);s.add(whoosh(.35),w('bell','drops')+.02,.1)
    for x,f in ((a('babies')-.08,620),(a('dogs')-.06,520)): s.add(pop(f),x,.13)
    n=tt(.16);bark=lambda f:np.tanh(3*np.sin(6.283*(f*n-500*n*n)))*np.sin(np.pi*n/.16)*.6+bp(rg.normal(size=len(n)),500,2500)*np.sin(np.pi*n/.16)*.3
    s.add(bark(420),a('dogs')+.62,.12);s.add(bark(400),a('dogs')+.84,.11)
    for k,t in enumerate([x['t0'] for x in T['up']['words']]): s.add(pop([700,560,560][k]),t,.12)
    for x in (a('prac')-.1,a('week')-.05,a('up')-.15): s.add(whoosh(.3),x,.09)
    s.add(boom(),a('cases')+.3,.16);s.add(ding(84),a('waved')+.35,.07)
    for k in range(46): s.add(thud()*(.6+.4*rg.random()),run+.1+k*.047+rg.random()*.02,.07*(1-k/70),rg.random()-.5)
    n=tt(2.2);wind=bp(rg.normal(size=len(n)),250,700)*np.sin(np.pi*n/2.2);s.add(wind,e('fin2')-.3,.05)
    # birds
    for x in (a('never')+.9,e('fin2')+.1):
        for k in range(3): n=tt(.09);s.add(np.sin(6.283*(3100*n+5000*n*n))*np.sin(np.pi*n/.09),x+k*.15,.035,.5)
    fin('town',m,'town_vo.wav',s,'town_v.mp4')
