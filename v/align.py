# align.py VID mp3_1 mp3_2 ...  -> v/VID.json + v/VID_vo.wav (48k) using real narration
import sys,json,re,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,'v');from vo import sentences,words
vid=sys.argv[1];files=sys.argv[2:];SR=48000
L=sentences(vid);out=[np.zeros(int(.15*SR))];t=.15
for ci,f in enumerate(files):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
    fr=int(.02*SR);e=np.sqrt(np.convolve(a**2,np.ones(fr)/fr,'same'));thr=max(.006,np.percentile(e,95)*.06);on=e>thr
    idx=np.where(on)[0];a=a[max(0,idx[0]-int(.03*SR)):idx[-1]+int(.12*SR)];on=on[max(0,idx[0]-int(.03*SR)):idx[-1]+int(.12*SR)]
    # gaps
    gaps=[];i=0;n=len(on)
    while i<n:
        if not on[i]:
            j=i
            while j<n and not on[j]: j+=1
            if (j-i)/SR>=.09: gaps.append(((i+j)/2/SR,(j-i)/SR,i/SR,j/SR))
            i=j
        else: i+=1
    S=[s for s in L if s['chunk']==ci];ch=np.array([len(s['text']) for s in S],float);dur=len(a)/SR
    exp=np.cumsum(ch)[:-1]/ch.sum()*dur;cuts=[0.]
    # DP: pick an ordered gap for each sentence boundary, trading off distance to expected position vs pause length
    G=gaps;K=len(exp)
    if K and len(G)>=K:
        INF=1e9;best=[[INF]*len(G) for _ in range(K)];bp=[[-1]*len(G) for _ in range(K)]
        cost=lambda k,g: abs(G[g][0]-exp[k])/1.2 - min(G[g][1],.6)*2.5
        for g in range(len(G)): best[0][g]=cost(0,g)
        for k in range(1,K):
            m=INF;mi=-1
            for g in range(len(G)):
                if g>0 and best[k-1][g-1]<m: m=best[k-1][g-1];mi=g-1
                if mi>=0: best[k][g]=m+cost(k,g);bp[k][g]=mi
        g=int(np.argmin(best[K-1]));sel=[]
        for k in range(K-1,-1,-1): sel.append(g);g=bp[k][g]
        cuts+= [G[i][0] for i in sel[::-1]]
    else: cuts+=list(exp)
    cuts.append(dur)
    for k,s in enumerate(S):
        s0=cuts[k];s1=cuts[k+1]
        # trim silence inside sentence span
        seg=on[int(s0*SR):int(s1*SR)];ii=np.where(seg)[0]
        if len(ii): s0,s1=s0+ii[0]/SR,s0+ii[-1]/SR
        s.update(t0=t+s0,t1=t+s1,words=words(s['text'],t+s0,t+s1))
    out+=[a,np.zeros(int(.22*SR))];t+=dur+.22
y=np.concatenate(out);sf.write(f'v/{vid}_vo.wav',y,SR);json.dump(dict(dur=len(y)/SR+1.0,lines=L),open(f'v/{vid}.json','w'),indent=0)
print(vid,round(len(y)/SR,1));[print(s['id'],round(s['t0'],2),round(s['t1'],2),s['text'][:50]) for s in L]
