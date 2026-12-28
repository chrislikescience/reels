import json,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/kok/kokoro-v1.0.onnx','/home/claude/kok/voices-v1.0.bin'); SR=24000
VO={'TUR':('am_fenrir',1.1,0.95),'GRE':('am_puck',1.12,1.1)}
for s in json.load(open('script.json')):
    if s['who']=='N': continue
    v,sp,pf=VO[s['who']]; a,_=k.create(s['text'],voice=v,speed=sp,lang='en-us'); a=a.astype(np.float32)
    b=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={int(SR*pf)},aresample={SR},atempo={1/pf:.4f}','-f','f32le','-'],input=a.tobytes(),capture_output=True).stdout
    a=np.frombuffer(b,np.float32); sf.write(f'k_{s["id"]}.wav',a,SR); print(s['id'],round(len(a)/SR,2))
