# how open to the light every point of a body is (mouth, nostrils, ears, under the collar): 0 closed .. 255 open
import bpy
import json,struct,numpy as np,sys; from mathutils.bvhtree import BVHTree; from mathutils import Vector
D=sys.argv[2] if len(sys.argv)>2 else '/home/user/work/game/web/data/'; rs=np.random.RandomState(0); N=48; u=rs.rand(N,2); z=1-2*u[:,0]; r=np.sqrt(1-z*z); S=np.stack([r*np.cos(6.2832*u[:,1]),r*np.sin(6.2832*u[:,1]),z],1)
for n in(sys.argv[1].split(',') if len(sys.argv)>1 else('arman','dana','q1','q2','prev')):
    b=open(D+n+'.chr','rb').read(); hl=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+hl]); o=4+hl; g=lambda k,t:np.frombuffer(b,t,h['attrs'][k][1],o+h['attrs'][k][0]); P=g('position','<f4').reshape(-1,3).astype(float); I=g('index','<u2').reshape(-1,3); Nn=g('normal','i1').reshape(-1,4)[:,:3]/127.
    keep=[m for m,c in zip(h['mats'],h['groups']) for _ in range(c//3)]; solid=np.array(['opacity' not in m for m in keep]); size=np.ptp(P,axis=0).max(); R=size*.16; T=BVHTree.FromPolygons([Vector(p) for p in P],[tuple(int(x) for x in t) for t in I[solid]]); ao=np.zeros(len(P))
    for i,(p,nn) in enumerate(zip(P,Nn)):
        d=S+nn*1.02; d/=np.linalg.norm(d,axis=1,keepdims=True); q=Vector(p+nn*size*.0012); hit=0
        for v in d:
            x=T.ray_cast(q,Vector(v),R)
            if x[0] is not None: hit+=1-(x[3]/R)**2*.6
        ao[i]=1-hit/N
    ao=np.clip((ao-.10)/.75,0,1); hv=np.unique(I[~solid]); ao[hv]=np.maximum(ao[hv],.6); (np.round(ao*255).astype(np.uint8)).tofile(D+n+'.ao'); print(n,len(P),'size',round(size,1),'dark points',int((ao<.15).sum()),'mean',ao.mean().round(2))
