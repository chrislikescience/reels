import cv2,numpy as np,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
D=sys.argv[1];OUT=sys.argv[2];ONLY=[int(x) for x in sys.argv[3:]]
W,H=1080,1920
yy,xx=np.mgrid[0:H,0:W].astype('f4')
def ease(x): x=np.clip(x,0,1);return x*x*(3-2*x)
# (closing start, closed, open start, open end)
BL=[(-9,-6,-5,7),(20,23,24,28),(232,235,236,240),(410,413,414,418),(536,539,540,545),(650,652,653,656),(1040,1042,1043,1047),(1094,1097,1098,1102),(1136,1146,1160,1170)]
def lid(f):
    o=1.
    for a,b,c,d in BL:
        if a<=f<=d: o=min(o,1-ease((f-a)/(b-a)) if f<b else 0 if f<=c else ease((f-c)/(d-c)))
    return o
def flash(f): return float(max(np.interp(f,[180,189,192,204],[0,.95,.95,0]),0))
def dark(f): return float(max(np.interp(f,[980,985,989,1000],[0,1,1,0]),np.interp(f,[113,120,125,134],[0,1,1,0])))
def dark2(f): return float(np.interp(f,[1054,1061,1065,1076],[0,1,1,0]))
def title():
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    f1=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',150);f2=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',62)
    for dx,al in((0,1),):
        for txt,f,y,c in(('1 minute',f1,250,(255,255,255,255)),('in the life of a mouse',f2,425,(255,214,74,255))):
            w=d.textlength(txt,font=f);d.text(((W-w)/2,y),txt,font=f,fill=c,stroke_width=9,stroke_fill=(28,14,4,255))
    a=np.array(im).astype('f4')/255;return a[...,:3],a[...,3:]
TC,TA=title()
vig=1-.28*np.clip((((xx-W/2)/(W*.78))**2+((yy-H/2)/(H*.72))**2)-.25,0,1)
lut=np.arange(256,dtype='f4')/255;lut=np.clip(lut+.10*(lut-.5)*(1-(2*lut-1)**2)*2,0,1)
def proc(f):
    im=cv2.imread(f'{D}/f_{f:04d}.jpg');im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
    im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),2.2),-.35,0)
    if False:   # water over the eyes
        k=float(np.interp(f,[640,642,655,668],[.6,1,.7,0]));p=f*.45
        dx=k*(34*np.sin(yy/95+p)+20*np.sin(yy/41-1.7*p+xx/160));dy=k*(30*np.sin(xx/88-p)+16*np.sin(xx/37+1.3*p+yy/150))
        im=cv2.remap(im,xx+dx,yy+dy-k*20*(yy/H),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        im=cv2.addWeighted(im,1,cv2.GaussianBlur(im,(0,0),9),0,0) if k<.3 else cv2.addWeighted(im,1-.55*k,cv2.GaussianBlur(im,(0,0),9),.55*k,0)
    x=im.astype('f4')/255;x=np.interp(x,np.linspace(0,1,256),lut).astype('f4')*vig[...,None]
    h=cv2.cvtColor(x,cv2.COLOR_BGR2HSV);h[...,1]=np.clip(h[...,1]*1.04,0,1);x=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    a=flash(f)
    if a: x=x*(1-a)+np.array([.66,.88,1.],'f4')*a
    a=max(dark(f),dark2(f))
    if a: x*=1-a
    x=x*float(np.interp(f,[0,112,124,1060,1070],[.84,.84,1,1,.88]))
    o=lid(f)
    if o<1:
        hh=o*H*.80;c=np.sqrt(np.clip(1-((xx-W/2)/(W*.86))**2,0,1));e=(np.abs(yy-H*.5)-hh*c)
        x*=(1-1/(1+np.exp(np.clip(-e/(14+50*o),-30,30))))[...,None]
    a=float(np.interp(f,[0,1,64,76],[0,1,1,0])) if f<76 else 0
    if a: x=x*(1-TA*a)+TC[...,::-1]*TA*a
    return (np.clip(x,0,1)*255+.5).astype('u1')
if ONLY:
    cv2.imwrite(OUT,np.hstack([cv2.resize(proc(f),(270,480),interpolation=cv2.INTER_AREA) for f in ONLY]));sys.exit()
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i','mix.wav','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for f in range(1,1153): p.stdin.write(cv2.cvtColor(proc(f),cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close();sys.exit(p.wait())
