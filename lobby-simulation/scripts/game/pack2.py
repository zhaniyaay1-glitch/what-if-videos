# packs the new performance: every person as one long track, named parts, bags, voices and small sounds
import sys,os,json,gzip,struct,subprocess,shutil,numpy as np; sys.path[:0]=['/home/user/work/act','/home/user/work/game']; W='/home/user/work/'; G=W+'act/gout2/'; L=W+'act/gout/'; O=W+'game/web/data/'; SN=W+'game/web/snd/'; sys.argv=['x','none']; import pack; from rig import *; import soundfile as sf
CH=pack.CH; T=json.load(open(G+'times.json')); SEG=json.load(open(G+'seg.json')); S={}
P=dict(arman=[(G+'arman','main'),(L+'arman_loops','loops'),(L+'arman_react','react'),(G+'arman_left','left')],dana=[(G+'dana','main'),(L+'dana_loops','loops')],q1=[(G+'q1','main'),(L+'q1_loops','loops'),(G+'q1_third','third')],q2=[(G+'q2','main'),(L+'q2_loops','loops'),(G+'q2_second','second')],prev=[(G+'prev','main')])
off={}; N={}
for n,ps in P.items():
    LS=[]; c=CH[n]; pos=0
    for f,tag in ps: l=pack.load(f+'.act'); 
    LS=[pack.load(f+'.act') for f,_ in ps]
    for (f,tag),l in zip(ps,LS): off[n,tag]=pos; N[n,tag]=l[0]['n']; pos+=l[0]['n']
    h=LS[0][0]; Q=np.concatenate([l[1] for l in LS]); R=np.concatenate([l[2] for l in LS]); M=np.concatenate([l[3] for l in LS]); V=np.concatenate([l[4] for l in LS]); Gz=np.concatenate([pack.lens(c,l[0],l[1],l[2]) for l in LS]) if n!='prev' else np.zeros(len(R))
    cb=open(W+f'game/data/{c}.chr','rb').read(); hd=json.loads(cb[4:4+struct.unpack('<I',cb[:4])[0]]); mk=[i for i,m in enumerate(h['morphs']) if m in hd['morphs']]; Q=Q*np.where(Q[:,:,3:]<0,-1,1); bk=[j for j in range(1,len(h['bones'])) if np.abs(Q[:,j]-Q[:1,j]).max()>.002]; fixed={h['bones'][j]:Q[0,j].round(5).tolist() for j in range(1,len(h['bones'])) if j not in bk}
    q=np.round(Q[:,bk].reshape(len(R),-1)*32767).astype(np.int16); r=np.concatenate([np.round(R[:,:3]*2500),np.round(R[:,3:]*32767)],1).astype(np.int16); m=np.round(np.clip(M[:,mk],0,1)*255).astype(np.uint8); a=np.stack([np.round(np.clip(V,0,1)*255),np.round(Gz*255)],1).astype(np.uint8); d=lambda x:np.diff(x,axis=0,prepend=np.zeros((1,x.shape[1]),x.dtype)); H=dict(n=len(R),bones=[h['bones'][j] for j in bk],morphs=[h['morphs'][i] for i in mk],fixed=fixed); hb=json.dumps(H).encode(); hb+=b' '*(-(4+len(hb))%4); open(O+n+'.trk','wb').write(gzip.compress(struct.pack('<I',len(hb))+hb+d(q).tobytes()+d(r).tobytes()+d(m).tobytes()+d(a).tobytes(),7)); shutil.copy(W+f'game/data/{c}.chr',O+n+'.chr'); print(n,len(R),'frames',round(os.path.getsize(O+n+'.trk')/1e6,2),'MB, shapes',len(mk))
for k,(a,b) in json.load(open(L+'segs.json')).items(): w=k.split('_')[0]; S[k]=[a+off[w,'loops'],b+off[w,'loops']]
for k,(w,a,b) in json.load(open(L+'react.json')).items(): S[w+'_'+k]=[a+off[w,'react'],b+off[w,'react']]
for k,v in json.load(open(G+'second.json')).items(): S[k]=[v[0]+1+off['q2','second'],v[1]-1+off['q2','second']] if isinstance(v,list) else v+off['q2','second']
TH=json.load(open(G+'third.json')); S.update({k:[v[0]+1+off['q1','third'],v[1]-1+off['q1','third']] for k,v in TH.items() if k not in('say','q1_say')}); S['q1_third0']=off['q1','third']; S['arman_left']=[off['arman','left']+int((T['leave']-1.5)*30),off['arman','left']+int((T['left_out']+.3)*30)]; S['arman_left0']=off['arman','left']; S['arman_sit']=[int((T['sat']+1)*30),int(T['H4']*30)]; S['q2_second0']=off['q2','second']; json.dump(S,open(O+'segs.json','w'))
# bags and small things run in step with their owner
def prop(name,parts): a=np.concatenate([p for p in parts]).astype('<f4'); open(O+name+'.prop.gz','wb').write(gzip.compress(a.tobytes(),7)); return len(a)
rd=lambda f:np.fromfile(G+f+'.prop','<f4').reshape(-1,8); hold=lambda a,n:np.repeat(a[None],n,0); mid=int(T['P1']*30)
for nm in('suitcase','passport'): m=rd(nm); print(nm,prop(nm,[m,hold(m[mid],N['arman','loops']),hold(m[mid],N['arman','react']),rd(nm+'_left')]))
prop('key',[rd('key')]); m=rd('bag2'); prop('bag2',[m,hold(m[0],N['q2','loops']),rd('bag2_second')])
# voices
LV=dict(p1=-6,a1=-3,d1=-4,a2=-3.5,d2=-6,d3=-4,a3=-1.5,d4=-4,a4=-2.5,n1=-2,a5=-2,a6=-1.5,a7=.5,a8=0,n2=.6,a9=2.2,a10=1.6,a11=-5,a12=-3.5,a13=-3.5,a14=-3.5,a15=-3.5,d5=-4,b1=-3,b2=-3,b3=-2.5,b4=-2.5,r4a=-3,r4b=-1.5,r4c=.5,r5a=-2.5,r5b=-1,w1=-3,w2=-3,w3=-2.5,w4=-2,r6a=-3,r6b=-1,r6c=-2.5,r7a=-2.5,r7b=-1,d6=-4,d7=-3.5)
def voice(tk,out,lv): y,sr=sf.read(W+f'voice/kz/{tk}.wav'); e=np.convolve(y**2,np.ones(1200)/1200,'same'); y=y/np.sqrt((y[e>e.max()*.02]**2).mean())*.11*10**(lv/20); y=np.tanh(y/.95)*.95; sf.write('/tmp/v.wav',y,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-af','highpass=f=75','-c:a','libopus','-b:a','72k',SN+out+'.ogg'],check=True)
TG=json.load(open(W+'voice/take_game2.json'))
for tk in sorted({s[0] for s in SEG}):
    if not os.path.exists(SN+tk+'.ogg'): voice(tk,tk,LV[tk.split('_')[0]])
for k in('r4a','r4b','r4c','b4','r5a','r5b'): voice(TG[k],k,LV[k])
TG3=json.load(open(W+'voice/take_game3.json'))
for k in('w1','w2','w3','w4','r6a','r6b','r6c','r7a','r7b','d6','d7'): voice(TG3[k],k,LV[k])
TG5=json.load(open(W+'voice/take_game5.json')); A5=json.load(open(W+'voice/al_game5.json')); A2=json.load(open(W+'voice/al_game2.json')); SAY=TH['say']; lt=lambda r:dict(dur=r['dur'],text=r['text'],letters=[[r['text'][i],x,y] for i,x,y in r['ch']])
for k in TG5: voice(TG5[k],k,-2.5); SAY[k]=dict(take=TG5[k],**lt(A5[TG5[k]]))
TG7=json.load(open(W+'voice/take_game7.json')); A7=json.load(open(W+'voice/al_game7.json'))
for k in TG7:
    if k[0] in 'rbw': voice(TG7[k],k,LV.get(k[:-1],-2.5)); SAY[k]=dict(take=TG7[k],**lt(A7[TG7[k]]))
for k in('r4a','r4b','r4c','b4','r5a','r5b'): SAY.setdefault(k,dict(text=A2[TG[k]]['text']))
A3=json.load(open(W+'voice/al_game3.json'))
for k in('w4','r6a','r6b','r7a','r7b'): SAY.setdefault(k,dict(text=A3[TG3[k]]['text']))
d5=TG['d5']; SAY['d5']=dict(take=d5,**{'from':[s for s in SEG if s[0]==d5][1][2]},**lt(A2[d5]))
# small sounds: steps, typing, taps, doors
rs=np.random.RandomState(5); EV={'main':[],'left':[],'second':[],'third':[]}; cn={}
def nm(k,n): cn[k]=cn.get(k,-1)+1; return f'{k}{cn[k]%n}'
def steps(act,char,tag,a=0,b=1e9,who=''):
    h,Q,R,M,V=pack.load(act+'.act'); A=Actor('x',char,1); X=R[:,:3]; Wq=R[:,3:]; n_=len(R)
    def bone(n):
        c=[A.i[n]]; 
        while A.par[c[-1]]>=0: c.append(A.par[c[-1]])
        w=Wq; p=X
        for k in c[::-1][1:]: p=p+qr(w,np.broadcast_to(A.rp[k],(n_,3))); w=qm(w,Q[:,k])
        return p
    sp=np.r_[0,np.linalg.norm(np.diff(X[:,[0,2]],axis=0),axis=1)]*30; sp[sp>4]=0; sp=np.convolve(sp,np.ones(9)/9,'same')
    for sd in'LR':
        F=bone(sd+'_Foot'); fz=np.r_[0,np.linalg.norm(np.diff(F,axis=0),axis=1)]*30; down=False
        for f in range(1,n_-1):
            if sp[f]<.3 or V[f]<.5: down=fz[f]<.3; continue
            if fz[f]<.32 and not down:
                down=True; p=F[f]
                if a<=f/30<b: soft=(-1.9<p[0]<3.2 and -.8<p[2]<1.5) or (abs(p[0])<1.5 and -4.9<p[2]<-2.2); EV[tag].append([nm('soft',3) if soft else nm('hard',4),round(f/30,3),[round(float(v),2) for v in p],.06 if soft else .085,who])
            elif fz[f]>.8: down=False
for n in('arman','dana','q2','prev'): steps(G+n,CH[n],'main',who=n)
steps(G+'arman_left',CH['arman'],'left',T['leave']-1.5); steps(G+'q2_second',CH['q2'],'second'); steps(G+'q1_third',CH['q1'],'third'); Lt=lambda k,i=0:T[k][i][0]; E=EV['main']
def typing(a,c):
    t=a
    while t<c:
        for _ in range(rs.randint(3,9)):
            if t<c: E.append([nm('click',6),round(t,3),[1.0,.93,-.95],.03]); t+=rs.uniform(.09,.2)
        t+=rs.uniform(.2,.6)
typing(Lt('d1')+2.3,Lt('d1',1)-.1); typing(T['a2_end']+.7,Lt('d3')-.5); th=lambda k,t,p,g,tag='main',who='':EV[tag].append([k,round(float(t),3),p,g,who])
th('thud_250_2600',Lt('a2')+1.92,[-.1,1.1,-1.],.10); th('thud_900_5000',T['tk'],[0,1.1,-1.],.05); th('thud_140_900',Lt('a8')-.1,[.27,1.1,-1.],.14); th('thud_140_900',Lt('a8')-.04,[-.27,1.1,-1.],.13)
for k in range(3): th('thud_200_1600',Lt('a9',1)+.02+k*.5,[-.17,1.1,-1.],.09)
th('thud_70_420',T['sat']-.9,[-3.4,.5,1.9],.2,who='arman'); th('thud_300_1500',T['sat']-.7,[-3.4,.5,1.9],.05,who='arman')
for k in EV: EV[k].sort(key=lambda e:e[1])
json.dump(EV,open(O+'foley.json','w')); print({k:len(v) for k,v in EV.items()}); SR=48000; n=int(1.5*SR); t=np.arange(n)/SR; from scipy.signal import butter,sosfilt; bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x); x=bp(rs.randn(n),140,1400)*np.sin(np.pi*np.clip(t/1.35,0,1))**.7*.20+np.sin(2*np.pi*(58+16*t)*t)*np.sin(np.pi*np.clip(t/1.35,0,1))*.05; k=int(1.3*SR); x[k:]+=bp(rs.randn(n-k),120,900)*np.exp(-np.arange(n-k)/SR*40)*.6; sf.write('/tmp/f.wav',np.clip(x,-1,1),SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/f.wav','-c:a','libopus','-b:a','64k',SN+'door.ogg'],check=True)
json.dump(dict(seg=SEG,times=T,say=TH['say'],come=[[k[0].split('_')[0],k[1]] for k in TH['q1_say']]),open(O+'film.json','w')); print('total',round(sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(W+'game/web') for f in fs)/1e6,1),'MB')
