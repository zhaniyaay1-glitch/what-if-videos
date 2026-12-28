import sys,os,json,struct,gzip,shutil,subprocess,numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
W='/home/user/work/'; O=W+'game/web/data/'; CH=dict(arman='Business_Male_02',dana='Business_Female_04',q1='Female_Adult_09',q2='Male_Adult_10',prev='Male_Adult_07'); what=sys.argv[1:] or['tracks','tex','snd','misc']
def load(p):
    b=open(p,'rb').read(); hl=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+hl]); F,nb,nm=h['n'],len(h['bones']),len(h['morphs']); o=4+hl; Q=np.frombuffer(b,'<f4',F*nb*4,o).reshape(F,nb,4).astype(float); o+=F*nb*16; R=np.frombuffer(b,'<f4',F*7,o).reshape(F,7).astype(float); o+=F*28; M=np.frombuffer(b,'<f4',F*nm,o).reshape(F,nm); o+=F*nm*4; return h,Q,R,M,np.frombuffer(b,'<f4',F,o)
sys.path.insert(0,W+'act')
def lens(char,h,Q,R): # how much the eyes rest on the player: 1 = looking into the lens
    from rig import Actor,qm,qr,qc,nz
    a=Actor('x',char,1); j=a.i['REye']; ch=[j]; 
    while a.par[ch[-1]]>=0: ch.append(a.par[ch[-1]])
    Wq=R[:,3:]; P=R[:,:3]
    for k in ch[::-1][1:]: P=P+qr(Wq,np.broadcast_to(a.rp[k],(len(R),3))); Wq=qm(Wq,Q[:,k])
    f=qr(qm(Wq,np.broadcast_to(qc(a.rW[j]),(len(R),4))),np.broadcast_to([0,0,1.],(len(R),3))); d=nz(np.array([0,1.6,0])-P); ang=np.degrees(np.arccos(np.clip((f*d).sum(-1),-1,1))); w=(ang<3).astype(float); k=np.hanning(11); k/=k.sum(); return np.convolve(np.pad(w,5,'edge'),k,'valid')
if 'tracks' in what:
    seg=json.load(open(W+'act/gout/segs.json')); off={}
    for n,c in CH.items():
        L=[load(W+f'act/out/{n}.act')]; 
        for f in(f'{n}_loops',f'{n}_react'):
            if os.path.exists(W+f'act/gout/{f}.act'): off[f]=sum(l[0]['n'] for l in L); L.append(load(W+f'act/gout/{f}.act'))
        h=L[0][0]; Q=np.concatenate([l[1] for l in L]); R=np.concatenate([l[2] for l in L]); M=np.concatenate([l[3] for l in L]); V=np.concatenate([l[4] for l in L]); G=np.concatenate([lens(c,l[0],l[1],l[2]) for l in L]) if n in('arman','dana') else np.zeros(len(R))
        cb=open(W+f'game/data/{c}.chr','rb').read(); hd=json.loads(cb[4:4+struct.unpack('<I',cb[:4])[0]]); mk=[i for i,m in enumerate(h['morphs']) if m in hd['morphs']]
        Q=Q*np.where((Q[:,:,3:]<0),-1,1); bk=[j for j in range(1,len(h['bones'])) if np.abs(Q[:,j]-Q[:1,j]).max()>.002]; fixed={h['bones'][j]:Q[0,j].round(5).tolist() for j in range(1,len(h['bones'])) if j not in bk}
        q=np.round(Q[:,bk].reshape(len(R),-1)*32767).astype(np.int16); r=np.concatenate([np.round(R[:,:3]*2500),np.round(R[:,3:]*32767)],1).astype(np.int16); m=np.round(np.clip(M[:,mk],0,1)*255).astype(np.uint8); a=np.stack([np.round(np.clip(V,0,1)*255),np.round(G*255)],1).astype(np.uint8)
        d=lambda x:np.diff(x,axis=0,prepend=np.zeros((1,x.shape[1]),x.dtype)); H=dict(n=len(R),bones=[h['bones'][j] for j in bk],morphs=[h['morphs'][i] for i in mk],fixed=fixed); hb=json.dumps(H).encode(); hb+=b' '*(-(4+len(hb))%4); out=struct.pack('<I',len(hb))+hb+d(q).tobytes()+d(r).tobytes()+d(m).tobytes()+d(a).tobytes(); open(O+n+'.trk','wb').write(gzip.compress(out,7)); print(n,'frames',len(R),'bones',len(bk),'shapes',len(mk),round(os.path.getsize(O+n+'.trk')/1e6,2),'MB'); shutil.copy(W+f'game/data/{c}.chr',O+n+'.chr')
    S={}
    for k,(a,b) in seg.items(): w=k.split('_')[0]; S[k]=[a+off[w+'_loops'],b+off[w+'_loops']]
    if os.path.exists(W+'act/gout/react.json'):
        for k,(w,a,b) in json.load(open(W+'act/gout/react.json')).items(): S[w+'_'+k]=[a+off[w+'_react'],b+off[w+'_react']]
    json.dump(S,open(O+'segs.json','w'))
if 'tex' in what:
    def f(a): n,x,s=a; im=Image.open(W+f'rend/chars/{CH[n]}/{x}.png'); im=im.resize((s,s),Image.LANCZOS) if im.width>s else im; im.save(O+f'{n}_{x}.webp',quality=88 if 'normal' not in x else 90,method=5)
    L=[]
    for n in CH:
        b=n in('arman','dana'); L+=[(n,'head_color',2048 if b else 1024),(n,'head_normal',1024 if b else 512),(n,'body_color',1024),(n,'body_normal',1024 if b else 512),(n,'opacity_color',1024 if b else 512)]
    list(ThreadPoolExecutor(2).map(f,L))
if 'misc' in what:
    shutil.copy(W+'game/r_v.f32',O+'room_v.f32'); shutil.copy(W+'game/r_i.u32',O+'room_i.u32')
    V=np.fromfile(W+'game/r_v.f32','<f4').reshape(-1,3); T=np.fromfile(W+'game/r_i.u32','<u4'); open(O+'room.bin.gz','wb').write(gzip.compress(struct.pack('<II',len(V),len(T))+np.round(V*3000).astype(np.int16).tobytes()+(b'\0\0' if len(V)%2 else b'')+np.diff(T.astype(np.int64),prepend=0).astype(np.int32).tobytes(),8)); [os.remove(O+x) for x in('room_v.f32','room_i.u32')]
    d=np.fromfile(W+'rend/plate/dist2x.f32','<f4').reshape(3840,7680); d=d.reshape(1920,2,3840,2).max((1,3)) if 0 else d[1::4,1::4][:960,:1920]; u=np.round(np.clip(d,0,21.8)*3000).astype(np.uint16); open(O+'depth0.gz','wb').write(gzip.compress(np.diff(u,axis=1,prepend=np.zeros((960,1),np.uint16)).tobytes(),8))
    for n in('arman','dana','queue','lounge'): a=np.fromfile(W+f'rend/plate/pr_{n}.f32','<f4').reshape(128,256,4); b=np.stack([a[::2,::2,k] for k in range(4)],-1); b=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4; open(O+f'pr_{n}.gz','wb').write(gzip.compress(b.astype(np.float16).tobytes(),8))
    for p in('suitcase','passport','key'): open(O+p+'.prop.gz','wb').write(gzip.compress(open(W+f'act/out/{p}.prop','rb').read(),7))
    shutil.copy(W+'obj/glb/ebd45b98bd7c4d95953b2f65a98572b3.glb',O+'suitcase.glb'); shutil.copy(W+'lobby/passport.png',O+'passport.png')
if 'snd' in what:
    import soundfile as sf; sys.path.insert(0,W+'act'); seg=json.load(open(W+'act/out/seg.json')); LV=dict(p1=-6,a1=-3,d1=-4,a2=-3.5,d2=-6,d3=-4,a3=-1.5,d4=-4,a4=-2.5,a5=-2,a6=-1.5,a7=.5,a8=0,a9=2.2,a10=1.6,a11=-5,a12=-3.5,a13=-3.5,a14=-3.5,a15=-3.5)
    for tk in sorted({s[0] for s in seg}):
        y,sr=sf.read(W+f'voice/kz/{tk}.wav'); e=np.convolve(y**2,np.ones(1200)/1200,'same'); y=y/np.sqrt((y[e>e.max()*.02]**2).mean())*.11*10**(LV[tk.split('_')[0]]/20); y=np.tanh(y/.95)*.95; sf.write('/tmp/v.wav',y,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-af','highpass=f=75','-c:a','libopus','-b:a','72k',W+f'game/web/snd/{tk}.ogg'],check=True)
    if os.path.exists(W+'voice/take_game.json'):
        G=dict(r1a=-3.5,r1b=-1.5,r1c=.8,r2a=-4,r2b=.3,r2c=1.4,e_calm=-3.5,e_angry=-1.5)
        for k,tk in json.load(open(W+'voice/take_game.json')).items(): y,sr=sf.read(W+f'voice/kz/{tk}.wav'); e=np.convolve(y**2,np.ones(1200)/1200,'same'); y=y/np.sqrt((y[e>e.max()*.02]**2).mean())*.11*10**(G[k]/20); y=np.tanh(y/.95)*.95; sf.write('/tmp/v.wav',y,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-af','highpass=f=75','-c:a','libopus','-b:a','72k',W+f'game/web/snd/{k}.ogg'],check=True)
    json.dump(dict(seg=seg,times=json.load(open(W+'act/out/times.json'))),open(O+'film.json','w'))
t=sum(os.path.getsize(os.path.join(r,x)) for r,_,f in os.walk(W+'game/web') for x in f); print('total',round(t/1e6,1),'MB')
