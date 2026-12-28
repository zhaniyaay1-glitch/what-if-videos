# final stereo sound: voices placed in the room, footsteps, typing, wheels, room tone
import sys; sys.path.insert(0,'/home/user/work/act'); from rig import *; import soundfile as sf,struct; from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
O='/home/user/work/act/out/'; SR=48000; T=json.load(open(O+'times.json')); SEG=json.load(open(O+'seg.json')); N=int(T['end']*SR); rs=np.random.RandomState(1); dry=np.zeros((N+SR*3,2)); wet=np.zeros((N+SR*3,2))
def bp(x,lo,hi,o=2): s=butter(o,[max(lo,20),min(hi,SR*.49)],'band',fs=SR,output='sos'); return sosfilt(s,x)
def put(x,t,pos,g=1.,w=.25,ref=1.2): # equal-power pan from the direction, level from the distance
    az=np.arctan2(pos[0],-pos[2]); d=max(.5,np.linalg.norm(np.asarray(pos)-[0,1.6,0])); p=np.sin(az)*.62; a=g*(ref/d)**.8; i=int(t*SR); 
    if i<0 or i>=N: return
    x=x[:len(dry)-i]; l,r=np.cos((p+1)*np.pi/4),np.sin((p+1)*np.pi/4); dry[i:i+len(x)]+=np.stack([x*l,x*r],1)*a*1.414; wet[i:i+len(x)]+=np.stack([x*l,x*r],1)*g*w
def load(n):
    b=open(O+n+'.act','rb').read(); hl=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+hl]); nb=len(h['bones']); o=4+hl; F=h['n']; a=Actor(n,h['char'],F/30+.01); a.F=F; a.t=np.arange(F)/30; Q=np.frombuffer(b,'<f4',F*nb*4,o).reshape(F,nb,4).astype(float); o+=F*nb*16; R=np.frombuffer(b,'<f4',F*7,o).reshape(F,7).astype(float); W=[None]*nb;P=[None]*nb
    for j,p in enumerate(a.par): W[j]=R[:,3:] if p<0 else qm(W[p],Q[:,j]); P[j]=R[:,:3] if p<0 else P[p]+qr(W[p],np.broadcast_to(a.rp[j],(F,3)))
    o+=F*28+F*len(h['morphs'])*4; return a,np.stack(P,1),np.frombuffer(b,'<f4',F,o)
A={n:load(n) for n in('arman','dana','prev')}
# voices: same loudness first, then the emotional curve of the script
LV=dict(p1=-6,a1=-3,d1=-4,a2=-3.5,d2=-6,d3=-4,a3=-1.5,d4=-4,a4=-2.5,a5=-2,a6=-1.5,a7=.5,a8=0,a9=2.2,a10=1.6,a11=-5,a12=-3.5,a13=-3.5,a14=-3.5,a15=-3.5); cache={}
for tk,who,a,b,s in SEG:
    if tk not in cache:
        y,sr=sf.read(f'/home/user/work/voice/kz/{tk}.wav'); y=resample_poly(y,2,1); e=np.convolve(y**2,np.ones(2400)/2400,'same'); act=e>e.max()*.02; y=y/np.sqrt((y[act]**2).mean())*.085*10**(LV[tk.split('_')[0]]/20); hp=butter(2,75,'high',fs=SR,output='sos'); cache[tk]=sosfilt(hp,y)
    x=cache[tk][int(a*SR):int(b*SR)].copy(); n=min(480,len(x)//4); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); f=min(int(s*30),A[who][1].shape[0]-1); put(x,s,A[who][1][f,A[who][0].i['Head']],1.,.30 if who!='prev' else .4)
# footsteps where a heel comes down
def step(soft): 
    n=int(.16*SR); t=np.arange(n)/SR; x=bp(rs.randn(n),90,260 if soft else 420)*np.exp(-t*(55 if soft else 60))*1.3+(0 if soft else 1)*bp(rs.randn(n),1200,4200)*np.exp(-t*190)*.55+(0 if soft else 1)*np.sin(2*np.pi*165*t)*np.exp(-t*70)*.25; k=int(.045*SR); y=np.zeros(n+k); y[:n]+=x; y[k:]+=x*.35; return y*rs.uniform(.8,1.15)
ns=0
for n in A:
    a,P,V=A[n]; pel=P[:,a.i['Pelvis']]; sp=np.r_[0,np.linalg.norm(np.diff(pel[:,[0,2]],axis=0),axis=1)]*30; sp=np.convolve(sp,np.ones(9)/9,'same')
    for sd in 'LR':
        y=P[:,a.i[sd+'_Foot'],1]; fz=np.r_[0,np.linalg.norm(np.diff(P[:,a.i[sd+'_Foot']],axis=0),axis=1)]*30; down=False
        for f in range(1,len(y)-1):
            if sp[f]<.3 or V[f]<.5: down=fz[f]<.3; continue
            if fz[f]<.32 and not down: down=True; p=P[f,a.i[sd+'_Foot']]; soft=(-1.9<p[0]<3.2 and -.8<p[2]<1.5) or (abs(p[0]+4.45)<1.7 and abs(p[2]-1.55)<1.2); put(step(soft),f/30,p,.085 if not soft else .06,.35); ns+=1
            elif fz[f]>.8: down=False
# typing
def click(): n=int(.05*SR); t=np.arange(n)/SR; return bp(rs.randn(n),1500,5200)*np.exp(-t*230)*rs.uniform(.5,1)+bp(rs.randn(n),250,700)*np.exp(-t*120)*.5
def typing(a,c):
    t=a
    while t<c:
        for _ in range(rs.randint(3,9)):
            if t<c: put(click(),t,(1.0,.93,-.95),.030,.12); t+=rs.uniform(.09,.21)
        t+=rs.uniform(.25,.9)
L=lambda k,i=0:T[k][i][0]
typing(1.0,T['prev_go']-3.3); typing(L('d1')+3.4,L('d1',1)+.3); typing(T['a2_end']+1.3,L('d3')-1.5)
# suitcase wheels
S=np.fromfile(O+'suitcase.prop','<f4').reshape(-1,8); sp=np.r_[0,np.linalg.norm(np.diff(S[:,[0,2]],axis=0),axis=1)]*30; sp=np.convolve(np.minimum(sp,1.6),np.ones(7)/7,'same'); e=np.interp(np.arange(N)/SR,np.arange(len(sp))/30,sp); x=bp(rs.randn(N),110,900)*np.clip(e,0,1.4)*.05*(1+.35*np.interp(np.arange(N)/SR,np.arange(0,N/SR,.07),rs.rand(len(np.arange(0,N/SR,.07))))); px=np.interp(np.arange(N)/SR,np.arange(len(S))/30,S[:,0]); pz=np.interp(np.arange(N)/SR,np.arange(len(S))/30,S[:,2]); d=np.hypot(px,pz)+.8; p=np.sin(np.arctan2(px,-pz))*.62; x=x*(1.2/d)**.8; W=np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],1)*1.4; dry[:N]+=W; wet[:N]+=W*.3
for f in range(1,len(S)):  # wheels crossing tile joints every 1.2 m
    if sp[f]>.25 and (np.floor((S[f,0]+.6)/1.2)!=np.floor((S[f-1,0]+.6)/1.2) or np.floor(-S[f,2]/1.2)!=np.floor(-S[f-1,2]/1.2)): n=int(.06*SR); put(bp(rs.randn(n),200,1400)*np.exp(-np.arange(n)/SR*90),f/30,(S[f,0],0,S[f,2]),.07,.3)
def thud(lo,hi,dec,g,t,p): n=int(.3*SR); put(bp(rs.randn(n),lo,hi)*np.exp(-np.arange(n)/SR*dec),t,p,g,.25)
thud(250,2600,60,.10,L('a2')+1.92,(-.1,1.1,-1.)); thud(900,5000,140,.05,2.7,(0,1.1,-1.)); thud(140,900,40,.13,L('a8')-.05,(.27,1.1,-1.)); thud(140,900,40,.12,L('a8')+.02,(-.27,1.1,-1.)); 
for k in range(3): thud(200,1600,70,.09,L('a9',1)+.02+k*.5,(-.17,1.1,-1.))
thud(70,420,14,.20,T['sat']-.9,(-3.4,.5,1.9)); thud(300,1500,20,.05,T['sat']-.7,(-3.4,.5,1.9))
# room
n=int(.75*SR); t=np.arange(n)/SR; ir=np.stack([bp(rs.randn(n),180,5200,1)*np.exp(-t*8.4)*np.clip((t-.012)/.01,0,1) for _ in range(2)],1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(dry)] for c in(0,1)],1)
m=dry+rv; br=np.stack([bp(np.cumsum(rs.randn(len(m)))*.02,45,420,1) for _ in(0,1)],1); br/=br.std(); hi=np.stack([bp(rs.randn(len(m)),500,4000,1) for _ in(0,1)],1); hi/=hi.std(); slow=1+.18*np.interp(np.arange(len(m))/SR,np.arange(0,len(m)/SR+3,3),rs.uniform(-1,1,len(np.arange(0,len(m)/SR+3,3))))[:,None]; m+=(br*.0030+hi*.00085)*slow
m=m[:N]; k=np.arange(N)/SR; m*=(1-ss((k-T['fade'])/2.0))[:,None]*ss(k/.6)[:,None]; pk=np.abs(m).max(); m=np.tanh(m/.95*1.0)*.95 if pk>.95 else m
sf.write(O+'mix.wav',m.astype(np.float32),SR,subtype='PCM_24'); print('length',round(N/SR,2),'peak',round(pk,2),'steps',ns)
