# splits long triangles, puts them in cells of the floor, writes data/walk/mesh.gz and data/walk/floor.gz
import sys,struct,gzip,os; sys.path.insert(0,'/home/user/work/walk'); from lib import *; OUT='/home/user/work/game/web/data/walk/'
z=np.load(W+'kept.npz'); V=np.round(z['V']*3000).astype(np.int64); I=z['I'].astype(np.int64)
for it in range(9):
    P=V/3000.; E=np.sort(np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]],1); key=E[:,0]*len(V)+E[:,1]; big=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)>1.3
    if not big.any(): break
    u,inv=np.unique(key[big],return_inverse=True); a,c=u//len(V),u%len(V); mid=len(V)+np.arange(len(u)); V=np.r_[V,np.round((V[a]+V[c])/2).astype(np.int64)]; M=np.full(len(key),-1); M[big]=mid[inv]; n=len(I); m=M.reshape(3,n).T; out=[]
    cnt=(m>=0).sum(1); out.append(I[cnt==0]); j=np.where(cnt==3)[0]; t,h=I[j],m[j]; out+= [np.c_[t[:,0],h[:,0],h[:,2]],np.c_[h[:,0],t[:,1],h[:,1]],np.c_[h[:,2],h[:,1],t[:,2]],h]
    for e in range(3):
        r=[e,(e+1)%3,(e+2)%3]; j=np.where((cnt==1)&(m[:,e]>=0))[0]; t,h=I[j][:,r],m[j,e]; out+=[np.c_[t[:,0],h,t[:,2]],np.c_[h,t[:,1],t[:,2]]]
        j=np.where((cnt==2)&(m[:,r[2]]<0))[0]; t=I[j][:,r]; h0,h1=m[j,r[0]],m[j,r[1]]; out+=[np.c_[h0,t[:,1],h1],np.c_[t[:,0],h0,h1],np.c_[t[:,0],h1,t[:,2]]]
    I=np.concatenate(out)
P=V/3000.; c=P[I].mean(1); cell=(np.floor((c[:,0]+9.5)/2.8).astype(int))*100+np.floor((c[:,2]+9.5)/2.8).astype(int)*2+(c[:,1]>2.4)
o=np.lexsort((I.min(1),cell)); I=I[o]; cell=cell[o]; ids,st,ct=np.unique(cell,return_index=True,return_counts=True)
# points in the order of their first use, so that the file packs well
u,first=np.unique(I.ravel(),return_index=True); od=u[np.argsort(first)]; new=np.full(len(V),-1); new[od]=np.arange(len(od)); V=V[od]; I=new[I]; P=V/3000.
tab=[]
for s,n in zip(st,ct): q=P[I[s:s+n].ravel()]; m=(q.min(0)+q.max(0))/2; tab+=[s*3,n*3,*m,np.linalg.norm(q-m,axis=1).max()]
b=struct.pack('<III',len(V),I.size,len(ids))+np.array(tab,'<f4').tobytes()+np.diff(V,axis=0,prepend=0).astype('<i4').astype('<i2').tobytes(order='F')+(b'\0\0' if len(V)%2 else b'')+np.diff(I.ravel(),prepend=0).astype('<i4').tobytes()
assert np.abs(np.diff(V,axis=0,prepend=0)).max()<65536
open(OUT+'mesh.gz','wb').write(gzip.compress(b,9)); np.savez(W+'final.npz',P=P,I=I); print('points',len(V),'triangles',len(I),'cells',len(ids),'file MB',round(os.path.getsize(OUT+'mesh.gz')/1e6,2))
sd=np.load(W+'sdf.npy'); q=np.clip(np.round(sd*100)+60,0,255).astype(np.uint8); open(OUT+'floor.gz','wb').write(gzip.compress(struct.pack('<IIfff',q.shape[1],q.shape[0],-9.5,-5.5,40)+q.tobytes(),9)); print('floor',q.shape,os.path.getsize(OUT+'floor.gz'))
