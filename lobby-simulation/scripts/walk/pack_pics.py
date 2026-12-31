# depths (once) and pictures (each room) of the walking places. Arguments: depth | <room e|m|n>
import sys,os,gzip,json,OpenEXR,numpy as np; from PIL import Image
W='/home/user/work/walk/'; OUT='/home/user/work/game/web/data/walk/'; WALK=[(-3.7,2.05),(0,6.4),(-2.95,-3.2),(4.55,4.3),(-4.5,5.0),(0,2.7),(2.45,.45),(-5.1,.35),(3.75,6.7),(-3.75,6.9)]; WALK=[(x,y,1.6) for x,y in WALK]+[(2.05,-.7,1.1),(-.95,-.7,1.1)]; FILL=2
def ch(p): f=OpenEXR.File(p); return {k:v.pixels for q in f.parts for k,v in q.channels.items()}
def position(p): c=ch(p); k=next(k for k in c if 'osition' in k); return c[k] if c[k].ndim==3 else np.stack([c[k[:-1]+a] for a in'XYZ'],-1)
rs=np.random.RandomState(4)
def tone(a,wb,ex=1): x=np.maximum(a[...,:3].astype(np.float32),0)*np.array(wb,np.float32)*2**.55*.6*ex; y=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)*255; return np.clip(np.round(y+(rs.rand(*y.shape[:2],1)-.5)*.9),0,255).astype(np.uint8)
if sys.argv[1]=='depth':
    for i,(x,y,z) in enumerate(WALK):
        p=position(W+f'e/d{i}.exr'); d=np.linalg.norm(p-np.array([x,y,z]),axis=-1); d[np.abs(p).sum(-1)<1e-6]=21; q=np.round(np.clip(d,0,21.8)*3000).astype(np.uint16)
        open(OUT+f'd{i}.gz','wb').write(gzip.compress(np.diff(q,axis=1,prepend=np.zeros((len(q),1),np.uint16)).tobytes(),8)); print(i,q.shape,'nearest',d.min().round(2),round(os.path.getsize(OUT+f'd{i}.gz')/1e6,2),'MB')
    json.dump(dict(places=[[x,z,-y] for x,y,z in WALK],fill=FILL),open(OUT+'walk.json','w'))
else:
    K=sys.argv[1]; wb={'e':(1,1,1),'m':(.93,1,1.13),'n':(1,1,1)}[K]; O={'e':OUT+'e/','m':OUT+'m/','n':OUT+'n/'}[K]; os.makedirs(O,exist_ok=True); s=0
    for i in range(len(WALK)):
        f=W+K+f'/w{i}.exr'
        if not os.path.exists(f) or os.path.exists(O+f'w{i}.webp') and os.path.getmtime(O+f'w{i}.webp')>os.path.getmtime(f): continue
        c=ch(f); im=Image.fromarray(tone(c.get('RGB',c.get('RGBA')),wb)); im.save(O+f'w{i}.webp',quality=92,method=6); s+=os.path.getsize(O+f'w{i}.webp'); print(K,i,im.size,round(os.path.getsize(O+f'w{i}.webp')/1e6,2),'MB',flush=True)
