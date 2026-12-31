# Асхат without the ponytail: its points sink into the back of the head (they close the opening like a lid), the loose strands of the tail go
import json,struct,numpy as np,shutil,os
F='/home/user/work/game/data/Askhat.chr'; S='/home/user/work/case3/Askhat_full.chr'
if not os.path.exists(S): shutil.copy(F,S)
b=bytearray(open(S,'rb').read()); hl=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+hl]); o=4+hl; A=lambda q,t:np.frombuffer(b,t,h['attrs'][q][1],o+h['attrs'][q][0])
P=A('position','<f4').reshape(-1,3); N=A('normal','i1').reshape(-1,4); UV=A('uv','<f4').reshape(-1,2); I=A('index','<u2').reshape(-1,3); SI=A('skinIndex','u1').reshape(-1,4); SW=A('skinWeight','u1').reshape(-1,4)
mat=np.repeat(np.arange(3),np.array(h['groups'])//3); key=np.round(P,2); _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel(); C=UV[I].mean(1); cc=P[I].mean(1)
tail=(mat==1)&(((C[:,0]>.655)&(C[:,1]<.38))|((C[:,0]>.50)&(C[:,1]<.21)))&(cc[:,1]>4); inT=np.isin(w,np.unique(w[I[tail]])); inR=np.isin(w,np.unique(w[I[(mat<2)&~tail]])); ring=inT&inR; inner=inT&~inR&np.isin(np.arange(len(P)),np.unique(I[tail]))
c=P[ring].mean(0); print('tail',tail.sum(),'ring',ring.sum(),P[ring].min(0).round(1),P[ring].max(0).round(1),'inner',inner.sum()); r=P[ring]-c; u,s,vt=np.linalg.svd(r); n=vt[2]; n=n*np.sign(n[1]); print('looks to',n.round(2))
q=P[inner]-c; q=q-np.outer(q@n,n); R=np.linalg.norm(r,axis=1).mean(); d=np.linalg.norm(q,axis=1,keepdims=True); q=q*np.minimum(1,.55*R/np.maximum(d,1e-6)); P[inner]=c+q+n*.35; N[inner,:3]=np.round(n*127); k=np.where(ring)[0]; 
for i in np.where(inner)[0]: j=k[np.argmin(((P[k]-P[i])**2).sum(1))]; SI[i]=SI[j]; SW[i]=SW[j]
st=(mat==2)&(cc[:,1]>9.3)&(cc[:,2]<161); I[st]=I[st][:,:1]; print('strands hidden',st.sum())
open(F,'wb').write(bytes(b))
