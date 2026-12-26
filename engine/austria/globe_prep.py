import numpy as np, cv2, json, sys
sys.path.insert(0,'/home/claude/mi'); from geo import my, myv
sat=np.load('/home/claude/reels/am_m0.npy',mmap_mode='r'); P=60; S0=-240; YT=my(83.5)
# 1) equirect world texture 8 px/deg
E=8; Wd,Hd=360*E,180*E
lon=(np.arange(Wd)+.5)/E-180; lat=90-(np.arange(Hd)+.5)/E
latc=np.clip(lat,-83,83.4)
ys=((YT-myv(latc))*P).astype(np.float32)
L=np.where(lon<62, lon, lon-360)   # wrap into -240..62
xs=((L-S0)*P).astype(np.float32)
small=cv2.resize(np.ascontiguousarray(sat[::4,::4]),None,fx=1,fy=1)  # 15 px/deg
mx,myy=np.meshgrid(xs/4,ys/4)
eq=cv2.remap(small,mx,myy,cv2.INTER_LINEAR)
# gap 62..120E: fill from Natural Earth land mask
G=json.load(open('/home/claude/reels/dl/ne_10m_admin_0_countries.geojson'))
from shapely.geometry import shape
land=np.zeros((Hd,Wd),np.uint8)
for f in G['features']:
    g=shape(f['geometry'])
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        c=np.asarray(p.exterior.coords); pts=np.stack([(c[:,0]+180)*E,(90-c[:,1])*E],1)
        cv2.fillPoly(land,[np.round(pts*4).astype(np.int32)],255,cv2.LINE_AA,shift=2)
gap=(lon>=62)&(lon<120); gapm=np.zeros((Hd,Wd),bool); gapm[:,gap]=True
rng=np.random.default_rng(1); n=cv2.GaussianBlur(rng.normal(0,1,(Hd,Wd)).astype(np.float32),(0,0),3)*12
green=np.stack([55+n,110+n,85+n],-1); desert=np.stack([95+n,150+n,180+n],-1)
latf=np.abs(lat)[:,None]; wdes=np.exp(-((latf-25)/9)**2)[...,None]
landc=green*(1-wdes)+desert*wdes
landc=np.where((lat<-62)[:,None,None],np.full_like(landc,235),landc)
band=eq[(lat>1)&(lat<5)][:, (lon>-40)&(lon<-10)].reshape(-1,3).astype(np.float32); oc=np.median(band,0); print('ocean',oc)
seac=np.stack([oc[0]+n*.3,oc[1]+n*.3,oc[2]+n*.3],-1)
fill=np.where((land>127)[...,None],landc,seac)
dark=(eq.astype(np.int32).sum(-1)<40)
eq=np.where((gapm|dark)[...,None],fill,eq).astype(np.uint8)
eq=cv2.GaussianBlur(eq,(0,0),.6)
# polar caps
r0=np.argmax(lat<=83.3); eq[lat>83.4]=eq[r0]
for i in np.where(lat>76)[0]:
    w=np.clip((lat[i]-76)/6,0,1); eq[i]=(eq[i]*(1-w)+eq[i].mean(0)*w).astype(np.uint8)
eq[lat<-83]=[235,235,240]
cv2.imwrite('world_eq.jpg',eq,[cv2.IMWRITE_JPEG_QUALITY,92])
# 2) flat satellite mercator map lon -35..65, lat 20..70 at 60ppd
l0,l1,a0,a1=-35.,62.,20.,70.
x0,x1=int((l0-S0)*P),int((l1-S0)*P); y0,y1=int((YT-my(a1))*P),int((YT-my(a0))*P)
m=np.ascontiguousarray(sat[y0:y1,x0:x1]); cv2.imwrite('map_sat.png',m); print(m.shape)
