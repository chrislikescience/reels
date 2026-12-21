# vo.py split|kokoro VID  -> v/VID_lines.json (sentences) ; kokoro -> placeholder v/VID.json + wav
import json,re,sys
S=json.load(open('v/scripts.json'))
def sentences(vid):
    out=[]
    for ci,chunk in enumerate(S[vid]):
        for s in re.split(r'(?<=[.?!])\s+(?=[A-Z0-9Å])',chunk.strip()):
            out.append(dict(id=f's{len(out)}',chunk=ci,text=s))
    return out
def words(text,t0,t1):
    ws=text.split();w=[len(re.sub(r'\W','',x))+1.6+(2.5 if x[-1] in '.,?!:' else 0) for x in ws]
    import numpy as np;w=np.array(w,float);c=np.concatenate([[0],np.cumsum(w)/w.sum()])*(t1-t0)
    return [dict(w=x,t0=t0+c[i],t1=t0+c[i+1]) for i,x in enumerate(ws)]
if __name__=='__main__':
    vid=sys.argv[2];L=sentences(vid)
    if sys.argv[1]=='kokoro':
        import numpy as np,soundfile as sf
        from kokoro_onnx import Kokoro
        k=Kokoro('dl/k.onnx','dl/v.bin');sr=24000;out=[np.zeros(int(.1*sr))];t=.1
        for l in L:
            a,_=k.create(l['text'],voice='am_michael',speed=1.12,lang='en-us',trim=True);i=np.where(np.abs(a)>.01)[0];a=a[i[0]:i[-1]+600]
            d=len(a)/sr;l.update(t0=t,t1=t+d,words=words(l['text'],t,t+d));out+=[a,np.zeros(int(.28*sr))];t+=d+.28
        y=np.concatenate(out);sf.write(f'v/{vid}_vo.wav',y,sr);json.dump(dict(dur=len(y)/sr+.8,lines=L),open(f'v/{vid}.json','w'),indent=0)
        print(vid,round(len(y)/sr,1),len(L));[print(l['id'],round(l['t0'],1),l['text'][:60]) for l in L]
