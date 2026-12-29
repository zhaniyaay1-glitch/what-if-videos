# every point of the room gets its own colour, taken from the nearest places of the same surface that a picture shows cleanly. The game uses it where no picture knows what is behind a thing. Argument: '' for case 1, 'ring/' for case 2
import gzip,numpy as np,struct,json,sys,time; from PIL import Image; from scipy.spatial import cKDTree
t0=time.time(); K=sys.argv[1] if len(sys.argv)>1 else ''; W='/home/user/work/game/web/'; D=W+'data/'; cfg=json.load(open(D+K+'room.json'))
b=gzip.open(D+'room2.bin.gz').read(); nv,ni=struct.unpack('<II',b[:8]); V=np.frombuffer(b,np.int16,nv*3,8).reshape(-1,3)/3000.; I=np.cumsum(np.frombuffer(b,np.int32,ni,8+nv*6+(2 if nv%2 else 0))).reshape(-1,3)
pic=lambda u:np.asarray(Image.open(W+u).convert('RGB'),np.float32)
def dep(f,w,h): z=np.frombuffer(gzip.open(D+f).read(),np.uint16).reshape(h,w); return np.cumsum(z,1,dtype=np.uint64).astype(np.uint16)/3000.
from scipy.ndimage import minimum_filter as mn
P0=pic(cfg['plate']); D0=dep('depth0.gz',1920,960); FR=pic(cfg['front']['url']); fu=cfg['front']['uv']; BK=pic(cfg['back']['url']); bw,bh=cfg['back']['size']; bu=cfg['back']['uv']; DB=dep('back_d.gz',bw,bh); EX=pic(cfg.get('extraPic','data/extra.webp')); DE=dep('extra_d.gz',1920,960)
def bil(P,x,y): h,w=P.shape[:2]; x=np.clip(x-.5,0,w-1.001);y=np.clip(y-.5,0,h-1.001); a,c=x.astype(int),y.astype(int); fx,fy=(x-a)[:,None],(y-c)[:,None]; return (P[c,a]*(1-fx)+P[c,a+1]*fx)*(1-fy)+(P[c+1,a]*(1-fx)+P[c+1,a+1]*fx)*fy
T=V[I]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(N,axis=1); N/=np.maximum(A,1e-12)[:,None]
BW=np.array([[1/3]*3,[.62,.19,.19],[.19,.62,.19],[.19,.19,.62]]); S=np.einsum('kc,ncd->nkd',BW,T).reshape(-1,3); SN=np.repeat(N,4,0)
eye=np.array([0,1.6,0]); G=np.zeros((len(S),3),np.float32); Q=np.full(len(S),9.)
def look(C,zm,z,rect,fn,rank,px):
    global G,Q
    d=S-C; l=np.linalg.norm(d,axis=1); d/=l[:,None]; u=np.arctan2(d[:,0],-d[:,2])/(2*np.pi)+.5; v=.5-np.arcsin(np.clip(d[:,1],-1,1))/np.pi; qx=(u-rect[0])/(rect[2]-rect[0]); qy=(v-rect[1])/(rect[3]-rect[1]); h,w=z.shape; ok=(qx>.002)&(qx<.998)&(qy>.002)&(qy<.998)&(l>.05); x=np.clip((qx*w).astype(int),0,w-1); y=np.clip((qy*h).astype(int),0,h-1)
    cs=np.abs((d*SN).sum(1)); tan=np.minimum(np.sqrt(1-np.minimum(cs*cs,1))/np.maximum(cs,.02),14); near=l/(1+px*tan); ok&=(np.abs(l-z[y,x])<.012*l+.012+l*px*.5*tan)&(zm[y,x]>near*.975-.012)&(Q>rank); j=np.where(ok)[0]; G[j]=fn(u[j],v[j],qx[j],qy[j]); Q[j]=rank
def main(u,v,a,b): c=bil(P0,u*P0.shape[1],v*P0.shape[0]); f=(u>fu[0])&(u<fu[2])&(v>fu[1])&(v<fu[3]); c[f]=bil(FR,(u[f]-fu[0])/(fu[2]-fu[0])*FR.shape[1],(v[f]-fu[1])/(fu[3]-fu[1])*FR.shape[0]); return c
look(eye,mn(D0,7,mode='wrap'),D0,(0,0,1,1),main,1,.0115)
h3=bh//3
for k in range(3): z=DB[k*h3:(k+1)*h3]; p=BK[k*BK.shape[0]//3:(k+1)*BK.shape[0]//3]; look(eye,mn(z,5),z,bu,lambda u,v,a,b,p=p:bil(p,a*p.shape[1],b*p.shape[0]),2+k,.009)
for i,C in enumerate(cfg['extra']): z=DE[480*(i//2):480*(i//2)+480,960*(i%2):960*(i%2)+960]; p=EX[960*(i//2):960*(i//2)+960,1920*(i%2):1920*(i%2)+1920]; look(np.array(C),mn(z,3),z,(0,0,1,1),lambda u,v,a,b,p=p:bil(p,a*1920,b*960),6,.0125)
g=Q<9; print('places seen',round(g.mean()*100,1),'%',{int(q):int((Q==q).sum()) for q in np.unique(Q)},round(time.time()-t0,1),'s',flush=True)
tr=cKDTree(np.c_[S[g],SN[g]*.6]); GC=G[g]; c3=I.ravel(); n3=np.repeat(N,3,0); a3=np.repeat(np.maximum(A,1e-7),3); X=V[c3]*.94+np.repeat(T.mean(1),3,0)*.06
d1,j1=tr.query(np.c_[X,n3*.6],k=10,workers=3); d2,j2=tr.query(np.c_[X,-n3*.6],k=10,workers=3); sw=d2[:,0]<d1[:,0]; d1[sw]=d2[sw]; j1[sw]=j2[sw]
w=1/(d1+.012)**2; c=(GC[j1]*w[...,None]).sum(1)/w.sum(1)[:,None]; far=d1[:,0]; c*=np.clip(1.06-far*.45,.55,1)[:,None]
C=np.zeros((nv,3)); s=np.zeros(nv); [np.add.at(C[:,k],c3,c[:,k]*a3) for k in range(3)]; np.add.at(s,c3,a3); C=np.clip(np.round(C/np.maximum(s,1e-12)[:,None]),0,255).astype(np.uint8)
open(D+K+'room_c.gz','wb').write(gzip.compress(np.diff(C.astype(np.int16),axis=0,prepend=np.zeros((1,3),np.int16)).astype(np.uint8).T.tobytes(),9)); import os; print('file',round(os.path.getsize(D+K+'room_c.gz')/1e6,2),'MB, middle distance to a seen place',np.median(far).round(3),'m, 99%',np.percentile(far,99).round(2),round(time.time()-t0),'s')
