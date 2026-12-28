# the room behind things, from the same point as the main picture: 1 without the small things, 2 also without columns, counter and furniture
import OpenEXR,numpy as np,gzip,json,sys; from PIL import Image
D='/home/user/work/lobby/'; O='/home/user/work/game/web/data/'; B=(.14,.86,.15,.80); K=[k for k in(0,1) if __import__('os').path.exists(D+f'back{k}.exr')]
def ch(p): f=OpenEXR.File(p); return {k:v.pixels for q in f.parts for k,v in q.channels.items()}
rs=np.random.RandomState(3); P=[];Z=[]
for k in(0,1):
    a=ch(D+f'back{k}.exr'); a=a.get('RGB',a.get('RGBA')); a=np.maximum(a[...,:3].astype(np.float32),0); x=a*2**.55*.6; y=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)*255; P.append(np.clip(np.round(y+(rs.rand(*y.shape[:2],1)-.5)*.9),0,255).astype(np.uint8))
    c=ch(D+f'backd{k}.exr'); n=next(q for q in c if 'osition' in q); p=c[n] if c[n].ndim==3 else np.stack([c[n[:-1]+q] for q in'XYZ'],-1); d=np.linalg.norm(p-np.array([0,0,1.6]),axis=-1); d[np.abs(p).sum(-1)<1e-6]=21; Z.append(np.round(np.clip(d[1::2,1::2],0,21.8)*3000).astype(np.uint16)); print(k,P[-1].shape,Z[-1].shape,'nearest',d.min().round(2))
im=Image.fromarray(np.concatenate(P)); im.save(O+'back.webp',quality=86,method=5); z=np.concatenate(Z); open(O+'back_d.gz','wb').write(gzip.compress(np.diff(z,axis=1,prepend=np.zeros((len(z),1),np.uint16)).tobytes(),8))
j=json.load(open(O+'room.json')); j['back']=dict(url='data/back.webp',size=[z.shape[1],z.shape[0]],uv=[B[0],1-B[3],B[1],1-B[2]]); json.dump(j,open(O+'room.json','w'))
f=Image.open('/home/user/work/rend/plate/plate3840.png').convert('RGB'); W,H=f.size; r=np.array(f.crop((int(B[0]*W),int((1-B[3])*H),int(B[1]*W),int((1-B[2])*H))).resize((P[0].shape[1],P[0].shape[0]),Image.BICUBIC),float); df=np.abs(r-P[0]).mean(-1); print('same place, same light: middle difference',np.median(df).round(2),'| picture',round(__import__('os').path.getsize(O+'back.webp')/1e6,2),'MB')
