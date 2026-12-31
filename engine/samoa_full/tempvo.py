import json,numpy as np,soundfile as sf
T=[("s0","In 2011, an entire country went to sleep on Thursday... and woke up on SATURDAY!",.4),
("s1","Friday never happened. Ask anyone there what they did on December 30th, 2011... nothing. That date doesn't exist.",.4),
("s2","This is Samoa. And it didn't LOSE that day... it DELETED it. On purpose!",.35),
("s3","The reason is this line. On this side, it's today. On the other, it's already tomorrow.",.3),
("s4","And Samoa was stuck on the wrong side. It wanted to trade with Australia and New Zealand.",.25),
("s5","But when Samoa showed up to work on Friday, over there, it was already Saturday. And when Samoa was in church on Sunday, Sydney was back at work.",.25),
("s6","So every single week, they lost two days of business.",.35),
("s7","So Samoa did the only logical thing... it moved the LINE!",.5),
("s8","But here's the crazy part. Samoa had done this before.",.3),
("s9","In 1892, American traders talked it into joining THEIR side. And to do that, it had to live the same day TWICE.",.3),
("s10","Which day? The Fourth of July!",.45),
("s11","So in 1892, Samoa borrowed a day... and 119 years later, it gave it back.",.9)]
json.dump([dict(id=a,text=b,gap=c) for a,b,c in T],open('script.json','w'),indent=0)
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/kok/kokoro-v1.0.onnx','/home/claude/kok/voices-v1.0.bin');out=[];t=.12;L=[];SR=24000;out.append(np.zeros(int(t*SR)))
for a,b,g in T:
    s=b
    for q,r in (('LOSE','lose'),('DELETED','deleted'),('SATURDAY','Saturday'),('LINE','line'),('THEIR','their'),('TWICE','twice'),('1892','eighteen ninety-two'),('2011','twenty eleven')): s=s.replace(q,r)
    x,_=k.create(s,voice='am_michael',speed=1.18,lang='en-us');z=np.where(np.abs(x)>.012)[0];x=x[max(0,z[0]-400):z[-1]+1200]
    L.append(dict(id=a,who='N',t0=round(t,3),t1=round(t+len(x)/SR,3),text=b));out+=[x,np.zeros(int(g*SR))];t+=len(x)/SR+g
sf.write('vo.wav',np.concatenate(out).astype(np.float32),SR);json.dump(dict(dur=round(t,2),lines=L),open('lines.json','w'));print(t)
