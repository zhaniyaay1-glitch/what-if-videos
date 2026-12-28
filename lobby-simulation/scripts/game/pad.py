# the empty parts of every body picture get the colour of the nearest cloth or skin: otherwise their black shows as dark teeth along collars and sleeves
import json,struct,sys,numpy as np; from PIL import Image,ImageDraw; from scipy.ndimage import distance_transform_edt as edt,binary_dilation
D=sys.argv[2] if len(sys.argv)>2 else '/home/user/work/game/web/data/'
for n in sys.argv[1].split(','):
    b=open(D+n+'.chr','rb').read(); hl=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+hl]); o=4+hl; g=lambda q,t:np.frombuffer(b,t,h['attrs'][q][1],o+h['attrs'][q][0]); UV=g('uv','<f4').reshape(-1,2); I=g('index','<u2').reshape(-1,3); keep=np.array([m for m,c in zip(h['mats'],h['groups']) for _ in range(c//3)])
    for part in('body','head'):
        for kind in('color','normal'):
            f=f'{D}{n}_{part}_{kind}.webp'; im=Image.open(f).convert('RGB'); w,hh=im.size; m=Image.new('L',(w,hh),0); d=ImageDraw.Draw(m)
            for t in I[np.char.find(keep.astype(str),part)>=0]:
                q=UV[t]%1 if (np.ptp(UV[t],0)<.5).all() else UV[t]; d.polygon([(float(x)*w,float(1-y)*hh) for x,y in q],fill=255)
            used=np.asarray(m)>0; a=np.array(im); ix=edt(~used,return_distances=False,return_indices=True); far=~binary_dilation(used,iterations=1); a[far]=a[ix[0],ix[1]][far]; Image.fromarray(a).save(f,quality=88 if kind=='color' else 86,method=5)
    print(n,'filled',round(100*far.mean()),'% of the last picture')
