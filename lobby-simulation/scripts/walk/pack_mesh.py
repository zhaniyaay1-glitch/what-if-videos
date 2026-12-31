# the walking model for the browser: only what can be seen from where the student may stand, long triangles split, ordered in cells
import sys,time,struct,gzip,os; sys.path.insert(0,'/home/user/work/walk'); from lib import *; t0=time.time(); OUT='/home/user/work/game/web/data/walk/'; os.makedirs(OUT,exist_ok=True)
V,I,ob=weld(); info=json.load(open(W+'info.json')); say=lambda *a:print(round(time.time()-t0),'s',*a,flush=True)
def add(V,I,ob,x0,x1,y0,y1,z0,z1):   # a box, blender axes
    b=np.array([[x,z,-y] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]); k=len(V); q=[(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1)]; f=[t for a in q for t in((a[0],a[1],a[2]),(a[0],a[2],a[3]))]; return np.r_[V,b],np.r_[I,np.array(f)+k],np.r_[ob,np.full(12,-1)]
V,I,ob=add(V,I,ob,-1.2,-1.08,-5,-1.66,0,3.3); V,I,ob=add(V,I,ob,-1.218,-1.2,-5,-1.66,0,.12)
R=rayer(V,I); me=np.load(W+'free.npy'); sd=np.load(W+'sdf.npy'); X0,Y0,S=-9.5,-5.5,40
G=np.array([(x,y) for x in np.arange(-6.9,7,.8) for y in np.arange(-4.9,8.4,.8) if me[int((y-Y0)*S),int((x-X0)*S)]]); G=np.r_[[[0,0],[.5,-.3],[-.6,-.3]],G]; rs=np.random.RandomState(2)
T=V[I]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(N,axis=1)/2; seen=np.zeros(len(I),bool)
for k,g in enumerate(G):
    j=np.where(~seen)[0]; r=rs.dirichlet((1.,1.,1.),len(j)).astype(np.float32); p=(T[j]*r[...,None]).sum(1); e=np.array([g[0],1.62+.12*rs.randn(),-g[1]]); d=p-e; l=np.linalg.norm(d,axis=1); d/=l[:,None]; loc,ir,it=R.intersects_location(np.repeat(e[None],len(j),0),d,multiple_hits=False); t=np.full(len(j),99.); t[ir]=np.linalg.norm(loc-e,axis=1); seen[j[t>l*.998-.004]]=1
    if k%30==0: say(k,'of',len(G),'seen',seen.sum())
    if time.time()-t0>95: say('stopped at',k); break
# big triangles always stay; neighbours of seen ones too, so that no holes appear
vs=np.zeros(len(V),bool); vs[I[seen].ravel()]=1; keep=seen|(ar>.02)|(vs[I].sum(1)>=2); say('kept',keep.sum(),'of',len(I)); np.savez(W+'kept.npz',V=V,I=I[keep],ob=ob[keep])
