import OpenEXR,numpy as np,gzip,json; from PIL import Image
L=[(.40,.04,1.62),(-.40,.04,1.62),(0,.34,1.86),(0,-.22,1.22)]; D='/home/user/work/lobby/'; O='/home/user/work/game/web/data/'
def ch(p): f=OpenEXR.File(p); return {k:v.pixels for q in f.parts for k,v in q.channels.items()}
pic=Image.new('RGB',(3840,1920)); dep=np.zeros((960,1920),np.uint16); rs=np.random.RandomState(1)
for i,l in enumerate(L):
    c=ch(D+f'extra{i}.exr'); a=c.get('RGB',c.get('RGBA')); a=np.maximum(a[...,:3].astype(np.float32),0); x=a*2**.55*.6; y=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)*255; pic.paste(Image.fromarray(np.clip(np.round(y+(rs.rand(*y.shape[:2],1)-.5)*.9),0,255).astype(np.uint8)),(1920*(i%2),960*(i//2)))
    c=ch(D+f'extrad{i}.exr'); k=next(k for k in c if 'osition' in k); p=c[k] if c[k].ndim==3 else np.stack([c[k[:-1]+a] for a in'XYZ'],-1); d=np.linalg.norm(p-np.array(l),axis=-1); d[np.abs(p).sum(-1)<1e-6]=21; dep[480*(i//2):480*(i//2)+480,960*(i%2):960*(i%2)+960]=np.round(np.clip(d[1::2,1::2],0,21.8)*3000).astype(np.uint16)
    print(i,p.shape,'nearest',d.min().round(2))
pic.save(O+'extra.webp',quality=86,method=5); open(O+'extra_d.gz','wb').write(gzip.compress(np.diff(dep,axis=1,prepend=np.zeros((960,1),np.uint16)).tobytes(),8)); json.dump(dict(plate='data/plate.webp',extra=[[x,z,-y] for x,y,z in L]),open(O+'room.json','w'))
