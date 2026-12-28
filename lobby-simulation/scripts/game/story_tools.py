from rig import *
def off_desk(A,front=1.095,skip=0.):   # hands may never pass through the counter
    for sd in 'LR':
        A.fk(); P=A.P[:,A.i[sd+'_Hand']]; tip=A.P[:,A.i[sd+'_Finger22']]; mn=np.minimum(P[:,1],tip[:,1]-.0); reach=np.maximum(P[:,2],tip[:,2])+front+.05; need=np.clip((1.150-mn),0,.4)*ss(reach/.07)*(np.abs(P[:,0])<1.2)*(1-np.asarray(skip)); need=np.convolve(np.pad(need,8,'edge'),np.hanning(17)/np.hanning(17).sum(),'valid')
        if need.max()>.002: tg=P+np.stack([0*need,need*1.25,0*need],-1); A.reach(sd,tg,ss(need/.01),pw=0)

def front(A): return qr(qa((0,1,0),A.yaw),np.broadcast_to([0,0,1.],(A.F,3)))
def side(A): return qr(qa((0,1,0),A.yaw),np.broadcast_to([1.,0,0],(A.F,3)))
def bag(A,holds,park,path,resets=()):   # a bag on wheels: stands where it was left, follows the right hand while it is held
    t=A.t; F=A.F; A.fk(); H=A.i['R_Hand']; lf,_=A.hand_axes('R'); Hc=.92; hnd=A.P[:,H]+qr(A.W[:,H],np.broadcast_to(lf*.088+_*.018,(F,3))); sp=np.r_[0,np.linalg.norm(np.diff(A.X[:,[0,2]],axis=0),axis=1)]*FPS; sp[sp>4]=0; sp=np.convolve(sp,np.ones(9)/9,'same')
    tilt=np.arccos(np.clip(hnd[:,1]/Hc,.5,.9999))*np.clip(sp/.35,0,1); tilt=np.convolve(tilt,np.ones(9)/9,'same'); base=np.stack([hnd[:,0],0*t,hnd[:,2]],-1)-front(A)*(np.sin(tilt)*Hc)[:,None]; base[:,1]=0; yq=qm(qa((0,1,0),A.yaw),qa((1,0,0),tilt))
    P0=np.array([park[0],0,-park[1]]); Y0=qa((0,1,0),float(park[2])).reshape(4); B=np.zeros((F,3)); Y=np.zeros((F,4)); cur=(P0,Y0); ends=[]; rs=set(int(r*FPS) for r in resets); hf=[(int(a*FPS),int(b*FPS)) for a,b in holds]; f=0
    while f<F:
        if f in rs: cur=(P0,Y0)
        h=next((x for x in hf if x[0]<=f<x[1]),None)
        if h: w=ss((f-h[0])/12.); B[f]=cur[0]*(1-w)+base[f]*w; Y[f]=slerp(cur[1][None],yq[f][None],np.array([w]))[0]; last=(base[f],yq[f])
        if h and f==h[1]-1: q=np.array([0,yq[f][1],0,yq[f][3]]); cur=(base[f]*[1,0,1],q/np.linalg.norm(q))
        if not h: B[f],Y[f]=cur
        f+=1
    np.concatenate([B,Y,A.vis[:,None]],1).astype('<f4').tofile(path); q=cur[1]; return (float(cur[0][0]),float(-cur[0][2]),float(2*np.arctan2(q[1],q[3])))
