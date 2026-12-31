import json,re,sys,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/reels/v')
from wordsync import say_num
from pocketsphinx import Decoder
G2P={'a':'AE','b':'B','c':'K','d':'D','e':'EH','f':'F','g':'G','h':'HH','i':'IH','j':'JH','k':'K','l':'L','m':'M','n':'N','o':'AA','p':'P','q':'K','r':'R','s':'S','t':'T','u':'AH','v':'V','w':'W','x':'K S','y':'Y','z':'Z'}
OV={'119':'a hundred and nineteen','30th':'thirtieth'}
def tokens(word):
    x=word.lower().replace('’',"'");out=[]
    for num,suf,p in re.findall(r"(\d+)(st|nd|rd|th|s)?|([a-z']+)",x):
        if num: out+=(OV.get(num+(suf or '')) or say_num(int(num))).replace('-',' ').split()
        else:
            p=p.strip("'")
            if p: out.append(p)
    return out
def align(seg,SR,seq):
    b=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-ar','16000','-f','s16le','-'],input=seg.astype(np.float32).tobytes(),capture_output=True).stdout
    dec=Decoder(samprate=16000,loglevel='ERROR',beam=1e-100,wbeam=1e-80,pbeam=1e-100)
    for tk in seq:
        if dec.lookup_word(tk) is None: dec.add_word(tk,' '.join(G2P[c] for c in tk if c in G2P),True)
    dec.set_align_text(' '.join(seq));dec.start_utt();dec.process_raw(b,full_utt=True);dec.end_utt()
    return [(s.word,s.start_frame/100.,(s.end_frame+1)/100.) for s in dec.seg() if s.word not in('<s>','</s>','<sil>','[NOISE]')]
S=json.load(open('script.json'));groups=[['s0','s1','s2','s3'],['s4','s5','s6','s7'],['s8','s9','s10','s11']]
byid={x['id']:x for x in S};SR=44100;GAP=.45;audio=[];off=0.;out=[]
for gi,g in enumerate(groups):
    a,_=sf.read(f'vo/c{gi}.wav',dtype='float32')
    env=np.abs(a)>0.01;i0=max(0,np.argmax(env)-int(.05*SR));i1=len(a)-np.argmax(env[::-1])+int(.12*SR);a=a[i0:min(len(a),i1)]
    seq=[];own=[]
    for lid in g:
        ws=byid[lid]['text'].split()
        for k,w in enumerate(ws):
            for t in tokens(w): seq.append(t);own.append((lid,k))
    segs=align(a,SR,seq)
    assert len(segs)==len(seq),(gi,len(segs),len(seq))
    for lid in g:
        ws=byid[lid]['text'].split();ct={}
        for (l,k),(w,s0,s1) in zip(own,segs):
            if l==lid: ct.setdefault(k,[s0,s1]);ct[k][1]=s1
        for k in range(len(ws)):
            if k not in ct: ct[k]=[ct[k-1][1],ct[k-1][1]] if k else [0,.05]
        words=[dict(w=w,t0=round(off+ct[k][0],3),t1=round(off+ct[k][1],3)) for k,w in enumerate(ws)]
        out.append(dict(id=lid,who='N',t0=words[0]['t0'],t1=words[-1]['t1'],text=byid[lid]['text'],words=words))
    audio.append(a);audio.append(np.zeros(int(GAP*SR),np.float32));off+=len(a)/SR+GAP
v=np.concatenate(audio[:-1]);sf.write('vo.wav',v,SR)
json.dump(dict(dur=round(len(v)/SR+.8,2),lines=out),open('lines.json','w'),indent=0)
for L in out: print(L['id'],L['t0'],L['t1'],' '.join(f"{w['w']}@{w['t0']:.2f}" for w in L['words'][:4]))
print('dur',len(v)/SR)
