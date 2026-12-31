# how near something stands in front of each point of a picture: 0 at its edge .. 1 well beside it. With it a picture fades out softly there and no outline of a leaf or a post stays on shiny wood and marble.
# Each value is 84*kind + 4*nearness(0..20). Kind 2: a level surface (floor, table), 0: anything else, 1: at the border of both. So the foot of a post is never painted on the floor behind it
import sys,gzip,json,os,numpy as np; sys.path.insert(0,'/home/user/work/walk'); from lib import *; from PIL import Image
G='/home/user/work/game/web/data/'; J=json.load(open(G+'walk/walk.json'))['places']; f=np.load(W+'final.npz'); R=rayer(f['P'],f['I']); T=f['P'][f['I']]; NN=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); NN/=np.maximum(np.linalg.norm(NN,axis=1,keepdims=True),1e-12)
w,h=1920,960; y,x=np.mgrid[0:h,0:w]; lat=(.5-(y+.5)/h)*np.pi; lon=((x+.5)/w-.5)*2*np.pi; V=np.stack([np.cos(lat)*np.sin(lon),np.sin(lat),-np.cos(lat)*np.cos(lon)],-1).astype(np.float32); FAR=13.
def one(i):
    u=np.frombuffer(gzip.open(W+'depth_raw/'+('h.gz' if i<0 else f'd{i}.gz')).read(),np.uint16).reshape(h,w); D=(np.cumsum(u.astype(np.uint32),1).astype(np.uint16)/3000).astype(np.float32)
    C=np.array([0,1.6,0] if i<0 else J[i],np.float32); tri=R.intersects_first(np.repeat(C[None],h*w,0),V.reshape(-1,3)); n=np.where(tri[:,None]>=0,NN[np.maximum(tri,0)],0).reshape(h,w,3).astype(np.float32)
    v=V; d=D; c=(n*v).sum(-1); bad=np.abs(c)<.03; flat=np.abs(n[...,1])>.99; n[bad]=v[bad]; c=np.where(bad,1,c); k=d*c   # the plane of every point: n.p = k (from the camera)
    best=np.full(d.shape,99.,np.float32); st=1/np.maximum(np.cos(lat),.08); yy,xx=np.mgrid[0:h,0:w]
    for r in (3,4.5,6,7.5,9,10.5,12,13.5):
        for a in np.arange(0,16)*np.pi/8+r:
            Y=np.clip(np.round(yy+r*np.sin(a)).astype(int),0,h-1); X=np.round(xx+r*np.cos(a)*st).astype(int)%w; q=V[Y,X]; t=k/np.where(np.abs((n*q).sum(-1))<1e-3,1e-3,(n*q).sum(-1)); t=np.where(t<=0,1e3,t); m=(D[Y,X]<np.minimum(t,1e3)*.95-.03)&(D[Y,X]<d*.97)&(best>50); best[m]=r
    s=np.clip((best-3)/(FAR-3),0,1)
    for _ in range(4): p=np.pad(s,1,mode='edge'); p[:,0]=p[:,-2]; p[:,-1]=p[:,1]; s=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]+2*p[1:-1,1:-1])/6
    P=v*d[...,None]; near=np.zeros_like(flat); lim=.005*d
    for a in(-1,0,1):   # the border itself: the level surface begins right there, not somewhere behind a post
        for b in(-1,0,1):
            if a or b: Q=np.roll(P,(a,b),(0,1)); near|=np.roll(flat,(a,b),(0,1))&(np.linalg.norm(P-Q,axis=-1)<lim/np.maximum(np.roll(np.abs(c),(a,b),(0,1)),.08))
    im=Image.fromarray((np.where(flat,2,np.where(near,1,0))*84+np.round(s*20)*4).astype(np.uint8)); o=G+'walk/s'+('h' if i<0 else str(i))+'.webp'; im.save(o,lossless=True,quality=100,method=6); return i,round(float((s<.98).mean()),3),os.path.getsize(o)//1024
if __name__=='__main__':
    for i in map(int,sys.argv[1:]): print(*one(i),flush=True)
