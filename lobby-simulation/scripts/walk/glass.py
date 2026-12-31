# the distance pictures: where a ray happened to stop at the glass of the entrance, it goes on to the street (21 m), so frames and handles stand out clearly
import sys,gzip,json,os,numpy as np
W='/home/user/work/game/web/data/'; K='/home/user/work/walk/depth_raw/'; os.makedirs(K,exist_ok=True); J=json.load(open(W+'walk/walk.json'))['places']
y,x=np.mgrid[0:960,0:1920]; lat=(.5-(y+.5)/960)*np.pi; lon=((x+.5)/1920-.5)*2*np.pi; V=np.stack([np.cos(lat)*np.sin(lon),np.sin(lat),-np.cos(lat)*np.cos(lon)],-1)
SIDE=[-2,-1.94,-1.02,-.96,-.04,.04,.98,1.04,1.94,2]; TOP=[.06,2.24,2.30,2.79]
for i in range(-1,len(J)):
    src=W+('depth0.gz' if i<0 else f'walk/d{i}.gz'); out=W+('walk/dh.gz' if i<0 else f'walk/d{i}.gz'); raw=K+('h.gz' if i<0 else f'd{i}.gz')
    if not os.path.exists(raw): open(raw,'wb').write(open(src,'rb').read())
    u=np.frombuffer(gzip.open(raw).read(),np.uint16).reshape(960,1920); h=np.cumsum(u.astype(np.uint32),1).astype(np.uint16); P=np.array([0,1.6,0] if i<0 else J[i])+V*(h/3000.)[...,None]
    m=(abs(P[...,2]+8.56)<.012)&(abs(P[...,0])<2)&(P[...,1]>.05)&(P[...,1]<2.8)
    for s in SIDE: m&=abs(P[...,0]-s)>.004
    for s in TOP: m&=abs(P[...,1]-s)>.004
    h=h.copy(); h[m]=63000; q=np.diff(h.astype(np.int64),axis=1,prepend=0).astype(np.uint16); assert (np.cumsum(q.astype(np.uint32),1).astype(np.uint16)==h).all()
    open(out,'wb').write(gzip.compress(q.tobytes(),9)); print(i,'glass points',int(m.sum()),'file MB',round(os.path.getsize(out)/1e6,2),'was',round(os.path.getsize(raw)/1e6,2))
