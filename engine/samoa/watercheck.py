import cv2,numpy as np,sam
R=[]
for t in (1.4,2.35,3.2,4.6,5.9,6.6,7.4,8.4,12.6,14.6):
    f=sam.render(t,cap=False)[...,:3];R.append(cv2.resize(f,(396,704),interpolation=cv2.INTER_AREA)); b,g,r=[f[...,i].astype(float) for i in range(3)]; Y=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32); hp=cv2.GaussianBlur(Y,(0,0),1.5)-cv2.GaussianBlur(Y,(0,0),14); o=[]
    for y in range(500,1700,60):
        for x in range(60,1000,60):
            q=(slice(y,y+60),slice(x,x+60)); c=f[q].reshape(-1,3).mean(0)
            if c[0]>c[1]+8 and np.abs(hp[q]).max()<34: o.append((hp[q].std()/max(12,Y[q].mean())*100,*c))
    o=np.array(o); print(t,'zones',len(o),'grain contrast %.1f%%'%np.median(o[:,0]) if len(o) else '')
cv2.imwrite('/tmp/an/w.jpg',np.vstack([np.hstack(R[:5]),np.hstack(R[5:])]))
