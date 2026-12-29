# packs case 2: bodies, movements on one time line, voices, steps, the ring. Arguments: body, move, voice (nothing = all)
import sys,os,json,gzip,struct,subprocess,shutil,numpy as np; W='/home/user/work/'; sys.path[:0]=[W+'act',W+'game']; what=sys.argv[1:] or['body','move','voice']; sys.argv=['x','none']; import pack; from rig import *; import soundfile as sf
C=os.environ.get('C2O',W+'act/c2/'); O=W+'game/web/data/ring/'; SN=W+'game/web/snd/ring/'; V=os.environ.get('C2V',W+'voice/c2/'); os.makedirs(O,exist_ok=True); os.makedirs(SN,exist_ok=True); CH=dict(madina='Business_Female_03',gulnar='Gulnar',dana='Business_Female_04')
if 'body' in what:
    from PIL import Image
    for n in('madina','gulnar'):
        shutil.copy(W+f'game/data/{CH[n]}.chr',O+n+'.chr')
        for x,s in(('head_color',2048),('head_normal',1024),('body_color',2048),('body_normal',1024),('opacity_color',1024)): im=Image.open(W+f'rend/chars/{CH[n]}/{x}.png'); im=im.resize((s,s),Image.LANCZOS) if im.width>s else im; im.save(O+f'{n}_{x}.webp',quality=88 if 'normal' not in x else 90,method=5)
    print('bodies',[f for f in sorted(os.listdir(O)) if f[0] in 'mg'])
if 'move' in what:
    J=json.load(open(C+'time.json'))
    for n,c in CH.items():
        h,Q,R,M,Vv=pack.load(C+n+'.act'); G=pack.lens(c,h,Q,R); cb=open(W+f'game/data/{c}.chr','rb').read(); hd=json.loads(cb[4:4+struct.unpack('<I',cb[:4])[0]]); mk=[i for i,m in enumerate(h['morphs']) if m in hd['morphs']]; Q=Q*np.where(Q[:,:,3:]<0,-1,1); bk=[j for j in range(1,len(h['bones'])) if np.abs(Q[:,j]-Q[:1,j]).max()>.002]; fixed={h['bones'][j]:Q[0,j].round(5).tolist() for j in range(1,len(h['bones'])) if j not in bk}
        q=np.round(Q[:,bk].reshape(len(R),-1)*32767).astype(np.int16); r=np.concatenate([np.round(R[:,:3]*2500),np.round(R[:,3:]*32767)],1).astype(np.int16); m=np.round(np.clip(M[:,mk],0,1)*255).astype(np.uint8); a=np.stack([np.round(np.clip(Vv,0,1)*255),np.round(G*255)],1).astype(np.uint8); d=lambda x:np.diff(x,axis=0,prepend=np.zeros((1,x.shape[1]),x.dtype)); H=dict(n=len(R),bones=[h['bones'][j] for j in bk],morphs=[h['morphs'][i] for i in mk],fixed=fixed); hb=json.dumps(H).encode(); hb+=b' '*(-(4+len(hb))%4); open(O+n+'.trk','wb').write(gzip.compress(struct.pack('<I',len(hb))+hb+d(q).tobytes()+d(r).tobytes()+d(m).tobytes()+d(a).tobytes(),7)); print(n,len(R),'frames',round(os.path.getsize(O+n+'.trk')/1e6,2),'MB, eye contact',round(float(G.mean()),2))
    for p in('pad','ring'): open(O+p+'.prop.gz','wb').write(gzip.compress(open(C+p+'.prop','rb').read(),7))
    # steps on stone and carpet, typing, the pad on the counter
    rs=np.random.RandomState(5); E=[]; cn={}
    def nm(k,n): cn[k]=cn.get(k,-1)+1; return f'{k}{cn[k]%n}'
    for n,c in CH.items():
        h,Q,R,M,Vv=pack.load(C+n+'.act'); A=Actor('x',c,1); X=R[:,:3]; Wq=R[:,3:]; N=len(R)
        def bone(b):
            ch=[A.i[b]]
            while A.par[ch[-1]]>=0: ch.append(A.par[ch[-1]])
            w=Wq; p=X
            for k in ch[::-1][1:]: p=p+qr(w,np.broadcast_to(A.rp[k],(N,3))); w=qm(w,Q[:,k])
            return p
        sp=np.r_[0,np.linalg.norm(np.diff(X[:,[0,2]],axis=0),axis=1)]*30; sp[sp>4]=0; sp=np.convolve(sp,np.ones(9)/9,'same')
        for sd in'LR':
            F=bone(sd+'_Foot'); fz=np.r_[0,np.linalg.norm(np.diff(F,axis=0),axis=1)]*30; down=False
            for f in range(1,N-1):
                if sp[f]<.3 or Vv[f]<.5: down=fz[f]<.3; continue
                if fz[f]<.32 and not down: down=True; p=F[f]; soft=(-1.9<p[0]<3.2 and -.8<p[2]<1.5) or (abs(p[0])<1.5 and -4.9<p[2]<-2.2); E.append([nm('soft',3) if soft or n=='gulnar' else nm('hard',4),round(f/30,3),[round(float(v),2) for v in p],.055 if soft or n=='gulnar' else .085,n])
                elif fz[f]>.8: down=False
    L=J['lines']; al=json.load(open(V+'al.json')); tk={k:v[1] for k,v in json.load(open(V+'take.json')).items()}; end=lambda k:L[k][0]+al[tk[k]]['ch'][-1][2]
    for a,c in((.1,.5),(end('d1')+.7,L['m1'][0]-.35),(L['m2'][0]+.7,L['m3'][0]+.3)):
        t=a
        while t<c: E.append([nm('click',6),round(t,3),[1.0,.93,-.95],.03,'dana']); t+=rs.uniform(.09,.24)
    E.append(['thud_300_1500',round(J['marks']['put'],3),[.42,1.1,-.95],.07,'dana']); E.sort(key=lambda e:e[1]); json.dump(E,open(O+'foley.json','w'))
    say={k:dict(text=al[t]['text'],dur=round(al[t]['dur'],3),letters=[[al[t]['text'][i],x,y] for i,x,y in al[t]['ch']]) for k,t in tk.items()}
    json.dump(dict(scenes=J['scenes'],loops=J['loops'],lines=J['lines'],say=say),open(O+'film.json','w'),ensure_ascii=False); print('steps and small sounds',len(E),'| lines',len(say),'| on the time line',len(J['lines']))
if 'voice' in what:
    from concurrent.futures import ThreadPoolExecutor
    LV=dict(d1=-4,m1=-1,m2=-3,m3=-3.5,m4=-2,r1a=-4,r1b=0,r1c=-.5,m5=-3,m6=0,m7=.8,r2a=-3.5,r2b=.5,r2c=-.5,d2=-4,g1=-4.5,m8=1,g2=-2.5,g3=-4.5,r3a=-4,r3b=-5,r3c=-3,g4=-4,m9=1.8,r4a=-3,r4b=0,r4c=-1,d3=-3,m10=-4,r5a=-4.5,r5b=-4,r5c=.5,g5=-4.5,r6a=-4,r6b=-5,r6c=-3,e1=-4,e2=-4,e3=-3.5,e4=.5,a6=-1,a8=-.5,a10=0,a15=1,a16=0,a7=-1.5,a9=-1); tk={k:v[1] for k,v in json.load(open(V+'take.json')).items()}
    sys.path.insert(0,W+'case2'); import c2lines as l; WHO={x[0]:x[1] for p in(l.PART1,l.PART2,l.PART3,l.PART4,l.PART5,l.PART6,l.END,l.FREE) for x in p}|{o[3]:o[4] for i in range(1,7) for o in getattr(l,f'Q{i}')[1]}   # Гүлнар speaks a little lower, so that the two women are easy to tell apart
    def one(k):
        y,sr=sf.read(V+tk[k]+'.wav'); e=np.convolve(y**2,np.ones(1200)/1200,'same'); y=y/np.sqrt((y[e>e.max()*.02]**2).mean())*.11*10**(LV.get(k,-3 if k[0]!='b' else -4)/20); y=np.tanh(y/.95)*.95; f=f'/tmp/v_{k}.wav'; sf.write(f,y,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af','highpass=f=75'+(',rubberband=pitch=0.9:formant=preserved:pitchq=quality' if WHO[k]=='Гүлнар' else ''),'-c:a','libopus','-b:a','72k',SN+k+'.ogg'],check=True); os.remove(f)
    list(ThreadPoolExecutor(3).map(one,tk)); print('voices',len(os.listdir(SN)),round(sum(os.path.getsize(SN+f) for f in os.listdir(SN))/1e6,2),'MB')
