# animation toolkit: motion-capture blending, gaze, arm IK, walking, lips. three.js axes (y up, metres, camera at 0,1.6,0 looking to -z)
import numpy as np,json,struct,functools
RD='/home/user/work/rend/'; FPS=30; SK=json.load(open(RD+'skel.json'))
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def qm(a,b):
    ax,ay,az,aw=np.moveaxis(a,-1,0); bx,by,bz,bw=np.moveaxis(b,-1,0); return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
def qc(q): return q*np.array([-1,-1,-1,1.])
def qr(q,v): u=q[...,:3]; t=2*np.cross(u,v); return v+q[...,3:]*t+np.cross(u,t)
def qa(axis,ang): ang=np.asarray(ang,float)[...,None]; return np.concatenate([np.broadcast_to(np.asarray(axis,float),ang.shape[:-1]+(3,))*np.sin(ang/2),np.cos(ang/2)],-1)
def arc(a,b): a,b=nz(a),nz(b); w=1+(a*b).sum(-1,keepdims=True); return nz(np.concatenate([np.cross(a,b),np.maximum(w,1e-6)],-1))
def slerp(a,b,w):
    w=np.asarray(w,float); w=np.broadcast_to(w,np.broadcast_shapes(a.shape,b.shape)[:-1])[...,None] if w.ndim!=a.ndim else w
    d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); d=np.clip(np.abs(d),0,1); th=np.arccos(d); s=np.sin(th); k=s>1e-4; s1=np.where(k,s,1)
    return nz(np.where(k,np.sin((1-w)*th)/s1,1-w)*a+np.where(k,np.sin(w*th)/s1,w)*b)
def qpow(q,w): return slerp(np.broadcast_to(np.array([0,0,0,1.]),q.shape),q,w)
def basis(f,u): # orientation whose +z is f and +y close to u
    z=nz(f); x=nz(np.cross(u,z)); y=np.cross(z,x); m=np.stack([x,y,z],-1); return m2q(m)
def m2q(m):
    t=m[...,0,0]+m[...,1,1]+m[...,2,2]; q=np.stack([np.stack([m[...,2,1]-m[...,1,2],m[...,0,2]-m[...,2,0],m[...,1,0]-m[...,0,1],1+t],-1),np.stack([1+m[...,0,0]-m[...,1,1]-m[...,2,2],m[...,0,1]+m[...,1,0],m[...,0,2]+m[...,2,0],m[...,2,1]-m[...,1,2]],-1),np.stack([m[...,0,1]+m[...,1,0],1-m[...,0,0]+m[...,1,1]-m[...,2,2],m[...,1,2]+m[...,2,1],m[...,0,2]-m[...,2,0]],-1),np.stack([m[...,0,2]+m[...,2,0],m[...,1,2]+m[...,2,1],1-m[...,0,0]-m[...,1,1]+m[...,2,2],m[...,1,0]-m[...,0,1]],-1)],-2)
    k=np.argmax(np.stack([t,m[...,0,0],m[...,1,1],m[...,2,2]],-1),-1); return nz(np.take_along_axis(q,k[...,None,None],-2)[...,0,:])
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def sm5(x): x=np.clip(x,0,1); return x**3*(x*(6*x-15)+10)
def env(t,a,b,i=.3,o=.3): return ss((t-a)/i)*(1-ss((t-b+o)/o))   # rises after a, back to 0 at b
def keys(t,K): # K=[(time,value)], minimum-jerk between keys
    K=sorted(K,key=lambda k:k[0]); T=[k[0] for k in K]; V=np.array([k[1] for k in K],float); i=np.clip(np.searchsorted(T,t,'right')-1,0,len(K)-2) if len(K)>1 else np.zeros(len(t),int)
    if len(K)==1: return np.repeat(V[:1],len(t),0)
    T=np.array(T,float); w=sm5((t-T[i])/np.maximum(T[i+1]-T[i],1e-6)); w=w.reshape(w.shape+(1,)*(V.ndim-1)); return V[i]*(1-w)+V[i+1]*w
@functools.lru_cache(None)
def clip(n):
    b=open(RD+'clips/'+n+'.bin','rb').read(); hl=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+hl]); nb=len(h['names']); N=h['n']
    return h,np.frombuffer(b,np.float32,N*nb*4,4+hl).reshape(N,nb,4).astype(float),np.frombuffer(b,np.float32,N*6,4+hl+N*nb*16).reshape(N,6).astype(float)
def pn(t,seed,f=.35):  # smooth noise, about -1..1
    r=np.random.RandomState(seed); n=int(t[-1]*f)+6; v=r.uniform(-1,1,n); x=t*f+1; i=x.astype(int); w=ss(x-i); return v[i%n]*(1-w)+v[(i+1)%n]*w
class Actor:
    def __init__(s,name,char,T):
        s.name,s.char=name,char; s.t=np.arange(int(T*FPS))/FPS; s.F=len(s.t); k=SK[char]; s.B=[b['n'] for b in k['bones']]; s.i={n.replace('Bip01_',''):j for j,n in enumerate(s.B)}; s.i['Bip01']=s.B.index('Bip01'); s.par=[b['par'] for b in k['bones']]
        s.rq=np.array([b['q'] for b in k['bones']]); s.rp=np.array([b['p'] for b in k['bones']])/100; s.M=k['morphs']; s.mi={m:j for j,m in enumerate(s.M)}; s.m=np.zeros((s.F,len(s.M))); s.Q=np.repeat(s.rq[None],s.F,0); s.root=np.repeat(s.rp[None,s.i['Bip01']],s.F,0)
        s.X=np.zeros((s.F,3)); s.yaw=np.zeros(s.F); s.vis=np.ones(s.F); s.started=False
        W=[None]*len(s.B); P=[None]*len(s.B)
        for j,p in enumerate(s.par): W[j]=s.rq[j] if p<0 else qm(W[p],s.rq[j]); P[j]=s.rp[j] if p<0 else P[p]+qr(W[p],s.rp[j])
        s.rW,s.rP=np.array(W),np.array(P); s.hip=s.rp[s.i['Bip01']][1]
    # ---- body
    def play(s,t0,name,f=0,sp=1.,fade=.5,loop=None,w=1.,only=None,t1=None,fo=.5,keep=.05,off=0.):
        h,q,p=clip(name); k=s.t>=t0; 
        if t1: k&=s.t<=t1
        if not k.any(): return
        tt=s.t[k]-t0; x=f+tt*30*sp
        if loop: a,b=loop; L=b-a; y=x-a; x=np.where(y<0,x,a+L-np.abs((y%(2*L))-L))
        x=np.clip(x,0,h['n']-1.001); i=x.astype(int); fr=(x-i)[:,None,None]; q0,q1=q[i],q[i+1]; d=(q0*q1).sum(-1,keepdims=True); qq=nz(q0*(1-fr)+np.where(d<0,-q1,q1)*fr); fr=fr[:,0]; rp=(p[i,:3]*(1-fr)+p[i+1,:3]*fr)/100*(s.hip*100/(h['restHip'][1] if h['restHip'][1]>75 else 89.5))
        if keep: rp[:,[0,2]]=keep*np.tanh(rp[:,[0,2]]/keep)   # stay on the spot
        rp[:,2]+=off
        W=ss(tt/fade)*w if (s.started or only) else np.ones(len(tt))
        if t1: W=W*(1-ss((s.t[k]-(t1-fo))/fo))
        for a,n in enumerate(h['names']):
            j=s.B.index(n) if n in s.B else None; n=n.replace('Bip01_','')
            if j is None or (j>s.i['Head'] and j<s.i['L_Clavicle']): continue
            if only and not only(n): continue
            s.Q[k,j]=slerp(s.Q[k,j],qq[:,a],W)
        if not only: s.root[k]=s.root[k]*(1-W[:,None])+rp*W[:,None]
        s.started=True
    def place(s,x,y,face): s.X[:]=(x,0,-y); s.yaw[:]=yaw_to((x,y),face)
    def walk(s,t0,pts,v=1.0,end_face=None,name='m_walk_neutral_01',cyc=37,step=1.21,turn=.9,start_turn=.6,acc=.5):
        # follows a smooth curve through floor points (blender x,y); returns arrival time
        P=np.array(pts,float); u=np.linspace(0,1,400); n=len(P); E=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); C=[]
        for a in u:
            g=a*(n-1); i=min(int(g),n-2); f=g-i; p0,p1,p2,p3=E[i:i+4]; C.append(.5*((2*p1)+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3))
        C=np.array(C); ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; L=ds[-1]; T=L/v+acc; k=s.t>=t0; tt=np.clip(s.t[k]-t0,0,T)
        d=np.where(tt<acc,v*tt**2/2/acc,np.where(tt>T-acc,L-v*(T-tt)**2/2/acc,v*(tt-acc/2))); d=np.clip(d,0,L); sp=np.where(tt<acc,v*tt/acc,np.where(tt>T-acc,v*(T-tt)/acc,v)); sp=np.where(s.t[k]-t0>T,0,sp)
        x=np.interp(d,ds,C[:,0]); y=np.interp(d,ds,C[:,1]); e=.12; tx=np.interp(np.clip(d+e,0,L),ds,C[:,0])-np.interp(np.clip(d-e,0,L),ds,C[:,0]); ty=np.interp(np.clip(d+e,0,L),ds,C[:,1])-np.interp(np.clip(d-e,0,L),ds,C[:,1]); hd=np.unwrap(np.arctan2(tx,-ty))
        y0=s.yaw[k][0]; hd=hd+2*np.pi*np.round((y0-hd[0])/(2*np.pi)); w=sm5((s.t[k]-t0+start_turn*.6)/start_turn); yw=y0*(1-w)+hd*w
        if end_face is not None: ye=yaw_to(P[-1],end_face); ye+=2*np.pi*np.round((yw[-1]-ye)/(2*np.pi)); w=sm5((s.t[k]-(t0+T-turn*.75))/turn); yw=yw*(1-w)+ye*w
        s.X[k,0]=x; s.X[k,2]=-y; s.yaw[k]=yw
        h,q,p=clip(name); cyc=h['n']-1; step=(p[-1,2]-p[0,2])/100*(s.hip*100/h['restHip'][1]); ph=(d/step*cyc)%cyc; i=ph.astype(int); fr=(ph-i)[:,None,None]; q0,q1=q[i],q[(i+1)%cyc]; dd=(q0*q1).sum(-1,keepdims=True); qq=nz(q0*(1-fr)+np.where(dd<0,-q1,q1)*fr)
        rate=np.abs(np.gradient(yw))*FPS; W=np.maximum(ss(sp/(.55*v)),0)
        for a,nn in enumerate(h['names']):
            j=s.B.index(nn); 
            if j>s.i['Head'] and j<s.i['L_Clavicle']: continue
            s.Q[k,j]=slerp(s.Q[k,j],qq[:,a],W)
        rp=p[:,:3].copy(); rp[:,2]=0; r=(rp[i]*(1-fr[:,0])+rp[(i+1)%cyc]*fr[:,0])/100*(s.hip*100/h['restHip'][1]); s.root[k]=s.root[k]*(1-W[:,None])+r*W[:,None]
        s.dist=np.zeros(s.F); s.dist[k]=d; s.spd=getattr(s,'spd',np.zeros(s.F)); s.spd[k]=sp; return t0+T
    def turn(s,t0,face,dur=.9):
        k=s.t>=t0; x,z=s.X[k][0,0],-s.X[k][0,2]; y0=s.yaw[k][0]; y1=yaw_to((x,z),face) if not np.isscalar(face) else face; y1+=2*np.pi*np.round((y0-y1)/(2*np.pi)); w=sm5((s.t[k]-t0)/dur); s.yaw[k]=y0*(1-w)+y1*w
    # ---- kinematics
    def fk(s):
        n=len(s.B); s.W=np.zeros((s.F,n,4)); s.P=np.zeros((s.F,n,3)); r=qa((0,1,0),s.yaw)
        for j,p in enumerate(s.par):
            if p<0: s.W[:,j]=qm(r,s.Q[:,j]); s.P[:,j]=s.X+qr(r,s.root)
            else: s.W[:,j]=qm(s.W[:,p],s.Q[:,j]); s.P[:,j]=s.P[:,p]+qr(s.W[:,p],np.broadcast_to(s.rp[j],(s.F,3)))
    def setW(s,j,W): s.Q[:,j]=qm(qc(s.W[:,s.par[j]]),W)
    def spin(s,j,D): s.setW(j,qm(D,s.W[:,j]))   # extra world rotation on a bone
    def lean(s,ang,twist=0,side=0): # radians per frame, spread over three spine bones
        for n in('Spine','Spine1','Spine2'):
            s.fk(); r=qa((0,1,0),s.yaw); X=qr(r,np.broadcast_to([1.,0,0],(s.F,3))); Z=qr(r,np.broadcast_to([0,0,1.],(s.F,3))); D=qm(qm(qa((0,1,0),twist/3*np.ones(s.F)),axq(X,ang/3*np.ones(s.F))),axq(Z,side/3*np.ones(s.F))); s.spin(s.i[n],D)
        s.fk()
    def aim(s,tg,w,yawoff=0,pitoff=0,roll=0,eyes=None,leak=.18,cl=1.35):
        # tg: world point per frame. head turns to it, eyes finish the job
        s.fk(); hj,nj=s.i['Head'],s.i['Neck']; ey=s.P[:,hj]+qr(s.W[:,hj],np.broadcast_to(qr(qc(s.rW[hj]),(s.rP[s.i['REye']]+s.rP[s.i['LEye']])/2-s.rP[hj]),(s.F,3)))
        d=nz(tg-ey); ya=np.arctan2(d[:,0],d[:,2]); pi=-np.arcsin(np.clip(d[:,1],-1,1)); by=s.yaw; dy=(ya-by+np.pi)%(2*np.pi)-np.pi; dyc=np.clip(dy,-cl,cl); tw=np.clip(np.abs(dyc)-.5,0,1)*np.sign(dyc)*.45*w
        for n in('Spine1','Spine2'): s.spin(s.i[n],qa((0,1,0),tw/2)); s.fk()
        hy=by+dyc*.93+yawoff; hp=np.clip(pi*.85,-.6,.75)+pitoff; des=qm(qm(qm(qa((0,1,0),hy),qa((1,0,0),hp)),qa((0,0,1),roll*np.ones(s.F))),np.broadcast_to(s.rW[hj],(s.F,4))); cur=s.W[:,hj]; des=slerp(des,cur,leak); des=slerp(cur,des,w)
        D=qm(des,qc(cur)); D=np.where(D[:,3:]<0,-D,D); s.spin(nj,qpow(D,.42)); s.fk(); s.setW(hj,des); s.fk()
        et=tg if eyes is None else eyes; t=s.t; sac=np.stack([.012*pn(t,len(s.name)+3,2.2),.008*pn(t,len(s.name)+9,1.7)],-1)
        fwd=qr(qm(s.W[:,hj],np.broadcast_to(qc(s.rW[hj]),(s.F,4))),np.broadcast_to([0,0,1.],(s.F,3)))
        for n in('REye','LEye'):
            j=s.i[n]; d=nz(et-s.P[:,j]); ang=np.arccos(np.clip((d*fwd).sum(-1),-1,1)); lim=.55; d=nz(fwd+(d-fwd)*np.minimum(1,lim/np.maximum(ang,1e-3))[:,None]); ya=np.arctan2(d[:,0],d[:,2])+sac[:,0]; pi=-np.arcsin(np.clip(d[:,1],-1,1))+sac[:,1]
            g=qm(qm(qa((0,1,0),ya),qa((1,0,0),pi)),np.broadcast_to(s.rW[j],(s.F,4))); s.setW(j,slerp(s.W[:,j],g,1.0))
        s.lid=np.clip(pi-np.arcsin(np.clip(-fwd[:,1],-1,1))*0-.12,0,.6); s.fk()
    def hand_axes(s,sd):
        j=s.i[sd+'_Hand']; q=qc(s.rW[j]); f=nz(s.rP[s.i[sd+'_Finger2']]-s.rP[j]); th=nz(s.rP[s.i[sd+'_Finger1']]-s.rP[s.i[sd+'_Finger4']]); n=nz(np.cross(f,th)); n=n if n[1]<0 else -n; return qr(q,f),qr(q,n)
    def reach(s,sd,tg,w,fdir=None,palm=None,ow=None,pole=(0,-1,0),pw=.35,flat=None):
        # wrist to tg with weight w; fdir/palm = world finger direction and palm normal
        s.fk(); U,A,H=(s.i[sd+k] for k in('_UpperArm','_Forearm','_Hand')); S,E,W=s.P[:,U],s.P[:,A],s.P[:,H]; w=np.asarray(w)*np.ones(s.F); T=W+(tg-W)*w[:,None]; l1=np.linalg.norm(E-S,axis=-1,keepdims=True); l2=np.linalg.norm(W-E,axis=-1,keepdims=True)
        d=T-S; D=np.linalg.norm(d,axis=-1,keepdims=True); Dc=np.clip(D,.12,(l1+l2)*.992); u=d/np.maximum(D,1e-6); T=S+u*Dc; pl=nz(E-S-((E-S)*u).sum(-1,keepdims=True)*u)*(1-pw*w[:,None])+nz(np.broadcast_to(np.asarray(pole,float),(s.F,3)))*pw*w[:,None]; pl=nz(pl-(pl*u).sum(-1,keepdims=True)*u)
        a=(l1**2-l2**2+Dc**2)/(2*Dc); h=np.sqrt(np.maximum(l1**2-a**2,0)); E1=S+u*a+pl*h; hw=s.W[:,H].copy(); s.spin(U,arc(E-S,E1-S)); s.fk(); s.spin(A,arc(s.P[:,H]-s.P[:,A],T-s.P[:,A])); s.fk()
        if fdir is not None:
            lf,ln=s.hand_axes(sd); f=nz(np.broadcast_to(np.asarray(fdir,float),(s.F,3))); n=np.broadcast_to(np.asarray(palm,float),(s.F,3)); L=basis(lf[None],ln[None]); G=basis(f,n); s.setW(H,slerp(s.W[:,H],qm(G,np.broadcast_to(qc(L[0]),(s.F,4))),w if ow is None else ow)); s.fk()
        if flat is not None:
            for j,b in enumerate(s.B):
                if b.startswith('Bip01_'+sd+'_Finger'): s.Q[:,j]=slerp(s.Q[:,j],np.broadcast_to(s.rq[j],(s.F,4)),np.asarray(flat)*w)
            s.fk()
    def curl(s,sd,ang,w=1.,fingers='1234'):
        for f in fingers:
            for b in('','1','2'):
                j=s.i.get(f'{sd}_Finger{f}{b}'); 
                if j is not None: s.Q[:,j]=qm(s.Q[:,j],qa((0,0,1),np.asarray(ang)*w*np.ones(s.F)))
    # ---- face
    def face(s,K): # K=[(t,{morph:value})] values held until the next key, names may use * for both sides
        names=sorted({n for _,d in K for n in d})
        for n in names:
            v=keys(s.t,[(t,d.get(n,0)) for t,d in K])
            for m in s.M:
                x=m.split('_',2)[-1]
                if x==n or x in(n+'Left',n+'Right'): s.m[:,s.mi[m]]=np.maximum(s.m[:,s.mi[m]],v)
    def blink(s,seed,avoid=(),rate=3.6):
        r=np.random.RandomState(seed); t=1.+r.rand(); T=s.t[-1]; s.blinks=[]
        while t<T:
            if not any(a<=t<=b for a,b in avoid):
                s.blinks.append(t); v=np.where(s.t<t+.07,ss((s.t-t)/.07),1-ss((s.t-t-.09)/.13))
                for m in('AK_09_EyeBlinkLeft','AK_10_EyeBlinkRight'): s.m[:,s.mi[m]]=np.maximum(s.m[:,s.mi[m]],v)
            t+=max(.8,r.gamma(3.2,rate/3.2))
        for m in('AK_09_EyeBlinkLeft','AK_10_EyeBlinkRight'): s.m[:,s.mi[m]]=np.maximum(s.m[:,s.mi[m]],np.clip(s.lid*.75,0,.42))
    def speak(s,ev,loud=None,gain=1.): # ev=[(letter,t0,t1)]
        V={**{c:{'10_aa':.95} for c in'ая'},'ә':{'10_aa':.6,'11_E':.4},**{c:{'11_E':.85} for c in'еэ'},**{c:{'12_I':.8} for c in'иій'},'ы':{'12_I':.4,'11_E':.35},'о':{'13_O':.95},'ө':{'13_O':.7,'14_U':.35},'ё':{'13_O':.9},**{c:{'14_U':.9} for c in'уұүю'},**{c:{'01_PP':1.} for c in'бпм'},**{c:{'02_FF':.9} for c in'вф'},**{c:{'04_DD':.6} for c in'дт'},**{c:{'08_nn':.6} for c in'нл'},'р':{'09_RR':.6},**{c:{'07_SS':.7} for c in'сзц'},**{c:{'06_CH':.8} for c in'шжчщ'},**{c:{'05_KK':.5} for c in'кгқғңхһ'}}
        vow=set('аәеэиіыоөұүуюя'); A=np.zeros_like(s.m); L=np.ones(s.F) if loud is None else loud
        for a,(c,t0,t1) in enumerate(ev):
            d=V.get(c.lower()); 
            if not d: continue
            v=c.lower() in vow; pre,post=(.09,.10) if v else (.06,.05); t1=max(t1,t0+.05); 
            if a+1<len(ev) and ev[a+1][1]-t1<.18: t1=max(t1,ev[a+1][1]-.02)
            g=ss((s.t-(t0-pre))/pre)*(1-ss((s.t-t1)/post))
            for k,x in d.items():
                j=next(s.mi[m] for m in s.M if m.startswith('AA_VI_'+k)); A[:,j]=np.maximum(A[:,j],g*x*((.55+.45*L)*gain if v else 1))
            if c.lower() in 'бпм': cl=ss((s.t-(t0-.05))/.05)*(1-ss((s.t-t1)/.05)); s.close=np.maximum(getattr(s,'close',np.zeros(s.F)),cl)
        cl=getattr(s,'close',np.zeros(s.F))[:,None]; pp=next(s.mi[m] for m in s.M if 'VI_01' in m); keep=A[:,pp].copy(); A*=1-.85*cl; A[:,pp]=keep; tot=A.sum(1,keepdims=True); A/=np.maximum(1,tot/1.05); s.m+=A
    def save(s,path):
        s.fk(); k=s.i['Bip01']; hdr=json.dumps(dict(char=s.char,n=s.F,bones=s.B,morphs=s.M)).encode(); hdr+=b' '*(-len(hdr)%4); r=np.concatenate([s.P[:,k],s.W[:,k]],-1)
        with open(path,'wb') as f: f.write(struct.pack('<I',len(hdr))+hdr+s.Q.astype('<f4').tobytes()+r.astype('<f4').tobytes()+np.clip(s.m,0,1).astype('<f4').tobytes()+s.vis.astype('<f4').tobytes())
def axq(ax,ang): return np.concatenate([ax*np.sin(ang/2)[:,None],np.cos(ang/2)[:,None]],-1)
def yaw_to(p,q): return float(np.arctan2(q[0]-p[0],-(q[1]-p[1])))
def pt(x,y,z): return np.array([x,z,-y],float)   # blender xyz -> three
