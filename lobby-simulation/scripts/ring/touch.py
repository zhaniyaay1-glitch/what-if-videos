# do the bodies pass through the desk, the furniture or each other? Real skin against the real room. Argument: folder of the .act files
import bpy
import sys,json,gzip,struct,numpy as np; sys.argv_=sys.argv[:]; D=sys.argv[1]; W='/home/user/work/'; sys.path[:0]=[W+'act',W+'game']; sys.argv=['x','none']; import pack; from rig import *; from meshcheck import Skin; from mathutils.bvhtree import BVHTree; from mathutils import Vector
b=gzip.decompress(open(W+'game/web/data/room.bin.gz','rb').read()); n,m=struct.unpack('<II',b[:8]); V=np.frombuffer(b,'<i2',n*3,8).reshape(-1,3)/3000.; o=8+n*6+(2 if n%2 else 0); T=np.cumsum(np.frombuffer(b,'<i4',m,o)).reshape(-1,3); BV=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(int(i) for i in t) for t in T]); print('room',n,m//3,V.min(0).round(2),V.max(0).round(2))
J=json.load(open(D+'time.json')); names=[(k,*v) for k,v in J['scenes'].items()]+[(k,*v) for k,v in J['loops'].items()]; nm=lambda t:next((k for k,a,b in names if a<=t<b),'?')
STEP=int(sys.argv_[2]) if len(sys.argv_)>2 else 12; PO={}; CH=dict(madina='Business_Female_03',gulnar='Gulnar',dana='Business_Female_04'); only=sys.argv_[3].split(',') if len(sys.argv_)>3 else list(CH)
for c in only:
    h,Q,R,_,Vv=pack.load(D+c+'.act'); fr=np.arange(0,len(R),STEP); fr=fr[Vv[fr]>.5]; A=Actor('x',CH[c],1); N=len(fr); Wq=np.zeros((N,len(A.B),4)); P=np.zeros((N,len(A.B),3)); q=Q[fr]
    for j,p in enumerate(A.par):
        if p<0: Wq[:,j]=R[fr,3:]; P[:,j]=R[fr,:3]
        else: Wq[:,j]=qm(Wq[:,p],q[:,j]); P[:,j]=P[:,p]+qr(Wq[:,p],np.broadcast_to(A.rp[j],(N,3)))
    A.W=Wq; A.P=P; S=Skin(CH[c]); bad={}; seg=[(j,A.par[j]) for j in range(len(A.B)) if A.par[j]>0 and any(k in A.B[j] for k in('Hand','Finger','Forearm','Foot','Toe','Calf','UpperArm','Thigh','Head','Clavicle'))]; hv=np.where(S.part('L',('Hand','Finger'))|S.part('R',('Hand','Finger')))[0]; low={}
    for i,f in enumerate(fr):
        for j,p in seg:
            a,e=P[i,p],P[i,j]; d=e-a; l=np.linalg.norm(d)
            if l<.01: continue
            x=BV.ray_cast(Vector(a),Vector(d/l),l)
            if x[0] is not None: bad.setdefault((nm(f/30),A.B[j].replace('Bip01_','')),[]).append((round(f/30,1),tuple(round(v,2) for v in x[0])))
        v=S.world(A,i)[hv]; inside=(np.abs(v[:,0])<1.2)&(v[:,2]>-1.095)&(v[:,2]<-.55)&(v[:,1]<1.098)&(v[:,1]>.95) if c!='dana' else np.zeros(len(v),bool)
        if inside.any(): low.setdefault(nm(f/30),[]).append((round(f/30,1),round(float((1.1-v[inside,1]).max()*100),1)))
        PO.setdefault(int(f),{})[c]=P[i]
    print('==',c,N,'frames'); [print('  bone through something',k,len(x),x[0],x[-1]) for k,x in sorted(bad.items(),key=lambda z:z[1][0][0])[:26]]; [print('  hand inside the counter, cm',k,len(x),max(y[1] for y in x),x[0]) for k,x in low.items()]
if len(only)==3:
    near={}
    for f,p in PO.items():
        for a,b_ in(('madina','gulnar'),('madina','dana'),('gulnar','dana')):
            if a in p and b_ in p:
                d=np.linalg.norm(p[a][:,None]-p[b_][None],axis=-1).min()
                if d<.12: near.setdefault((nm(f/30),a,b_),[]).append((round(f/30,1),round(float(d),2)))
    print('== too near each other',{k:(len(v),min(x[1] for x in v)) for k,v in near.items()})
