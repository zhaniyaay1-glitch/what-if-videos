"""Stickman rig: one seamless skinned body, a round head and a face drawn on the head surface.
Axes: +X forward, +Y the character's left, +Z up. Metres."""
import numpy as np, os
from scipy import sparse
def V(*a): return np.array(a,float)
def nrm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def rot(axis,a):
    x,y,z=nrm(np.asarray(axis,float)); c,s=np.cos(a),np.sin(a); C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def ypr(yaw,pitch,roll): return rot((0,0,1),yaw)@rot((0,1,0),pitch)@rot((1,0,0),roll)   # pitch>0 leans forward
UA,FA,TH,SH=.285,.265,.42,.40; ANK=.052; FOOT=.125; SPINE=.55; HEADR=.232; HANDL=.068
SIDES=(('L',1),('R',-1))
def ik(a,b,l1,l2,pole):
    d=b-a; L=np.linalg.norm(d); m=(l1+l2)*.9985
    if L>m:                                  # soft stretch, no popping
        k=1+(L/m-1); l1,l2=l1*k,l2*k
    u=d/max(L,1e-6); p=pole-u*np.dot(pole,u); p=p/max(np.linalg.norm(p),1e-6)
    x=(L*L+l1*l1-l2*l2)/(2*L); h=np.sqrt(max(l1*l1-x*x,0)); return a+u*x+p*h
def curve(P,sig,n):
    """Rounded centre line through joints P. sig: smoothing length per joint."""
    P=np.asarray(P,float); seg=np.linalg.norm(np.diff(P,axis=0),axis=1); cum=np.r_[0,np.cumsum(seg)]; T=cum[-1]
    m=160; s=np.linspace(0,T,m); Q=np.stack([np.interp(s,cum,P[:,k]) for k in range(3)],1)
    sg=np.interp(s,cum,np.r_[sig[0],sig,sig[-1]] if len(sig)==len(P)-2 else sig)
    ext=m//2; A=2*Q[0]-Q[1:ext+1][::-1]; B=2*Q[-1]-Q[-ext-1:-1][::-1]; E=np.concatenate([A,Q,B]); se=(np.arange(len(E))-ext)*(T/(m-1))
    W=np.exp(-.5*((s[:,None]-se[None])/sg[:,None])**2); W/=W.sum(1,keepdims=True); Q=W@E
    c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; c/=c[-1]; q=np.linspace(0,1,n)
    # keep joints at their rest parameter: remap by joint fraction
    return np.stack([np.interp(q,s/T,Q[:,k]) for k in range(3)],1)
def frames(C,ref):
    t=nrm(np.gradient(C,axis=0)); R=np.zeros((len(C),3,3)); n=ref-t[0]*np.dot(ref,t[0]); n/=np.linalg.norm(n)
    for i in range(len(C)):
        if i:
            v=np.cross(t[i-1],t[i]); s=np.linalg.norm(v)
            if s>1e-9: n=rot(v,np.arctan2(s,np.dot(t[i-1],t[i])))@n
            n=n-t[i]*np.dot(n,t[i]); n/=np.linalg.norm(n)
        R[i]=np.stack([n,np.cross(t[i],n),t[i]],1)
    return R
NS,NL,NF=18,26,9
def handframe(d,n):
    d=nrm(d); n=nrm(n-d*np.dot(n,d)); return d,n,np.cross(n,d)     # direction, palm normal, side
def finger(palm,d,n,s,sd,i,curl,spread):
    if i==3:                                 # thumb
        b=palm-s*sd*.034-d*.010; q=nrm(-s*sd*(.85-.5*curl)+d*.55+n*(.15+.75*curl)); r=nrm(d*.8-s*sd*(.45-.6*curl)+n*(.2+.8*curl)); return [b,b+q*.042,b+q*.042+r*.040]
    o=(i-1); b=palm+d*.026+s*o*.0325; a=.18+curl*.95; f=nrm(d+s*o*spread*.32); P=[b]; ang=curl*.45+.05
    for L in(.040,.033,.026): P.append(P[-1]+(f*np.cos(ang)+n*np.sin(ang))*L); ang+=a
    return P
def chains(J):
    """J: joint dictionary -> list of (curve points, frames). Same order for rest and pose."""
    out=[]; T=J['T']; f=T[:,0]
    c=curve(J['spine'],[.08]*len(J['spine']),NS); out.append((c,frames(c,f),J.get('breath')))
    for S,sd in SIDES:
        d,n,s=handframe(J['hd'+S],J['hn'+S]); palm=J['wr'+S]+d*HANDL
        c=curve([J['ar'+S],J['sh'+S],J['el'+S],J['wr'+S],palm+d*.012],[.03,.04,.055,.03,.02],NL); R=frames(c,f)
        w=R[-1]; phi=np.arctan2(np.dot(s,w[:,1]),np.dot(s,w[:,0])); r0=J['tw0'+S] if 'tw0'+S in J else phi
        phi=r0+(phi-r0+np.pi)%(2*np.pi)-np.pi; J['phi'+S]=phi; u=np.clip((np.linspace(0,1,NL)-.4)/.55,0,1); u=u*u*(3-2*u)
        R=np.stack([R[i]@rot((0,0,1),phi*u[i]) for i in range(NL)]); out.append((c,R,None))
        for i in range(4):
            P=finger(palm,d,n,s,sd,i,J['cu'+S],J['sp'+S]); c=curve(P,[.008]*len(P),NF); out.append((c,frames(c,s),None))
    for S,sd in SIDES:
        c=curve([J['lr'+S],J['hp'+S],J['kn'+S],J['an'+S],J['to'+S]],[.03,.035,.062,.034,.02],NL); out.append((c,frames(c,f),None))
    return out
def lerp(a,b,t): return a+(b-a)*t
RAD=[lambda s:np.interp(s,[0,.15,.5,.8,1],[.074,.078,.071,.076,.056])]
for _ in SIDES:
    RAD.append(lambda s:np.interp(s,[0,.12,.45,.8,.9,1],[.05,.052,.045,.040,.049,.042]))
    for i in range(4): RAD.append((lambda s:np.interp(s,[0,1],[.0195,.0185])) if i<3 else (lambda s:np.interp(s,[0,1],[.0215,.019])))
for _ in SIDES: RAD.append(lambda s:np.interp(s,[0,.1,.5,.86,1],[.06,.062,.053,.05,.053]))
def rest():
    J={'T':np.eye(3),'spine':[V(0,0,.86),V(0,0,1.05),V(0,0,1.25),V(0,0,1.43)]}
    for S,sd in SIDES:
        a=np.radians(52); d=V(0,sd*np.sin(a),-np.cos(a)); J['ar'+S]=V(0,sd*.01,1.345); J['sh'+S]=V(0,sd*.075,1.325); J['el'+S]=J['sh'+S]+d*UA; J['wr'+S]=J['el'+S]+d*FA
        J['hd'+S]=d; J['hn'+S]=V(0,-sd*np.cos(a),-np.sin(a)); J['cu'+S]=.0; J['sp'+S]=1.
        b=np.radians(13); e=V(0,sd*np.sin(b),-np.cos(b)); J['lr'+S]=V(0,sd*.012,.90); J['hp'+S]=V(0,sd*.05,.84); J['kn'+S]=J['hp'+S]+e*TH; J['an'+S]=J['kn'+S]+e*SH; J['to'+S]=J['an'+S]+V(FOOT,0,0)
    return J
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def surface_nets(F):
    """Smooth quad mesh of the zero level of a distance grid."""
    n=np.array(F.shape); neg=F<0; c=np.zeros(n-1,np.int8)
    for i in range(2):
        for j in range(2):
            for k in range(2): c+=neg[i:n[0]-1+i,j:n[1]-1+j,k:n[2]-1+k]
    I=np.argwhere((c>0)&(c<8)); idx=-np.ones(n-1,int); idx[tuple(I.T)]=np.arange(len(I)); acc=np.zeros((len(I),3)); cnt=np.zeros(len(I))
    for ax in range(3):
        o=[a for a in range(3) if a!=ax]
        for p in range(2):
            for q in range(2):
                a=I.copy(); a[:,o[0]]+=p; a[:,o[1]]+=q; b=a.copy(); b[:,ax]+=1; fa,fb=F[tuple(a.T)],F[tuple(b.T)]; g=(fa<0)!=(fb<0); t=np.where(g,fa/np.where(g,fa-fb,1),0); x=a.astype(float); x[:,ax]+=t; acc[g]+=x[g]; cnt+=g
    Q=[]
    for ax in range(3):
        o=[(ax+1)%3,(ax+2)%3]; lo_=[slice(None)]*3; hi_=[slice(None)]*3; lo_[ax]=slice(0,-1); hi_[ax]=slice(1,None); a,b=neg[tuple(lo_)],neg[tuple(hi_)]; E=np.argwhere(a!=b); E=E[(E[:,o[0]]>0)&(E[:,o[1]]>0)&(E[:,o[0]]<n[o[0]]-1)&(E[:,o[1]]<n[o[1]]-1)]; fl=a[tuple(E.T)]
        def at(p,q): e=E.copy(); e[:,o[0]]-=p; e[:,o[1]]-=q; return idx[tuple(e.T)]
        z=np.stack([at(1,1),at(0,1),at(0,0),at(1,0)],1); z[~fl]=z[~fl][:,::-1]; Q.append(z)
    return acc/cnt[:,None],np.concatenate(Q)
def build(cache):
    if os.path.exists(cache): return dict(np.load(cache))
    J=rest(); ch=chains(J); vx=.0062; lo=V(-.14,-.80,-.03); hi=V(.24,.80,1.52); n=np.ceil((hi-lo)/vx).astype(int); F=np.full(n,.3,np.float32)
    def sdf(c,r):
        a=c.min(0)-r.max()-.11; b=c.max(0)+r.max()+.11; i0=np.maximum(((a-lo)/vx).astype(int),0); i1=np.minimum(((b-lo)/vx).astype(int)+1,n)
        g=np.stack(np.meshgrid(*[lo[k]+np.arange(i0[k],i1[k])*vx for k in range(3)],indexing='ij'),-1).astype(np.float32); D=np.full(g.shape[:3],.3,np.float32)
        for i in range(len(c)-1):
            d=(c[i+1]-c[i]).astype(np.float32); q=g-c[i].astype(np.float32); h=np.clip((q@d)/float(d@d),0,1); D=np.minimum(D,np.linalg.norm(q-h[...,None]*d,axis=-1)-(r[i]+(r[i+1]-r[i])*h))
        return tuple(slice(i0[k],i1[k]) for k in range(3)),D
    dense=lambda c,k:np.stack([np.interp(np.linspace(0,1,k),np.linspace(0,1,len(c)),c[:,j]) for j in range(3)],1)
    order=[0,11,12,1,6]+[2,3,4,5,7,8,9,10]
    for q in order:
        m=NF if 2<=q<=5 or 7<=q<=10 else 40; c=dense(ch[q][0],m); sl,D=sdf(c,RAD[q](np.linspace(0,1,m))); k=.014 if m==NF else .055; F[sl]=smin(F[sl],D,k)
    P,quad=surface_nets(F); tri=np.zeros((0,3),int); P=P*vx+lo
    # weights: soft choice of chain, linear between neighbouring frames
    off=np.r_[0,np.cumsum([len(c[0]) for c in ch])]; dist=[];par=[]
    for q,(c,_,_) in enumerate(ch):
        m=len(c); best=np.full(len(P),9.);bp=np.zeros(len(P))
        for i in range(m-1):
            d=c[i+1]-c[i]; h=np.clip(((P-c[i])@d)/(d@d),0,1); D=np.linalg.norm(P-c[i]-h[:,None]*d,axis=1); g=D<best; best[g]=D[g]; bp[g]=(i+h)[g]
        dist.append(best-RAD[q](bp/(m-1))); par.append(bp)
    dist=np.array(dist); w=np.exp(-(dist-dist.min(0))/np.where(np.array([len(c[0])==NF for c in ch])[:,None],.006,.016)); w[w<.004]=0; w/=w.sum(0)
    r=[];co=[];va=[]
    for q in range(len(ch)):
        i=np.nonzero(w[q])[0]; b=np.minimum(par[q][i].astype(int),len(ch[q][0])-2); f=par[q][i]-b
        r+=[i,i];co+=[off[q]+b,off[q]+b+1];va+=[w[q][i]*(1-f),w[q][i]*f]
    W=sparse.csr_matrix((np.concatenate(va),(np.concatenate(r),np.concatenate(co))),shape=(len(P),off[-1]))
    e=np.concatenate([quad[:,[0,1]],quad[:,[1,2]],quad[:,[2,3]],quad[:,[3,0]]]+([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]] if len(tri) else [])); A=sparse.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2).tocsr(); A=((A+A.T)>0).astype(float); S=sparse.diags(1/np.asarray(A.sum(1)).ravel())@A
    # even the weights out over the surface, so joints bend as one continuous tube
    for _ in range(14): W=.5*W+.5*S@W
    W.data[W.data<1e-4]=0; W.eliminate_zeros(); W=(sparse.diags(1/np.asarray(W.sum(1)).ravel())@W).tocsr()
    big=np.sort(w[[0,1,6,11,12]],axis=0)[::-1]; j=1-big[0]; m=np.clip(j*4,0,1)
    for _ in range(25): m=.5*m+.5*(S@m)
    for _ in range(6): P=P+.5*(S@P-P); P=P-.52*(S@P-P)
    Rr=np.concatenate([c[1] for c in ch]); Cr=np.concatenate([c[0] for c in ch])
    out=dict(P=P,tri=tri,quad=quad,Wd=W.data,Wi=W.indices,Wp=W.indptr,Sd=S.tocsr().data,Si=S.tocsr().indices,Sp=S.tocsr().indptr,m=m,Rr=Rr,Cr=Cr,phiL=J['phiL'],phiR=J['phiR']); np.savez(cache,**out); return out
class Body:
    def __init__(s,cache):
        d=build(cache); s.d=d; n=len(d['P']); s.W=sparse.csr_matrix((d['Wd'],d['Wi'],d['Wp']),shape=(n,len(d['Cr']))); s.S=sparse.csr_matrix((d['Sd'],d['Si'],d['Sp']),shape=(n,n)); s.k=np.clip(d['m'],0,1)[:,None]*.9
    def pose(s,J):
        J['tw0L'],J['tw0R']=float(s.d['phiL']),float(s.d['phiR']); ch=chains(J); C=np.concatenate([c[0] for c in ch]); R=np.concatenate([c[1] for c in ch]); Rr,Cr=s.d['Rr'],s.d['Cr']
        sc=np.ones(len(C)); b=ch[0][2]
        if b is not None: sc[:NS]+=b*np.exp(-((np.linspace(0,1,NS)-.68)/.2)**2)
        Z=np.zeros((len(C),3,3)); Z[:,0,0]=Z[:,1,1]=sc; Z[:,2,2]=1
        M=R@Z@Rr.transpose(0,2,1); t=C-np.einsum('nij,nj->ni',M,Cr); A=np.concatenate([M.reshape(-1,9),t],1); B=s.W@A
        P=np.einsum('nij,nj->ni',B[:,:9].reshape(-1,3,3),s.d['P'])+B[:,9:]
        for _ in range(12): P=P+s.k*.6*(s.S@P-P)
        return P
# ---------- face: domed patches that lie exactly on the round head
def sph(az,el,r): return np.stack([np.cos(el)*np.cos(az)*r,np.cos(el)*np.sin(az)*r,np.sin(el)*r],-1)
GU,GV=33,9
_u=np.linspace(-1,1,GU)[:,None]*np.ones((1,GV)); _v=np.ones((GU,1))*np.linspace(-1,1,GV)[None]
def grid(n0=0): i=np.arange((GU-1))[:,None]*GV+np.arange(GV-1)[None]; i=i.ravel()+n0; return np.stack([i,i+GV,i+GV+1,i+1],1)
def strip(az,el,hw,ht,tilt,bend,h,p=6,az2=0,r=HEADR):
    u=_u; edge=(1-np.abs(u)**p)**(1/p); x=u*hw; y=bend*(1-u*u)+_v*ht*edge; c,s=np.cos(tilt),np.sin(tilt)
    d=np.sqrt(np.clip(1-_v**2,0,1))*np.clip(edge,0,1); return sph(az+(x*c-y*s)/np.cos(el),el+x*s+y*c,r-.004+h*d).reshape(-1,3)
def face(F):
    """F: expression values -> dict of patch vertices in head space."""
    o={}
    for S,sd in SIDES:
        op=np.clip(F['open'+S],.0,1.6); az=sd*.335+F['gx']; el=.085+F['gy']; w=.092*(1+.10*(op-1)); hh=.158*op; line=op<.14
        o['eye'+S]=strip(az,el-(.03*(1-min(op,1))),w*(1.12 if line else 1),max(hh,.021),0,(-.034+F['cheek']*.075)*np.clip(1-op*1.6,0,1),.0135*np.clip(op*1.5,.62,1),2+4*np.clip(1-op*3,0,1))
        q=np.clip(op*1.4-.4,0,1); o['hi'+S]=strip(az+.028,el+.058*op,.021*q+1e-4,.030*q+1e-4,0,0,.0045,2,r=HEADR+.0105)
        o['brow'+S]=strip(sd*.345+F['gx']*.35,.375+F['br'+S]+F['gy']*.3,.118,.0205,-sd*F['bt'+S],.022+F['bc'],.0095,3.2)
    w,op,sm=F['mw'],F['mo'],F['ms']; u=_u; edge=np.sqrt(np.clip(1-np.abs(u)**2.6,0,1)); mid=sm*.075*(u*u-.35)
    up=.0185*edge+op*.055*edge*(1-.55*max(sm,0)); dn=.0185*edge+op*.150*edge; y=mid+np.where(_v>0,_v*up,_v*dn); ma,me=F['mx']+F['gx']*.3,-.265+F['gy']*.25; yy=y+u*F['mt']
    o['mouth']=sph(ma+u*w/np.cos(me),me+yy,HEADR-.003+.0062*np.sqrt(np.clip(1-_v**2,0,1))*edge).reshape(-1,3)
    k=np.clip(op*1.5-.25,0,1); o['tongue']=strip(ma,me-op*.075+sm*.02*0-sm*.026,w*.56*k+1e-4,op*.036*k+1e-4,0,.004,.0035,2,r=HEADR+.0035); return o
NEUTRAL=dict(openL=1.,openR=1.,gx=0.,gy=0.,brL=0.,brR=0.,btL=0.,btR=0.,bc=0.,mw=.115,mo=0.,ms=.12,mx=0.,mt=0.,cheek=0.)
