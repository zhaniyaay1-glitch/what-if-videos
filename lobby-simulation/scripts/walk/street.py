# the street behind the glass of the entrance, one small picture for each room: the same for every place in the lobby because it is far away. Arguments: e m n
import sys; sys.argv,A=[sys.argv[0],'none'],sys.argv[1:]
import OpenEXR,numpy as np,os,json,gzip; from PIL import Image
W='/home/user/work/'; OUT=W+'game/web/data/walk/'; SET={'e':('hansaplatz_1k.exr',.35,0,(1,1,1)),'m':('schadowplatz_1k.exr',1.15,150,(.93,1,1.13)),'n':('hansaplatz_1k.exr',.24,0,(1,1,1))}
def ch(p): f=OpenEXR.File(p); return {k:v.pixels for q in f.parts for k,v in q.channels.items()}
def rgb(p): c=ch(p); a=c.get('RGB',c.get('RGBA')); a=a if a is not None else np.stack([c[k] for k in'RGB'],-1); return a[...,:3].astype(np.float32)
def tone(x): x=np.maximum(x,0)*2**.55*.6; return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)*255
def street(env,rot,d): # d: directions in the axes of the model (x right, y towards the entrance, z up)
    r=np.radians(rot); x=d[...,0]*np.cos(r)-d[...,1]*np.sin(r); y=d[...,0]*np.sin(r)+d[...,1]*np.cos(r); h,w=env.shape[:2]
    u=(-np.arctan2(y,x)/(2*np.pi)+.5)*w-.5; v=(.5-np.arcsin(np.clip(d[...,2],-1,1))/np.pi)*h-.5; e=np.pad(np.log(env+.02),((3,3),(6,6),(0,0)),'wrap'); e[:3]=e[3]; e[-3:]=e[-4]
    u=u+6; v=v+3; i=np.floor(u).astype(int); j=np.floor(v).astype(int); a=(u-i)[...,None]; b=(v-j)[...,None]
    B=lambda t:[(1-t)**3/6,(3*t**3-6*t**2+4)/6,(-3*t**3+3*t**2+3*t+1)/6,t**3/6]   # smooth, no steps between the points
    X,Y=B(a),B(b); o=0
    for q in range(4):
        for p in range(4): o=o+e[np.clip(j+q-1,0,e.shape[0]-1),np.clip(i+p-1,0,e.shape[1]-1)]*X[p]*Y[q]
    return np.maximum(np.exp(o)-.02,0)
if __name__=='__main__':
    n=1024; yy,xx=np.mgrid[0:n,0:n]; az=((xx+.5)/n-.5)*np.pi; el=(.5-(yy+.5)/n)*np.pi; d=np.stack([np.cos(el)*np.sin(az),np.cos(el)*np.cos(az),np.sin(el)],-1); T=np.array([.90,.93,.92],np.float32)
    for k in A:
        f,s,rot,wb=SET[k]; env=rgb(W+'ph/h/'+f); im=tone(street(env,rot,d)*s*T*np.array(wb,np.float32)); os.makedirs(OUT+k,exist_ok=True); Image.fromarray(np.clip(np.round(im),0,255).astype(np.uint8)).save(OUT+k+'/street.webp',quality=90,method=6); print(k,env.shape,env.max(),'KB',os.path.getsize(OUT+k+'/street.webp')//1024)
        # check: the same directions in a finished picture of this room, where the glass is seen almost straight
        i=1; P=np.array([0,1.6,-6.4]); p=np.asarray(Image.open(OUT+f'{k}/w{i}.webp').convert('RGB').resize((1920,960),Image.BOX),np.float32) if os.path.exists(OUT+f'{k}/w{i}.webp') else None
        if p is None: continue
        y,x=np.mgrid[430:640,690:1230]; la=(.5-(y+.5)/960)*np.pi; lo=((x+.5)/1920-.5)*2*np.pi; q=np.stack([np.cos(la)*np.sin(lo),np.cos(la)*np.cos(lo),np.sin(la)],-1); mine=tone(street(env,rot,q)*s*T*np.array(wb,np.float32)); real=p[430:640,690:1230]
        Image.fromarray(np.clip(np.concatenate([real,mine],0),0,255).astype(np.uint8)).save(f'/tmp/claude-0/s/930610329952/scratchpad/street_{k}.png'); print('median difference picture - street',np.median(real-mine,axis=(0,1)).round(1),'median size',np.median(abs(real-mine)).round(1))
