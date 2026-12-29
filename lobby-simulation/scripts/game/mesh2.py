# room model, second pass: puts back the wooden box behind the desk (it was dropped by mistake: it has the same name as the key card) and splits long triangles, so that every place can carry its own colour
import gzip,numpy as np,struct
O='/home/user/work/game/web/data/room2.bin.gz'; b=gzip.open('/tmp/room.bin.before.gz').read(); nv,ni=struct.unpack('<II',b[:8]); V=np.frombuffer(b,np.int16,nv*3,8).reshape(-1,3).astype(np.int32); o=8+nv*6+(2 if nv%2 else 0); I=np.cumsum(np.frombuffer(b,np.int32,ni,o)).reshape(-1,3)
x0,x1,y0,y1,z0,z1=.35,.75,.90,.99,1.16,1.40   # three.js axes
bv=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]); q=[(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1)]
for f in q: k=len(V); V=np.r_[V,np.round(bv[list(f)]*3000).astype(np.int32)]; I=np.r_[I,[[k,k+1,k+2],[k,k+2,k+3]]]
eye=np.array([0,1.6,0])
for it in range(9):
    P=V/3000.; E=np.sort(np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]],1); key=E[:,0].astype(np.int64)*len(V)+E[:,1]; A,B=P[E[:,0]],P[E[:,1]]; L=np.linalg.norm(A-B,axis=1); ab=B-A; s=np.clip(((eye-A)*ab).sum(1)/np.maximum((ab*ab).sum(1),1e-9),0,1); d=np.linalg.norm(A+ab*s[:,None]-eye,axis=1); big=L>np.maximum(.35,.38*d)
    if not big.any(): break
    u,inv=np.unique(key[big],return_inverse=True); a,c=u//len(V),u%len(V); mid=len(V)+np.arange(len(u)); V=np.r_[V,np.round((V[a]+V[c])/2).astype(np.int32)]; M=np.full(len(key),-1); M[big]=mid[inv]; n=len(I); m=M.reshape(3,n).T; out=[]
    cnt=(m>=0).sum(1); out.append(I[cnt==0])
    j=np.where(cnt==3)[0]; t,h=I[j],m[j]; out+= [np.c_[t[:,0],h[:,0],h[:,2]],np.c_[h[:,0],t[:,1],h[:,1]],np.c_[h[:,2],h[:,1],t[:,2]],h]
    for e in range(3):
        r=[e,(e+1)%3,(e+2)%3]; j=np.where((cnt==1)&(m[:,e]>=0))[0]; t,h=I[j][:,r],m[j,e]; out+=[np.c_[t[:,0],h,t[:,2]],np.c_[h,t[:,1],t[:,2]]]
        j=np.where((cnt==2)&(m[:,r[2]]<0))[0]; t=I[j][:,r]; h0,h1=m[j,r[0]],m[j,r[1]]; out+=[np.c_[h0,t[:,1],h1],np.c_[t[:,0],h0,h1],np.c_[t[:,0],h1,t[:,2]]]
    I=np.concatenate(out); print(it,'triangles',len(I),'points',len(V),flush=True)
# neighbours next to each other in the file, so that it packs well
o=np.argsort(I.min(1),kind='stable'); I=I[o]
open(O,'wb').write(gzip.compress(struct.pack('<II',len(V),I.size)+V.astype(np.int16).tobytes()+(b'\0\0' if len(V)%2 else b'')+np.diff(I.ravel().astype(np.int64),prepend=0).astype(np.int32).tobytes(),9)); import os; print('size',os.path.getsize(O)/1e6,'MB, max index ok',I.max()<len(V))
