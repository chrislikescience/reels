
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=44100;N=int(15.6*SR);r=np.random.default_rng(1);X=np.zeros((N,2))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x);e=lambda d:np.arange(int(d*SR))/SR;nz=lambda x:x/(np.abs(x).max()+1e-9)
def put(x,t,g,p=0.):
    i=max(0,int(t*SR));x=x[:N-i];X[i:i+len(x),0]+=x*g*np.sqrt(1-p);X[i:i+len(x),1]+=x*g*np.sqrt(1+p)
def cut(t,up):
    a=e(.34);x=nz(bp(r.standard_normal(len(a)),500,5200)*(a/.34)**3);put(x,t-.34,.55,-.3 if up else .3);b=e(.7);put(nz(bp(r.standard_normal(len(b)),120,1500)*np.exp(-b*7)),t,.5);put(np.sin(2*np.pi*(52*b+5*(1-np.exp(-b*16))))*np.exp(-b*6),t,.75)
for t,u in((1.75,1),(5.45,0),(8.7,1),(11.95,0),(15.6,1)): cut(t,u)
def pop(t,f=520,g=.3,p=0.): a=e(.13);put(np.sin(2*np.pi*(f*a+f*2.2*a*a))*np.exp(-a*32),t,g,p)
for t,f,p in((.72,560,-.2),(.86,700,.2),(1.95,420,-.3),(2.15,520,.3),(2.7,620,0),(3.75,480,-.4),(4.2,600,.4),(5.75,430,-.4),(5.95,540,.4),(12.6,620,-.3),(13.5,480,.4),(13.7,700,.4)): pop(t,f,.3,p)
a=e(1.1);put(nz(sum(np.sin(2*np.pi*f*a) for f in(660,990,1320))*np.exp(-a*3)),3.35,.10)
a=e(.6);put(nz(bp(r.standard_normal(len(a)),700,6000)*np.sin(np.pi*a/.6)**2),7.5,.4);put(np.sin(2*np.pi*(180*a+260*a*a))*np.exp(-a*4),7.55,.3);put(np.sin(2*np.pi*60*a)*np.exp(-a*9),8.05,.5)
def rip(t,d,g): a=e(d);am=(r.random(len(a)//260+2)>.35).repeat(260)[:len(a)]*.8+.2;put(nz(bp(r.standard_normal(len(a)),1800,9000)*am*np.linspace(.4,1,len(a))),t,g)
rip(9.45,.32,.3);a=e(.5);put(nz(np.sign(np.sin(2*np.pi*17*a))*np.sin(2*np.pi*140*a)*(a/.5)),10.05,.22);a=e(.25);put(np.sin(2*np.pi*75*a)*np.exp(-a*18),10.12,.7);rip(10.55,.62,.6);put(nz(bp(r.standard_normal(int(.5*SR)),200,3500)*np.sin(np.pi*e(.5)/.5)**2),10.75,.5,.3)
import random;_q=random.Random(5);[(_q.uniform(-1,1),_q.uniform(-1,1)) for _ in range(46)]
for i in range(11):
    t0=12.35+i*.27+_q.uniform(-.05,.05);dx=_q.uniform(-210,230);_q.uniform(0,1);_q.choice([1,2,3,4,5]);a=e(.28);put(np.sin(2*np.pi*(900*a+1500*a*a))*a*3.5,t0,.045,dx/400);a=e(.9);put(nz(bp(r.standard_normal(len(a)),60,900)*np.exp(-a*8)),t0+.28,.34,dx/400);put(nz(bp(r.standard_normal(len(a)),3000,9000)*(r.random(len(a))>.985)*np.exp(-a*3)),t0+.36,.12,dx/400)
for k in range(8): a=e(.03);put(nz(r.standard_normal(len(a))*np.exp(-a*220)),13.8+k*.22,.12,.4)
t=np.arange(N)/SR;pad=sum(np.sin(2*np.pi*f*t+i)*(.6+.4*np.sin(t*.7+i)) for i,f in enumerate((110,164.8,220,277.2)));X+=(nz(pad)*.045)[:,None]
X=np.tanh(X*1.05);X[-200:]*=np.linspace(1,0,200)[:,None];sf.write('snd.wav',X/np.abs(X).max()*.88,SR)
