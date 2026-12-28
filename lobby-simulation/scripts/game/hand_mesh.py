# the player's hands: real hands with a suit sleeve, taken from the high quality people, ready for the finger tracking of the headset
import json,struct,numpy as np,sys; sys.path.insert(0,'/home/user/work/act'); from rig import *
nzv=lambda v:v/np.linalg.norm(v)
def mat(q): I=np.eye(3); return np.stack([qr(np.asarray(q),I[k]) for k in range(3)],1)
for out,char in(('m','Business_Male_02'),('f','Business_Female_04')):
    b=open(f'/home/user/work/game/data/{char}.chr','rb').read(); hl=struct.unpack('<I',b[:4])[0]; d=json.loads(b[4:4+hl]); o=4+hl; g=lambda k,t:np.frombuffer(b,t,d['attrs'][k][1],o+d['attrs'][k][0]); P=g('position','<f4').reshape(-1,3); N=g('normal','i1').reshape(-1,4)[:,:3]/127; UV=g('uv','<f4').reshape(-1,2); SI=g('skinIndex','u1').reshape(-1,4); SW=g('skinWeight','u1').reshape(-1,4)/255; I=g('index','<u2').reshape(-1,3)
    bind=np.array(d['bind']).reshape(4,4).T; inv=np.array(d['inv']).reshape(-1,4,4).transpose(0,2,1); tr=d['tree']; W=[];X=[]
    for x in tr:
        if x['par']<0: W.append(np.array(x['q'])); X.append(np.array(x['p']))
        else: W.append(qm(W[x['par']],np.array(x['q']))); X.append(X[x['par']]+qr(W[x['par']],np.array(x['p'])))
    ti={x['n']:i for i,x in enumerate(tr)}; head=dict(sides={}); parts=[]; off=0
    def add(a):
        global off
        u=a.tobytes(); r=[off,a.size]; parts.append(u); off+=len(u); p=(-off)%4; parts.append(b'\0'*p); off+=p; return r
    CUT=24 if out=='m' else 21
    for sd in'LR':
        nm=['Forearm','Hand']+['Finger'+k for k in('0','01','02','1','11','12','2','21','22','3','31','32','4','41','42')]; full=[f'Bip01_{sd}_{n}' for n in nm]; bi=[d['bones'].index(n) for n in full]; w=np.zeros((len(P),len(nm)))
        for k,i in enumerate(bi): w[:,k]=((SI==i)*SW).sum(1)
        tot=w.sum(1); M=np.stack([np.block([[mat(W[ti[n]]),X[ti[n]][:,None]],[np.zeros((1,3)),1]])@inv[i]@bind for n,i in zip(full,bi)]); v4=np.c_[P,np.ones(len(P))]; w2=w/np.maximum(tot[:,None],1e-6); R=np.einsum('vk,kij,vj->vi',w2,M,v4)[:,:3]; Rn=nz(np.einsum('vk,kij,vj->vi',w2,M[:,:3,:3],N))
        wr=X[ti[full[1]]]; el=X[ti[full[0]]]; ax=nzv(wr-el); along=(wr-R)@ax; ok=(tot>.45)&(along<CUT); T=I[ok[I].all(1)]; mats=np.repeat(range(len(d['groups'])),np.array(d['groups'])//3); keep=np.array(['body' in d['mats'][m] for m in mats])[ok[I].all(1)]; T=T[keep]; u,iv=np.unique(T,return_inverse=True); T=iv.reshape(-1,3)
        # close the end of the sleeve, so that nobody looks into it
        E={}
        for a,b_,c_ in T:
            for e in((a,b_),(b_,c_),(c_,a)): E[tuple(sorted(e))]=E.get(tuple(sorted(e)),0)+1
        al=along[u]; key=np.round(P[u],3); far=al>CUT-7; cn=None; rim={v for e,k in E.items() if k==1 and far[list(e)].all() for v in e}; pts=np.array(sorted(rim)); ctr=R[u][pts].mean(0); d0=np.argmin(np.linalg.norm(R[u][pts]-ctr,axis=1)); print('   sleeve end:',len(pts),'edge points, from the wrist',al[pts].min().round(1),'-',al[pts].max().round(1),'cm'); cap=[e for e,k in E.items() if k==1 and far[list(e)].all()]
        # frames as the headset gives them: -z along the bone, y out of the back of the hand
        c=lambda n:X[ti[f'Bip01_{sd}_{n}']]; f2=nzv(c('Finger2')-wr); acr=nzv(c('Finger1')-c('Finger4')); back=nzv(np.cross(f2,acr)); back=back if (sd=='R')==(np.dot(np.cross(f2,acr),back)>0) else back
        zc=qr(W[ti[f'Bip01_{sd}_Finger2']],np.array([0,0,1.])); back=-np.cross(zc,f2); back=nzv(back-f2*(back@f2))   # bending the fingers goes away from the back of the hand
        fr={}
        for k,n in enumerate(nm):
            q=W[ti[full[k]]]; p=X[ti[full[k]]]
            if n=='Forearm': fw,up=ax,back
            elif n=='Hand': fw,up=f2,back
            else:
                base=n[:7]; ch={7:base+'1',8:None if n.endswith('2') else base+'2'}[len(n)]; fw=nzv((c(ch) if ch else p*2-c(base+'1'))-p); z=qr(q,np.array([0,0,1.])); z=nzv(z-fw*(z@fw)); up=-np.cross(z,fw)
            z=-fw; up=nzv(up-z*(up@z)); x=np.cross(up,z); F=np.stack([x,up,z],1); fr[n]=(F.T@mat(q),p)   # rest rotation seen from the headset frame
        head['sides'][sd]=dict(bones=nm,rel=[fr[n][0].T.reshape(-1).round(6).tolist() for n in nm],inv=[(inv[i]@bind).T.reshape(-1).round(7).tolist() for i in bi],len=float(np.linalg.norm(c('Finger2')-wr)),arm=float(np.linalg.norm(wr-el)),n=len(u)+1,index=add(np.concatenate([T,np.array([(a,b_,len(u)) for a,b_ in cap])]).astype('<u2')),pos=add(np.r_[P[u],P[u][pts].mean(0)[None]].astype('<f4')),nor=add((np.c_[np.round(np.r_[N[u],-nzv(np.linalg.inv(np.einsum('k,kij->ij',w2[u][pts].mean(0),M))[:3,:3]@ax)[None]]*127),np.zeros(len(u)+1)]).astype('i1')),uv=add(np.r_[UV[u],UV[u][pts[d0]][None]].astype('<f4')))
        wa=np.r_[w2[u],np.eye(len(nm))[:1]]; o4=np.argsort(-wa,1)[:,:4]; ww=np.take_along_axis(wa,o4,1); ww/=ww.sum(1,keepdims=True); head['sides'][sd].update(si=add(o4.astype('u1')),sw=add(ww.astype('<f4')),chk=[float(np.dot(back,[0,1,0]).round(2)),len(T)]); print(out,sd,'triangles',len(T),'points',len(u),'back of hand points',back.round(2),'uv',UV[u].min(0).round(2),UV[u].max(0).round(2))
    hb=json.dumps(head).encode(); hb+=b' '*(-(4+len(hb))%4); open(f'/home/user/work/game/web/data/hands_{out}.bin','wb').write(struct.pack('<I',len(hb))+hb+b''.join(parts))
