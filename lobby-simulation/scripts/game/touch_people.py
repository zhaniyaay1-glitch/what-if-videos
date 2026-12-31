import sys,json; W='/home/user/work/'; sys.path[:0]=[W+'act',W+'game']; a_=sys.argv; case=a_[1]; sys.argv=['x','none']; import pack; from rig import *
C,na,ca,nb,cb=dict(noise=('act/c3/','askhat','Askhat','nurlan','Nurlan'),ring=('act/c2/','madina','Business_Female_03','gulnar','Gulnar'))[case]; J=json.load(open(W+C+'time.json'))
def pos(n,c):
    h,Q,R,M,V=pack.load(W+C+n+'.act'); A=Actor('x',c,1); N=len(R); P={0:R[:,:3]}; Wq={0:R[:,3:]}; root=None
    for j,p in enumerate(A.par):
        if p<0: P[j]=R[:,:3]; Wq[j]=R[:,3:]
        else: P[j]=P[p]+qr(Wq[p],np.broadcast_to(A.rp[j],(N,3))); Wq[j]=qm(Wq[p],Q[:,j])
    return A,{k:P[i] for k,i in A.i.items()},V
def seg(p,a,b): d=b-a; t=np.clip(((p-a)*d).sum(-1)/np.maximum((d*d).sum(-1),1e-9),0,1); return np.linalg.norm(p-a-d*t[:,None],axis=1)
A,PA,VA=pos(na,ca); B,PB,VB=pos(nb,cb)
PT=[s+x for s in('L_','R_') for x in('Hand','Finger1','Finger12','Finger22','Finger32','Finger42','Finger02','Forearm')]
SG=[(s+a,s+b,r) for s in('L_','R_') for a,b,r in(('UpperArm','Forearm',.05),('Forearm','Hand',.04),('Hand','Finger2',.035))]+[('Pelvis','Spine2',.15),('Spine2','Neck',.13),('Neck','Head',.09)]
for (P,Q,who) in((PB,PA,nb+' -> '+na),(PA,PB,na+' -> '+nb)):
    best=np.full(len(VA),9.); wh=np.empty(len(VA),object)
    for q in PT:
        for a,b,r in SG:
            d=seg(P[q],Q[a],Q[b])-r-(.012 if 'Finger' in q else .03); m=d<best; best[m]=d[m]; wh[m]=q+' in '+a
    best[(np.ravel(VA)<.5)|(np.ravel(VB)<.5)]=9
    for n,(s,e) in {**J['scenes'],**J['loops']}.items():
        i,j=int(s*30)+1,min(int(e*30),len(best)); k=i+int(np.argmin(best[i:j]))
        if best[k]<.02: print(who,n,'at',round(k/30-s,2),'gap cm',round(best[k]*100,1),wh[k],'frames under 0:',int((best[i:j]<0).sum()))
