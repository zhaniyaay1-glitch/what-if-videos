# the morning lobby: the same room and depths as in the evening (same camera, same geometry), new pictures and light probes. Arguments: probes, front, plate, extra, back
import sys,os,json,gzip,shutil,OpenEXR,numpy as np; from PIL import Image
S='/home/user/work/lobby/m/'; O='/home/user/work/game/web/data/ring/'; E='/home/user/work/game/web/data/'; EXP=float(os.environ.get('EXP','1')); WB=np.array([float(v) for v in os.environ.get('WB','.93,1,1.13').split(',')],np.float32)   # daylight white balance, the same for the room and the light on the people
rs=np.random.RandomState(4)
def ch(p): f=OpenEXR.File(p); return {k:v.pixels for q in f.parts for k,v in q.channels.items()}
def tone(a): x=np.maximum(a[...,:3].astype(np.float32),0)*WB*2**.55*.6*EXP; y=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)*255; return np.clip(np.round(y+(rs.rand(*y.shape[:2],1)-.5)*.9),0,255).astype(np.uint8)
def pic(n): c=ch(S+n+'.exr'); return tone(c.get('RGB',c.get('RGBA')))
def far(a,b): d=np.abs(a.astype(float)-b.astype(float)).mean(-1); return np.median(d).round(1)
for w in sys.argv[1:]:
    if w=='probes':
        for n in('arman','dana','queue','lounge'): c=ch(S+f'pr_{n}.exr'); a=c['RGBA'].astype(np.float32).copy(); a[...,:3]*=WB; b=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4; open(O+f'pr_{n}.gz','wb').write(gzip.compress(b.astype(np.float16).tobytes(),8))
        print('probes')
    if w=='front': im=Image.fromarray(pic('front')); im.save(O+'front.webp',quality=91,method=5); print('front',im.size)
    if w=='plate': im=Image.fromarray(pic('plate')); im.save(O+'plate.webp',quality=90,method=5); im.save('/home/user/work/act/st/m_plate.png'); print('plate',im.size)
    if w=='extra':
        out=Image.new('RGB',(3840,1920)); [out.paste(Image.fromarray(pic(f'extra{i}')),(1920*(i%2),960*(i//2))) for i in range(4)]; out.save(O+'extra.webp',quality=86,method=5); print('extra',out.size)
    if w=='back': P=[pic(f'back{k}') for k in(0,2,1)]; im=Image.fromarray(np.concatenate(P)); im.save(O+'back.webp',quality=86,method=5); print('back',im.size)
    if w=='room':
        j=json.load(open(E+'room.json')); j['plate']='data/ring/plate.webp'; j['front']['url']='data/ring/front.webp'; j['back']['url']='data/ring/back.webp'; j['extraPic']='data/ring/extra.webp'; j['tint']='data/ring/room_c.gz'; json.dump(j,open(O+'room.json','w')); print(j)
print({f:round(os.path.getsize(O+f)/1e6,2) for f in sorted(os.listdir(O)) if f.split('.')[0] in('front','plate','extra','back')})
