# after the ten places at eye height: which low places show what is still hidden (under the desk and the tables)? Run with the python of pick.py
import sys,time; sys.path.insert(0,'/home/user/work/walk'); from lib import *; t0=time.time()
V,I,ob=weld(); k=len(V); V=np.r_[V,[[-1.2,0,1.6],[-1.2,0,5.1],[-1.2,3.4,5.1],[-1.2,3.4,1.6]]]; I=np.r_[I,[[k,k+1,k+2],[k,k+2,k+3]]]
R=rayer(V,I); me=np.load(W+'free.npy'); sd=np.load(W+'sdf.npy'); X0,Y0,S=-9.5,-5.5,40; rs=np.random.RandomState(5)
def grid(step,off=0,need=.21): g=[(x,y) for x in np.arange(-7+off,7,step) for y in np.arange(-5+off,8.4,step)]; return np.array([(x,y) for x,y in g if me[int((y-Y0)*S),int((x-X0)*S)] and sd[int((y-Y0)*S),int((x-X0)*S)]>=need])
G=grid(.3,.1); G=G[(np.abs(G[:,0])<2.8)&(G[:,1]<.2)&(G[:,1]>-1.6)]; print(G.round(1).tolist()[::3]); n=7000; H0=rs.uniform(1.3,1.8,len(G)*n)
u=rs.rand(len(G)*n,2); az=u[:,0]*2*np.pi; el=np.radians(-65+u[:,1]*105); d=np.stack([np.sin(az)*np.cos(el),np.sin(el),-np.cos(az)*np.cos(el)],1); o=np.c_[np.repeat(G[:,0],n),H0,np.repeat(-G[:,1],n)]; w=np.cos(el)
def cast(o,d): loc,ir,it=R.intersects_location(o,d,multiple_hits=False); t=np.full(len(o),np.inf); t[ir]=np.linalg.norm(loc-o[ir],axis=1); f=np.full(len(o),-1); f[ir]=it; return t,f
t,f=cast(o,d); ok=t<30; o,d,t,f,w=o[ok],d[ok],t[ok],f[ok],w[ok]; H=o+d*t[:,None]; N=np.cross(V[I[f,1]]-V[I[f,0]],V[I[f,2]]-V[I[f,0]]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; cv=np.abs((d*N).sum(1)); print(len(G),'places to stand',len(H),'hits',round(time.time()-t0),'s',flush=True)
def q(e):
    v=H-e; l=np.linalg.norm(v,axis=1); v/=l[:,None]; tt,_=cast(np.repeat(e[None],len(H),0),v); cp=np.abs((v*N).sum(1)); return (tt>l*.995-.015)*np.clip(cp/np.maximum(cv,.05)/.2,0,1)
P=[[0,1.6,0]]+json.load(open('/home/user/work/game/web/data/walk/walk.json'))['places']; best=np.zeros(len(H)); W_=w/w.sum()
for p in P: best=np.maximum(best,q(np.array(p)))
un=best<.5; print('hidden now',(un*W_).sum().round(4),round(time.time()-t0),'s',flush=True)
st=np.repeat(np.arange(len(G)),n)[ok]; b=np.array([(un*w)[st==i].sum()/w[st==i].sum() for i in range(len(G))]); j=np.argsort(-b)[:12]; print('worst places to stand',[(G[i].round(1).tolist(),b[i].round(3)) for i in j])
C=[(x,h,-y) for x,y in grid(.25,.05,.18) for h in(.6,.8,.95,1.1,1.25) if abs(x)<3 and -1.6<y<.3]; print(len(C),'candidates'); H,N,cv,w2,un2=H[un],N[un],cv[un],w[un],None; b0=np.zeros(len(H)); Q=np.array([q(np.array(c)) for c in C])
for k in range(5):
    g=((np.maximum(Q,b0)-b0)*w2).sum(1); j=int(g.argmax()); b0=np.maximum(b0,Q[j]); print(k+1,np.round(C[j],2),'left hidden',((b0<.5)*w2).sum()/w.sum(),flush=True)
print(round(time.time()-t0),'s')
