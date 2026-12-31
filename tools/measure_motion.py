import cv2,numpy as np,json,subprocess,sys
O={'Finland':'/tmp/hostrepo/nordic.mp4','Christmas':'/tmp/hostrepo/christmas.mp4','Arizona':'/tmp/hostrepo/arizona.mp4','Diomede':'/tmp/hostrepo/videos/diomede.mp4','Austria':'/tmp/hostrepo/videos/austria.mp4','Turkey':'/tmp/hostrepo/videos/turkey.mp4','Belgium':'/tmp/hostrepo/videos/belgium.mp4','Detroit':'/tmp/hostrepo/videos/detroit.mp4','Michigan':'/tmp/hostrepo/videos/michigan.mp4','Samoa test':'/home/claude/Samoa_new_style_test.mp4'}
res={}
for n,p in O.items():
    v=cv2.VideoCapture(p);fps=v.get(5);N=int(v.get(7));d=N/fps;D=[];prev=None;S=[];k=0;t=.02;i=0;st=max(.8,(d-.3)/33)
    while True:
        ok,f=v.read()
        if not ok:break
        T=i/fps;i+=1
        if T+1e-6>=t:
            a=cv2.resize(f,(54,96),interpolation=cv2.INTER_LINEAR).astype(float)
            if prev is not None:D.append(round(float(np.abs(a-prev).mean()),2))
            prev=a
            if t>=k*st and k<33:
                g=cv2.resize(f,(140,247),interpolation=cv2.INTER_AREA);cv2.putText(g,'%.1f'%t,(2,12),0,.4,(255,255,255),1);S.append(g);k+=1
            t+=.1
    res[n]={'d':d,'D':D}
    while len(S)<33:S.append(np.zeros((247,140,3),np.uint8))
    cv2.imwrite('/tmp/an/our_%s.jpg'%n.split()[0],np.vstack([np.hstack(S[r*11:r*11+11]) for r in range(3)]),[1,82])
json.dump(res,open('ours.json','w'))
print({k:round(x['d'],1) for k,x in res.items()})
