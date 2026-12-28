# builds render jobs: region, lights, props
import json,sys,numpy as np,struct,math
O='/home/user/work/act/out/'; W0=['arman','dana','q1','q2','prev']; CH=dict(arman='Business_Male_02',dana='Business_Female_04',q1='Female_Adult_09',q2='Male_Adult_10',prev='Male_Adult_07')
ENV=dict(arman=[[0,'wait']],dana=[[0,'dana']],q1=[[0,'queue']],q2=[[0,'queue']],prev=[[0,'arman']])
T=json.load(open(O+'times.json')); go=T['arr_go']; ENV['arman']+=[[int((go+1.0)*30),'arman'],[int((T['leave']+5.5)*30),'lounge']]; ENV['dana']+=[[int((T['dana_go']+2.2)*30),'door']]
def head(n):
    b=open(O+n+'.act','rb'); hl=struct.unpack('<I',b.read(4))[0]; h=json.loads(b.read(hl)); nb=len(h['bones']); b.seek(4+hl+h['n']*nb*16); r=np.frombuffer(b.read(h['n']*28),np.float32).reshape(-1,7); b.seek(h['n']*len(h['morphs'])*4,1); return h['n'],r,np.frombuffer(b.read(h['n']*4),np.float32)
RT={n:head(n) for n in W0}; N=RT['arman'][0]; EXTRA={k:np.fromfile(O+k+'.prop','<f4').reshape(-1,8) for k in('suitcase','passport','key')}
def region(f0,f1,W):
    az=[];el=[]
    for n in W0:
        _,r,v=RT[n]; k=slice(f0,f1); p=r[k,:3][v[k]>.5]
        if not len(p): continue
        for dx,dz in((-.62,-.62),(.62,-.62),(-.62,.62),(.62,.62)): az+=list(np.degrees(np.arctan2(p[:,0]+dx*(.75),-(p[:,2]+dz*.75))))
        d=np.hypot(p[:,0],p[:,2]); el+=list(np.degrees(np.arctan2(2.0-1.6,np.maximum(d-.3,.45))))+list(np.degrees(np.arctan2(-1.62,np.maximum(d-.75,.42))))
    p=EXTRA['suitcase'][f0:f1,:3]; az+=list(np.degrees(np.arctan2(p[:,0],-p[:,2]))-14)+list(np.degrees(np.arctan2(p[:,0],-p[:,2]))+14)
    x0=(max(min(az)-4,-180)/360+.5)*W; x1=(min(max(az)+4,180)/360+.5)*W; y0=(.5-min(max(el)+3,60)/180)*W/2; y1=(.5-max(min(el)-2,-72)/180)*W/2; q=lambda v:int(v)//4*4; return [q(x0),q(y0),q(x1)-q(x0),q(y1)-q(y0)]
H=3.3; col=[1,.88,.73]
def spots(focus):
    L=[]; 
    def dl(x,y,p=70,ang=88): L.append((x,y,p,ang))
    for x,y in [(3.6,2.2),(4.7,3.7),(4.7,5.4),(6.1,3.7),(3.7,7.6),(5.6,7.6),(6.2,6.0)]: dl(x,y); dl(-x,y)
    for x,y in [(-3.0,.4),(-5.2,.5),(-3.0,-2.4),(-5.3,-2.3),(-4.2,-4.2),(-2.2,-4.2),(0,7.75)]: dl(x,y)
    for x,y in [(-1.0,-.45),(.72,-.45),(2.4,-.35)]: dl(x,y,60,95)
    for x in (-.5,.5): dl(x,1.45,42,76)
    for x in (-1.35,1.35): dl(x,1.05,40,76)
    dl(4.2,-.4,45,95)
    out=[]
    for x,y,p,ang in L:
        e=0
        for fx,fy,w in focus: r=math.hypot(x-fx,y-fy); h=H-.03-1.35; a=math.degrees(math.atan2(r,h)); e+=w*p/4/math.pi/(r*r+h*h)*max(0,min(1,(ang/2-a)/(ang/2*.75)))
        out.append((e,x,y,p,ang))
    # the ring chandelier and the lit ceiling tray as two soft helpers
    out.sort(reverse=True); return out
def job(f0,f1,W,ss,out,plate,shadows=1024,nl=7,ns=3,**k):
    pos=[(RT[n][1][(f0+f1)//2],RT[n][2][(f0+f1)//2],w) for n,w in(('arman',3),('dana',1.5),('q1',.7),('prev',1.),('q2',.5))]; sp=[s for s in spots([(p[0],-p[2],w) for p,v,w in pos if v>.5]) if s[0]>.01][:nl]
    li=[dict(p=[x,H-.03,-y],i=p/4/math.pi,a=math.radians(a/2),c=col,sh=shadows if i<ns else 0) for i,(e,x,y,p,a) in enumerate(sp)]
    act=[dict(n=n,char=CH[n],env=ENV[n]) for n in W0 if (RT[n][2][f0:f1]>.5).any()]
    pr=[dict(n='suitcase',glb='../obj/glb/ebd45b98bd7c4d95953b2f65a98572b3.glb',h=.99,recol=1,env='wait')]
    if EXTRA['passport'][f0:f1,7].any(): pr.append(dict(n='passport',box=[.088,.005,.125],col=[.02,.09,.16],rough=.55,tex=[None,None,'../lobby/passport.png']))
    if EXTRA['key'][f0:f1,7].any(): pr.append(dict(n='key',box=[.054,.0012,.0856],col=[.75,.6,.38],rough=.35))
    R=region(f0,f1,W); j=dict(W=W,ss=ss,reg=R,f0=f0,f1=f1,lights=li,actors=act,props=pr,plate=plate,plateFile='/home/user/work/rend/'+plate,out=out,mir=1,shk=.2,enc=['-crf','18','-preset','medium']); j.update(k); return j
SH=[(.5,1.45),(-.5,1.45),(1.35,1.05),(-1.35,1.05),(-3.0,.4),(-3.0,-2.4),(2.4,-.35),(-3.6,2.2)]
def full(f0,f1,W,ss,out,plate,shadows=1024,sel=SH,**k):   # every ceiling lamp, eight of them with shadows
    j=job(f0,f1,W,ss,out,plate); L=[]
    for e,x,y,p,a in spots([(0,1.3,1)]):
        s=any(abs(x-u)<.02 and abs(y-v)<.02 for u,v in sel); L.append(dict(p=[x,H-.03,-y],i=p/4/math.pi,a=math.radians(a/2),c=col,sh=shadows if s else 0))
    j['lights']=L; j.update(k); return j
if __name__=='__main__':
    # stills: python job.py stills W ss name t1 t2 ...
    if sys.argv[1]=='stills':
        W,ss,name=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        for a in sys.argv[5:]:
            t=T[a.split('+')[0]] if a[0].isalpha() else float(a); t=t if np.isscalar(t) else t[0][0]; t+=float(a.split('+')[1]) if '+' in a else 0; f=int(t*30); j=job(f,f+1,W,ss,f'/home/user/work/act/st/{name}',f'plate/plate{W}.png'); j['stills']=[f]; json.dump(j,open(f'/home/user/work/act/st/{name}_{a}.json','w')); print(a,f,j['reg'],len(j['lights']))
