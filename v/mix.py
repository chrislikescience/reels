# mix.py VID key bpm -> VID_final.mp4  (voice + own music at ~20% + light sfx)
import sys,json,numpy as np,soundfile as sf,subprocess
sys.path.insert(0,'.');src=open('audio.py').read();exec(src[:src.index("def fin(")])
vid=sys.argv[1];import os;MUSIC=os.environ.get('MUSIC','/mnt/user-data/uploads/e3d18f07-Cornfield_Chase___Hans_Zimmer.mp3');MSTART=float(sys.argv[2]) if len(sys.argv)>2 else 0
D=json.load(open(f'v/{vid}.json'));d=D['dur'];m=Mix(d);s=Mix(d)
v,sr=sf.read(f'v/{vid}_vo.wav');
if sr!=SR: v=resample_poly(v,SR,sr)
v=v/np.sqrt(np.mean(v[np.abs(v)>.02]**2))*.14;v=np.pad(v,(0,max(0,m.n-len(v))))[:m.n]
# user's track as the music bed, looped if short, faded at the end
import subprocess as _sp
mu=np.frombuffer(_sp.run(['ffmpeg','-v','error','-i',MUSIC,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
st=int(MSTART*SR);mu=mu[st:]
while len(mu)<m.n: mu=np.concatenate([mu,mu])
mu=mu[:m.n];fo=int(1.5*SR);mu[-fo:]*=np.linspace(1,0,fo)[:,None];mu[:int(.3*SR)]*=np.linspace(0,1,int(.3*SR))[:,None]
m.b[:]+=mu
import importlib.util;sp=importlib.util.spec_from_file_location('sfx','v/sfx.py');X=importlib.util.module_from_spec(sp);sp.loader.exec_module(X)
X.place(s,globals(),vid,D['lines'],d)
import os as _o
if _o.path.exists(f'v/{vid}_moves.json'):
    for t0,kind in json.load(open(f'v/{vid}_moves.json')):
        if kind=='crash': s.add(whoosh(.45),t0-.3,.09);s.add(boom()[:int(.6*SR)],t0,.05)
        elif kind=='cloud': s.add(whoosh(1.4),t0-.1,.08)
        elif kind in ('wipe','diag'): s.add(whoosh(.9),t0-.15,.07)
        elif kind=='blur': s.add(whoosh(.7),t0-.2,.07)
        else: s.add(whoosh(.6),t0-.2,.04)
# music level: ~20% of voice loudness (RMS)
vr=np.sqrt(np.mean(v[np.abs(v)>.02]**2));mr=np.sqrt(np.mean(m.b**2));m.b*=(.05*vr/mr)
out=m.b+s.b+v[:,None];out=np.tanh(out*1.1)/1.05
sf.write(f'{vid}.wav',out,SR)
subprocess.run(f'ffmpeg -v error -y -i {vid}_v.mp4 -i {vid}.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.2:LRA=11 -ar 48000 -c:a aac -b:a 160k -shortest -movflags +faststart {vid}_final.mp4',shell=True,check=True)
print('ok',vid)
