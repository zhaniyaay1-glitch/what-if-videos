import sys,time; sys.path.insert(0,'/home/user/work/walk'); from lib import *; t0=time.time()
V,I,ob=weld(); 
# the closing wall behind the reception wall
k=len(V); V=np.r_[V,[[-1.2,0,1.6],[-1.2,0,5.1],[-1.2,3.4,5.1],[-1.2,3.4,1.6]]]; I=np.r_[I,[[k,k+1,k+2],[k,k+2,k+3]]]
R=rayer(V,I); me=np.load(W+'free.npy'); sd=np.load(W+'sdf.npy'); X0,Y0,S=-9.5,-5.5,40; rs=np.random.RandomState(3)
def grid(step,off=0,need=.21): g=[(x,y) for x in np.arange(-7+off,7,step) for y in np.arange(-5+off,8.4,step)]; return np.array([(x,y) for x,y in g if me[int((y-Y0)*S),int((x-X0)*S)] and sd[int((y-Y0)*S),int((x-X0)*S)]>=need])
G=grid(.9,.1); C=np.r_[[[0,0]],grid(.75,.3,.27)]; n=2200; print(len(G),'places to stand',len(C),'candidates')
u=rs.rand(len(G)*n,2); az=u[:,0]*2*np.pi; el=np.radians(-62+u[:,1]*105); d=np.stack([np.sin(az)*np.cos(el),np.sin(el),-np.cos(az)*np.cos(el)],1); o=np.repeat(np.c_[G[:,0],np.full(len(G),1.6),-G[:,1]],n,0); w=np.cos(el)
def cast(o,d): loc,ir,it=R.intersects_location(o,d,multiple_hits=False); t=np.full(len(o),np.inf); t[ir]=np.linalg.norm(loc-o[ir],axis=1); f=np.full(len(o),-1); f[ir]=it; return t,f
t,f=cast(o,d); ok=t<30; o,d,t,f,w=o[ok],d[ok],t[ok],f[ok],w[ok]; H=o+d*t[:,None]; N=np.cross(V[I[f,1]]-V[I[f,0]],V[I[f,2]]-V[I[f,0]]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; print('hits',len(H),round(time.time()-t0),'s',flush=True)
Q=np.zeros((len(C),len(H)),np.float32); cv=np.abs((d*N).sum(1))
for i,c in enumerate(C):
    e=np.array([c[0],1.6,-c[1]]); v=H-e; l=np.linalg.norm(v,axis=1); v/=l[:,None]; tt,_=cast(np.repeat(e[None],len(H),0),v); vis=tt>l*.995-.015; cp=np.abs((v*N).sum(1)); 
    Q[i]=vis*np.clip((t/l)*np.sqrt(cp/np.maximum(cv,.05)),0,1)**.5*np.clip(cp/.08,0,1)
    if i%40==0: print(i,round(time.time()-t0),'s',flush=True)
np.savez(W+'pick.npz',Q=Q,C=C,G=G,w=w)
best=Q[0].copy(); L=[0]; W_=w/w.sum(); print('desk only',(best*W_).sum().round(3),'unseen',((best<=0)*W_).sum().round(3))
for k in range(14):
    g=((np.maximum(Q,best)-best)*W_).sum(1)+.6*(((Q>.15)&(best<=.15))*W_).sum(1); j=int(g.argmax()); L.append(j); best=np.maximum(best,Q[j]); print(k+1,C[j].round(2),'quality',(best*W_).sum().round(3),'unseen',((best<=.05)*W_).sum().round(4),flush=True)
