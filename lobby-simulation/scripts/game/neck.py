# the shader paints the inside of the mouth by its place in the face picture; a few points of the neck lie in the same corner and turned pink. They get the skin right beside it
import json,struct,sys,numpy as np
for p in sys.argv[1:]:
    b=bytearray(open(p,'rb').read()); hl=struct.unpack('<I',b[:4])[0]; h=json.loads(bytes(b[4:4+hl])); o=4+hl; at=lambda q:(o+h['attrs'][q][0],h['attrs'][q][1]); UV=np.frombuffer(b,'<f4',at('uv')[1],at('uv')[0]).reshape(-1,2); P=np.frombuffer(b,'<f4',at('position')[1],at('position')[0]).reshape(-1,3); I=np.frombuffer(b,'<u2',at('index')[1],at('index')[0]).reshape(-1,3); keep=np.array([m for m,c in zip(h['mats'],h['groups']) for _ in range(c//3)]); T=I[np.char.find(keep.astype(str),'head')>=0]
    y=P[:,1] if np.ptp(P[:,1])>np.ptp(P[:,2]) else P[:,2]; box=lambda u:(u[...,0]<.196)&(u[...,1]<.415); r=np.random.RandomState(0).dirichlet((.6,.6,.6),200)
    inn=lambda:np.array([box(r@UV[t]).any() for t in T]); mid=np.median(y[np.unique(T)][box(UV[np.unique(T)])]); neck=y[T].min(1)<mid-5.5; a=(inn()&neck).sum(); u=UV.copy()
    for t in T[neck&inn()].ravel():
        x,v=UV[t]; u[t,1]=max(v,.432 if x<.215 else .432-(x-.215)*.10 if x<.40 else v)
    b[at('uv')[0]:at('uv')[0]+u.nbytes]=u.astype('<f4').tobytes(); UV=u; print(p.split('/')[-1],'neck triangles in the mouth corner',a,'->',(inn()&neck).sum()); open(p,'wb').write(b)
