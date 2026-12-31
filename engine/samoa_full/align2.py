import json,re,sys,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/reels/v')
from wordsync import say_num
from pocketsphinx import Decoder
EXTRA={}
G2P={'a':'AE','b':'B','c':'K','d':'D','e':'EH','f':'F','g':'G','h':'HH','i':'IH','j':'JH','k':'K','l':'L','m':'M','n':'N','o':'AA','p':'P','q':'K','r':'R','s':'S','t':'T','u':'AH','v':'V','w':'W','x':'K S','y':'Y','z':'Z'}
def tokens(word):
    x=word.lower().replace('’',"'");out=[]
    for num,suf,p in re.findall(r"(\d+)(st|nd|rd|th|s)?|([a-z']+)",x):
        if num: out+=say_num(int(num)).replace('-',' ').split()
        else:
            p=p.strip("'")
            if p: out.append(p)
    return out
d=json.load(open('lines.json'));a,SR=sf.read('vo.wav',dtype='float32')
for L in d['lines']:
    seg=a[int(L['t0']*SR):int(L['t1']*SR)+int(.05*SR)]
    b=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-ar','16000','-f','s16le','-'],input=seg.tobytes(),capture_output=True).stdout
    ws=L['text'].split();seq=[(k,t) for k,w in enumerate(ws) for t in tokens(w)]
    dec=Decoder(samprate=16000,loglevel='ERROR',beam=1e-100,wbeam=1e-80,pbeam=1e-100)
    for _,tk in seq:
        if dec.lookup_word(tk) is None: dec.add_word(tk,' '.join(G2P[c] for c in tk if c in G2P),True)
    dec.set_align_text(' '.join(t for _,t in seq));dec.start_utt();dec.process_raw(b,full_utt=True);dec.end_utt()
    segs=[(s.word,s.start_frame/100.,(s.end_frame+1)/100.) for s in dec.seg() if s.word not in('<s>','</s>','<sil>','[NOISE]')]
    ct={}
    if len(segs)==len(seq):
        for (k,_),(w,s0,s1) in zip(seq,segs): ct.setdefault(k,[s0,s1]);ct[k][1]=s1
    else:
        print('fallback',L['id']);n=len(ws);dur=L['t1']-L['t0'];cs=np.cumsum([0]+[len(w) for w in ws]);ct={k:[dur*cs[k]/cs[-1],dur*cs[k+1]/cs[-1]] for k in range(n)}
    if 0 not in ct: print('DBG',L['id'],len(segs),len(seq),segs[:3])
    for k in range(len(ws)):
        if k not in ct: ct[k]=list(ct[k-1]) if k else [0,.1]
    L['words']=[dict(w=w,t0=round(L['t0']+ct[k][0],3),t1=round(L['t0']+ct[k][1],3)) for k,w in enumerate(ws)]
json.dump(d,open('lines.json','w'),indent=0);print('ok',len(d['lines']))
