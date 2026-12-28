# where the skin really is: used to rest hands exactly on the counter
import sys,json,struct,numpy as np; sys.path.insert(0,'/home/user/work/act'); from rig import *
class Skin:
    def __init__(s,char):
        b=open(f'/home/user/work/game/data/{char}.chr','rb').read(); hl=struct.unpack('<I',b[:4])[0]; s.h=json.loads(b[4:4+hl]); o=4+hl; g=lambda k,t:np.frombuffer(b,t,s.h['attrs'][k][1],o+s.h['attrs'][k][0]); s.P=g('position','<f4').reshape(-1,3); s.SI=g('skinIndex','u1').reshape(-1,4); s.SW=g('skinWeight','u1').reshape(-1,4)/255; s.bind=np.array(s.h['bind']).reshape(4,4).T; s.inv=np.array(s.h['inv']).reshape(-1,4,4).transpose(0,2,1)
    def part(s,sd,words): ids=[i for i,n in enumerate(s.h['bones']) if n.startswith('Bip01_'+sd) and any(w in n for w in words)]; return (np.isin(s.SI,ids)*s.SW).sum(1)>.6
    def world(s,A,fr):
        n=len(s.h['bones']); M=np.zeros((n,4,4)); I=np.eye(3)
        for i,b in enumerate(s.h['bones']): j=A.B.index(b); q=A.W[fr,j]; M[i,:3,:3]=np.stack([qr(q,I[k]) for k in range(3)],1); M[i,:3,3]=A.P[fr,j]*100; M[i,3,3]=1
        v=np.c_[s.P,np.ones(len(s.P))]@s.bind.T; T=np.einsum('bij,bjk->bik',M,s.inv); return np.einsum('vk,vkij,vj->vi',s.SW,T[s.SI],v)[:,:3]/100
