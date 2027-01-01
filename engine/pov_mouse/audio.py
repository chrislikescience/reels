import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
import soundfile as sf
SR=44100;FPS=24;N=int(1152/FPS*SR);t=np.arange(N)/SR;rg=np.random.default_rng(3)
F=t*FPS+1
def env(k): x,y=zip(*k);return np.interp(F,x,y)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2): return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
def hp(x,a,o=2): return sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
noise=lambda n=N:rg.standard_normal(n)
def nz(x): return x/(np.abs(x).max()+1e-9)
def wob(rate,amt): 
    n=int(48*rate)+3;return np.interp(t,np.arange(n)/rate,rg.standard_normal(n))*amt
def buzz(f0,seed=0):
    ph=2*np.pi*np.cumsum(f0)/SR+seed;x=sum(np.sin(k*ph+k*seed)/k**1.05 for k in range(1,15));return x*(1+.35*np.sin(ph/2))
L=np.zeros(N);R=np.zeros(N)
def add(x,g=1,pan=0):
    global L,R;L+=x*g*np.sqrt((1-pan)/2)*1.414;R+=x*g*np.sqrt((1+pan)/2)*1.414
def put(x,f,g=1,pan=0):
    i=int((f-1)/FPS*SR);x=x[:max(0,N-i)];y=np.zeros(N);y[i:i+len(x)]=x;add(y,g,pan)
def ev(d): return np.arange(int(d*SR))/SR
def whoosh(d=.45,a=300,b=2600):
    e=ev(d);x=bp(noise(len(e)),a,b);return nz(x*np.sin(np.pi*(e/d)**.7)**2)
def tick(v=1,a=700,b=4200,dec=90): e=ev(.07);return nz(bp(noise(len(e)),a,b)*np.exp(-e*dec))*v
def thud(f0=60,dec=12,d=.5): e=ev(d);return nz(np.sin(2*np.pi*(f0*e+6*(1-np.exp(-e*25))))*np.exp(-e*dec)+.5*lp(noise(len(e)),700)*np.exp(-e*dec*1.6))
def squeak(f0,d=.09): e=ev(d);ph=2*np.pi*(f0*e+f0*1.2*e*e*(1-e/d));return np.sin(ph)*np.sin(np.pi*e/d)**2
def rustle(d,a=1800,b=8000): e=ev(d);g=np.repeat(rg.random(int(d*60)+2)**3,SR//60+1)[:len(e)];return nz(bp(noise(len(e)),a,b)*lp(g,60)*np.sin(np.pi*e/d)**.6)
def strings(d,fs,rise=2.6): e=ev(d);return nz(sum(np.sin(2*np.pi*f*e*(1+.015*e)) for f in fs)*(e/d)**rise*(1+.4*np.sin(2*np.pi*11*e)))

M=dict(np.load('/tmp/pc/path.npz'));V=np.r_[0,np.linalg.norm(np.diff(M['P'],axis=0),axis=1)];V[V>15]=0
room=env([(1,.0),(186,.05),(194,1),(984,1),(990,.25),(1060,.2),(1066,0),(1152,0)])
hum=sum(np.sin(2*np.pi*f*t)*a for f,a in((60,1),(120,.6),(180,.25),(240,.12)))*(1+.05*np.sin(2*np.pi*.7*t));add(nz(hum)*room,.045,-.4);add(nz(lp(noise(),350))*room,.05)
k=0
for f in np.arange(192,984,24.):       # kitchen clock
    e=ev(.06);put(nz((np.sin(2*np.pi*2100*e)+.6*np.sin(2*np.pi*3350*e))*np.exp(-e*110)),f,.05 if f<664 or f>745 else .12,.35 if k%2 else .25);k+=1
wallm=env([(1,1),(186,1),(192,0),(984,0),(990,1),(1152,1)]);add(nz(lp(noise(),180))*wallm,.06)
def feet(a,b,stride,g,lo,hi,dec):
    d=0
    for i in range(a,b):
        d+=V[i]
        if d>stride/2: d-=stride/2;put(tick(1,lo,hi,dec),i+1,g,rg.choice([-.35,.35]))
def nails(a,b,stride,g):
    d=0
    for i in range(a,b):
        d+=V[i]
        if d>stride/2: d-=stride/2;e=ev(.04);put(nz((np.sin(2*np.pi*rg.uniform(2600,3600)*e)+bp(noise(len(e)),2000,8000))*np.exp(-e*170)),i+1,g,rg.choice([-.35,.35]))
feet(0,122,2.1,.16,900,5000,60);feet(122,190,6.0,.26,300,2600,70);nails(122,190,6.0,.06);nails(190,300,5.2,.12);feet(190,300,5.2,.07,300,1800,60);feet(300,398,5.2,.20,350,2600,40);feet(400,436,2.6,.10,300,1800,60);feet(436,560,2.2,.12,250,1400,55);feet(799,955,6.5,.26,150,1100,38);nails(786,798,6.5,.14);nails(956,985,6.5,.16);feet(986,1020,2.4,.16,200,1500,50);feet(1062,1100,2.1,.15,900,5000,60)
for f in (34,52,68,84,96,106,112): put(rustle(.55,1500,9000),f,.15,rg.uniform(-.5,.5))
put(rustle(1.0,1200,9000),97,.36);put(whoosh(.9,200,3000),112,.25)
for f in (8,13,40,61): put(squeak(rg.uniform(3800,5200)),f,.06,.5)
put(whoosh(.6,150,1500),150,.2);put(rustle(.5,2500,9000),146,.07);put(whoosh(.9,200,4000),180,.32)
pad=sum(np.sin(2*np.pi*f*t)*a for f,a in((98,1),(146.8,.7),(220,.35),(293.7,.22)));add(nz(lp(pad,700))*env([(1,0),(190,0),(210,1),(250,.5),(300,0),(1152,0)]),.12)
for f in np.arange(304,394,8.9): put(rustle(.3,500,4200),f,.13,rg.uniform(-.4,.4))       # fabric straining
for f in (322,349,371): e=ev(.25);put(nz(bp(noise(len(e)),300,1600)*np.repeat(rg.random(40),SR//100)[:len(e)]*np.sin(np.pi*e/.25)),f,.10)
f=392
while f<498: put(tick(1,1500,7000,170),f,.05+.10*(f-392)/106,.5);f+=3*rg.uniform(.5,1.3)
e=ev(3.4);put(nz(lp(sum(np.sin(2*np.pi*f*e) for f in(46,49,69)),400)*(e/3.4)**1.5),432,.40);put(strings(1.3,(622,659,698)),480,.10)
e=ev(.8);put(nz(hp(noise(len(e)),2600)*np.exp(-e*5)*np.clip(e*40,0,1)),505,.34,.4);put(thud(50,9),504,.55);put(whoosh(.4,400,4000),530,.5,.5);put(thud(90,18),531,.3,.5)
put(rustle(.4,300,1500),569,.2);e=ev(.12);put(nz(np.sin(2*np.pi*(420*e-900*e*e))*np.exp(-e*30)+.5*bp(noise(len(e)),300,1800)*np.exp(-e*40)),582,.32)
f=594
while f<664:
    if (f//22)%3!=2: put(tick(1,500,3800,rg.uniform(50,110)),f,rg.uniform(.10,.22),rg.uniform(-.2,.2))
    f+=rg.uniform(2.4,3.6)
def heart(a,b,s0,s1,g):
    f=a
    while f<b:
        for o,q in((0,1),(3.2,.7)): e=ev(.3);put(np.sin(2*np.pi*(50*e+4*np.exp(-e*30)))*np.exp(-e*13),f+o,g*q)
        f+=s0+(s1-s0)*(f-a)/(b-a)
def growl(d,f0=62): e=ev(d);ph=2*np.pi*np.cumsum(f0*(1+.12*np.sin(2*np.pi*1.3*e)))/SR;x=sum(np.sin(k*ph)/k**.7 for k in range(1,22))*(1+.8*np.sin(2*np.pi*23*e));return nz(bp(x,90,1500)*np.sin(np.pi*np.clip(e/d,0,1))**.6)
def hiss(d=.7): e=ev(d);return nz(bp(noise(len(e)),2200,10000)*np.clip(e*25,0,1)*np.exp(-e*3.5))
def yowl(d=.75,f0=430):
    e=ev(d);f=f0*(1+.75*np.sin(np.pi*np.clip(e/d,0,1))**.8)*(1+.02*np.sin(2*np.pi*27*e));ph=2*np.pi*np.cumsum(f)/SR;x=sum(np.sin(k*ph)/k*(1+.8*(k in(3,4,5))) for k in range(1,12))+.25*bp(noise(len(e)),1500,6000);return nz(x*np.clip(e*14,0,1)*np.clip((d-e)*9,0,1))
heart(668,742,15,8,.75);e=ev(3.0);put(nz(lp(sum(np.sin(2*np.pi*f*e*(1+.02*e)) for f in(41,43.5,61.5,65)),300)*(e/3.0)**2),670,.65);put(strings(2.9,(587,622,880,932),3.2),674,.17);put(growl(1.9),690,.30);put(thud(70,16),711,.35,.3);put(thud(70,16),725,.42,-.1);put(yowl(.55),730,.42);put(hiss(.6),735,.30);put(whoosh(.5,80,3000),733,.7)
put(thud(44,6,.9),743,1.25);put(rustle(.5,300,3000),743,.45)
for f,g_ in((744,.30),(747.5,.18),(750,.11),(752,.07)):
    e=ev(.5);put(nz(sum(np.sin(2*np.pi*q*e)*np.exp(-e*r) for q,r in((1870,14),(3120,20),(4710,28)))),f,g_,.5)
put(whoosh(1.3,200,3500),749,.42);put(thud(58,9),784,.9);heart(792,980,8,7,.38);br=env([(1,0),(788,0),(800,1),(985,1),(990,1.5),(1030,1.3),(1060,.6),(1066,0),(1152,0)])*np.clip(np.sin(2*np.pi*3.2*t),0,1)**1.5;add(nz(bp(noise(),900,3800))*br,.055)
for f in np.arange(800,955,4.1): put(rustle(.22,500,4200),f+rg.uniform(-1,1),rg.uniform(.06,.16),rg.uniform(-.8,.8))
put(thud(130,16,.35),822,.45,.6);put(rustle(.8,400,2500),823,.2,.7);e=ev(6);put(nz(lp(sum(np.sin(2*np.pi*f*e*(1+.01*e)) for f in(55,58.3,82.5,87.4)),420)*(1+.6*np.sign(np.sin(2*np.pi*4.0*e)))*np.sin(np.pi*e/6)**.5),800,.34)
for f in(850,856.5,863): put(thud(62,13,.4),f,.30+.05*(f-850),.1)
put(growl(.9,70),848,.28);put(yowl(.6,500),860,.45);put(hiss(.8),866,.36)
for f,p in((869,.2),(940,.5)): put(whoosh(.45,80,2500),f-8,.8,p);put(thud(42,6,.9),f,1.3,p*.4);put(rustle(.8,250,3000),f+1,.55,p);put(rustle(.35,2000,9000),f+12,.25,p)
put(whoosh(.7,80,900),896,.5,.3);put(thud(60,12),921,.5,.7);put(growl(.7,75),926,.3,.6);put(yowl(.45,560),936,.34,.6);put(hiss(.7),948,.3,.6);put(whoosh(.5,200,2500),978,.4)
put(whoosh(.4,100,1600),1009,.6);put(thud(48,8),1016,1.05)
for j in range(4): e=ev(.7);put(nz(bp(noise(len(e)),900+500*j,1600+900*j)*np.sin(np.pi*e/.7)),1019+j*.4,.32,(-.3,-.1,.1,.3)[j])
put(rustle(.9,1500,8000),1020,.35);put(whoosh(.5,100,1200),1032,.4);put(growl(.9,58),1040,.34);heart(996,1060,8,15,.6)
warm=env([(1,0),(1062,0),(1080,1),(1138,1),(1152,0)]);pad=sum(np.sin(2*np.pi*f*t)*a for f,a in((196,1),(246.9,.8),(293.7,.8),(392,.4)));add(nz(lp(pad,900))*warm*(1+.1*np.sin(2*np.pi*.6*t)),.085)
for f in(1072,1077,1101,1108,1124,1128,1139): put(squeak(rg.uniform(3600,5000)),f,.075,rg.uniform(-.5,.5))
for f in np.arange(1129,1150,2.6): put(tick(1,600,4200,90),f,.12,.3)
mf=env([(1,1),(120,1),(186,.8),(193,0),(984,0),(990,1),(1152,.7)])
for ch in('L','R'): x=globals()[ch];globals()[ch]=x*(1-mf)+(lp(x,3400)*1.1)*mf
ir=np.exp(-ev(.35)*13)*noise(int(.35*SR));ir/=np.sqrt((ir**2).sum());ir2=np.exp(-ev(.7)*7)*noise(int(.7*SR));ir2/=np.sqrt((ir2**2).sum());X=np.stack([L,R],1);wet=np.stack([fftconvolve(X[:,i],np.roll(ir,i*300))[:N] for i in(0,1)],1);w2=np.stack([fftconvolve(X[:,i],np.roll(ir2,i*500))[:N] for i in(0,1)],1);X=X+.14*wet*mf[:,None]+.11*w2*(1-mf)[:,None]
X=hp(X.T,32).T;X=np.tanh(X/np.percentile(np.abs(X),99.7)*.85);fi=np.clip(t/.25,0,1)*np.clip((48-t)/.35,0,1);X*=fi[:,None]*.9;sf.write('mix.wav',X,SR);print(X.shape,20*np.log10(np.sqrt((X**2).mean())))
print([round(float(20*np.log10(np.sqrt((X[int(a/24*SR):int((a+48)/24*SR)]**2).mean())+1e-9)),1) for a in range(0,1152,48)])
