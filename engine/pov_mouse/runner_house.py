import os,subprocess,time
B=r'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe';O=r'C:\Users\foste\Videos\pov_mouse';F=O+r'\house.blend';fr=O+r'\frames_house'
ok=lambda k:os.path.exists(fr+r'\f_%04d.jpg'%k) and os.path.getsize(fr+r'\f_%04d.jpg'%k)>0
tries=0
while tries<60:
    m=[k for k in range(1,1153) if not ok(k)]
    if not m: break
    a=b=m[0]
    while b-a<59 and b+1<=1152 and not ok(b+1): b+=1
    with open(O+r'\render_house.log','w') as g: rc=subprocess.call([B,'-b',F,'-s',str(a),'-e',str(b),'-a'],stdout=g,stderr=g,creationflags=0x4000|0x08000000)
    tries+=1;open(O+r'\runner_house.log','a').write('%s %d-%d rc=%s\n'%(time.ctime(),a,b,rc));time.sleep(8)
open(O+r'\runner_house.log','a').write('END\n')
