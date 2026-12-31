import cv2,subprocess,numpy as np,reel as R
src='src.mp4';v=cv2.VideoCapture(src);n=int(v.get(7))
rng=[(R.tB-.3,R.tC+.4),(R.tF-.3,R.tF2+.4),(R.tJ-.3,R.tK+.4)]
v.set(1,420);_,f=v.read();d=np.abs(f.astype(int)-R.render(14.)[...,:3].astype(int));print('match check',d.mean(),n,R.END)
assert d.mean()<4
v.set(1,0);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','fixed.mp4'],stdin=subprocess.PIPE);k=0
for i in range(n):
    ok,f=v.read()
    if not ok:break
    t=i/30
    if any(a<=t<b for a,b in rng): f=np.ascontiguousarray(R.render(t)[...,:3]);k+=1
    p.stdin.write(f.tobytes())
p.stdin.close();print(p.wait(),i,k)
