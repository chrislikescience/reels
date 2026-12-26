import json,glob,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/kok/kokoro-v1.0.onnx','/home/claude/kok/voices-v1.0.bin')
S=json.load(open('script.json')); SR=24000
NARR={'s0':'Austria-speaks','s3':'For-centuries,-Austria','s4':'So-in-1866,-they-went-to-war,-and','s5':'In-1871','s7':'Hitler-forced'}
VO={'GER':('am_fenrir',1.1,0.92),'AUT':('am_puck',1.1,1.12),'PRU':('bm_george',1.0,0.88),'SWI':('bm_fable',1.15,1.18)}
def dec(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32).copy()
def trim(a,th=.012):
    idx=np.where(np.abs(a)>th)[0]; return a[max(0,idx[0]-240):idx[-1]+1500]
def pitch(a,f):  # resample-based pitch+tempo shift, then time-correct with atempo
    if abs(f-1)<1e-3: return a
    b=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={int(SR*f)},aresample={SR},atempo={1/f:.4f}','-f','f32le','-'],input=a.tobytes(),capture_output=True).stdout
    return np.frombuffer(b,np.float32).copy()
out=[np.zeros(int(.1*SR),np.float32)]; t=.1; lines=[]
for i,s in enumerate(S):
    if s['who']=='N':
        f=glob.glob(f"/mnt/user-data/uploads/Downloads/explainer-2026-12-25-*-{NARR[s['id']]}*.mp3")[0]; a=trim(dec(f)); a=a/max(1e-6,np.abs(a).max())*.9
    else:
        v,sp,pf=VO[s['who']]; a,_=k.create(s['text'],voice=v,speed=sp,lang='en-us'); a=pitch(trim(a.astype(np.float32)),pf); a=a/max(1e-6,np.abs(a).max())*.85
    lines.append(dict(id=s['id'],who=s['who'],text=s['text'],t0=round(t,3),t1=round(t+len(a)/SR,3)))
    nxt=S[i+1]['who'] if i+1<len(S) else 'N'
    gap=.15 if (s['who']!='N' or nxt!='N') else .25
    out+=[a,np.zeros(int(gap*SR),np.float32)]; t+=len(a)/SR+gap
y=np.concatenate(out); sf.write('vo.wav',y,SR); json.dump(dict(dur=len(y)/SR+.5,lines=lines),open('lines.json','w'),indent=0)
print(round(len(y)/SR,2))
