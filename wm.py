# wm.py: pull a Wikimedia Commons file by name (thumb at width W) -> img/<slug>.png ; optional --cut removes background
import sys,hashlib,urllib.parse,subprocess,os,re,time
UA="GeoReelsImagePuller/1.0 (personal educational video project; https://github.com/chrislikescience/reels)"
def url(name,w=960):
    n=name.replace(' ','_');h=hashlib.md5(n.encode()).hexdigest();q=urllib.parse.quote(n)
    ext=n.rsplit('.',1)[-1].lower();th=f"{w}px-{q}"+('.png' if ext in('svg','tif','tiff') else '')
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{th}",f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}"
def get(name,out,w=960):
    for u in url(name,w):
        r=subprocess.run(['curl','-s','-f','-L','-A',UA,'-o',out,u])
        if r.returncode==0 and os.path.getsize(out)>2000: return u
        time.sleep(1)
    raise SystemExit('fail '+name)
if __name__=='__main__':
    name,slug=sys.argv[1],sys.argv[2];cut='--cut' in sys.argv;w=960
    raw=f'img/{slug}_raw';u=get(name,raw,w);print('got',u)
    if cut:
        from rembg import remove,new_session;from PIL import Image
        im=Image.open(raw).convert('RGB');o=remove(im,session=new_session('isnet-general-use'));o.save(f'img/{slug}.png')
    else:
        from PIL import Image;Image.open(raw).convert('RGB').save(f'img/{slug}.png')
    open('img/credits.txt','a').write(f"{slug}: File:{name} (Wikimedia Commons)\n");print('saved',f'img/{slug}.png')
