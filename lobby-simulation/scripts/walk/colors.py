# every point of the walking room gets its own colour from the nearest places of the same surface that a picture shows cleanly: used only where no picture sees anything. Argument: room e|m|n. Run with venv-omni
import gzip,numpy as np,struct,json,sys,time,os; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import minimum_filter as mn
t0=time.time(); K=sys.argv[1]; W='/home/user/work/game/web/'; D=W+'data/'; O=D+'walk/'; plate=json.load(open(D+{'e':'','m':'ring/','n':'noise/'}[K]+'room.json'))['plate']; PL=json.load(open(O+'walk.json'))['places']
b=gzip.open(O+'mesh.gz').read(); nv,ni,nc=struct.unpack('<III',b[:12]); o=12+nc*24; q=np.frombuffer(b,np.int16,nv*3,o).reshape(3,nv); V=(np.cumsum(q.astype(np.int64),1).astype(np.int16)/3000.).T; o+=nv*6+(2 if nv%2 else 0); I=np.cumsum(np.frombuffer(b,np.int32,ni,o)).reshape(-1,3)
T=V[I]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(N,axis=1); N/=np.maximum(A,1e-12)[:,None]; S=T.mean(1); G=np.zeros((len(S),3),np.float32); Q=np.full(len(S),1e9)
def dep(f): z=np.frombuffer(gzip.open(f).read(),np.uint16).reshape(960,1920); return np.cumsum(z,1,dtype=np.uint64).astype(np.uint16)/3000.
for i,C in enumerate([[0,1.6,0]]+PL):
    f=W+plate if i==0 else O+f'{K}/w{i-1}.webp'
    if not os.path.exists(f): print('missing',f); continue
    p=np.asarray(Image.open(f).convert('RGB').resize((1920,960),Image.BOX),np.float32); z=dep(D+'depth0.gz' if i==0 else O+f'd{i-1}.gz'); zm=mn(z,5,mode='wrap')
    d=S-np.array(C); l=np.linalg.norm(d,axis=1); d/=l[:,None]; x=np.clip(((np.arctan2(d[:,0],-d[:,2])/(2*np.pi)+.5)*1920).astype(int),0,1919); y=np.clip(((.5-np.arcsin(np.clip(d[:,1],-1,1))/np.pi)*960).astype(int),0,959)
    cs=np.abs((d*N).sum(1)); tan=np.minimum(np.sqrt(1-np.minimum(cs*cs,1))/np.maximum(cs,.02),14); ok=(l<z[y,x]*1.015+.02)&(zm[y,x]>l/(1+.0095*tan)*.97-.015)&(l/np.maximum(cs,.15)<Q); G[ok]=p[y[ok],x[ok]]; Q[ok]=(l/np.maximum(cs,.15))[ok]
g=Q<1e9; print('surfaces seen',round(float(g.mean()*100),1),'% area',round(float(A[g].sum()/A.sum()*100),2),'%',round(time.time()-t0),'s',flush=True)
tr=cKDTree(np.c_[S[g],N[g]*.6]); GC=G[g]; c3=I.ravel(); n3=np.repeat(N,3,0); a3=np.repeat(np.maximum(A,1e-7),3); X=V[c3]*.94+np.repeat(S,3,0)*.06
d1,j1=tr.query(np.c_[X,n3*.6],k=8,workers=2); w=1/(d1+.012)**2; c=(GC[j1]*w[...,None]).sum(1)/w.sum(1)[:,None]; c*=np.clip(1.04-d1[:,0]*.4,.6,1)[:,None]
C=np.zeros((nv,3)); s=np.zeros(nv); [np.add.at(C[:,k],c3,c[:,k]*a3) for k in range(3)]; np.add.at(s,c3,a3); C=np.clip(np.round(C/np.maximum(s,1e-12)[:,None]),0,255).astype(np.uint8)
open(O+K+'/c.gz','wb').write(gzip.compress(np.diff(C.astype(np.int16),axis=0,prepend=np.zeros((1,3),np.int16)).astype(np.uint8).T.tobytes(),9)); print(K,'colours',round(os.path.getsize(O+K+'/c.gz')/1e6,2),'MB',round(time.time()-t0),'s')
