# packs case 3: bodies, movements on one time line, voices, steps, the lift. Arguments: body, move, voice (nothing = all)
import sys,os,json,gzip,struct,subprocess,shutil,numpy as np; W='/home/user/work/'; sys.path[:0]=[W+'act',W+'game']; what=sys.argv[1:] or['body','move','voice']; sys.argv=['x','none']; import pack; from rig import *; import soundfile as sf
C=os.environ.get('C3O',W+'act/c3/'); O=os.environ.get('NO',W+'game/web/data/noise/'); SN=os.environ.get('NS',W+'game/web/snd/noise/'); V=os.environ.get('C3V',W+'voice/c3/'); os.makedirs(O,exist_ok=True); os.makedirs(SN,exist_ok=True); CH=dict(askhat='Askhat',nurlan='Nurlan',dana='Business_Female_04')
if 'body' in what:
    from PIL import Image
    for n in('askhat','nurlan'):
        shutil.copy(W+f'game/data/{CH[n]}.chr',O+n+'.chr')
        for x,s in(('head_color',2048),('head_normal',1024),('body_color',2048),('body_normal',1024),('opacity_color',1024)): im=Image.open(W+f'rend/chars/{CH[n]}/{x}.png'); im=im.resize((s,s),Image.LANCZOS) if im.width>s else im; im.save(O+f'{n}_{x}.webp',quality=88 if 'normal' not in x else 90,method=5)
    print('bodies',[f for f in sorted(os.listdir(O)) if f[0] in 'an'])
if 'move' in what:
    J=json.load(open(C+'time.json'))
    for n,c in CH.items():
        h,Q,R,M,Vv=pack.load(C+n+'.act'); G=pack.lens(c,h,Q,R); cb=open(W+f'game/data/{c}.chr','rb').read(); hd=json.loads(cb[4:4+struct.unpack('<I',cb[:4])[0]]); mk=[i for i,m in enumerate(h['morphs']) if m in hd['morphs']]; Q=Q*np.where(Q[:,:,3:]<0,-1,1); bk=[j for j in range(1,len(h['bones'])) if np.abs(Q[:,j]-Q[:1,j]).max()>.002]; fixed={h['bones'][j]:Q[0,j].round(5).tolist() for j in range(1,len(h['bones'])) if j not in bk}
        q=np.round(Q[:,bk].reshape(len(R),-1)*32767).astype(np.int16); r=np.concatenate([np.round(R[:,:3]*2500),np.round(R[:,3:]*32767)],1).astype(np.int16); m=np.round(np.clip(M[:,mk],0,1)*255).astype(np.uint8); a=np.stack([np.round(np.clip(Vv,0,1)*255),np.round(G*255)],1).astype(np.uint8); d=lambda x:np.diff(x,axis=0,prepend=np.zeros((1,x.shape[1]),x.dtype)); H=dict(n=len(R),bones=[h['bones'][j] for j in bk],morphs=[h['morphs'][i] for i in mk],fixed=fixed); hb=json.dumps(H).encode(); hb+=b' '*(-(4+len(hb))%4); open(O+n+'.trk','wb').write(gzip.compress(struct.pack('<I',len(hb))+hb+d(q).tobytes()+d(r).tobytes()+d(m).tobytes()+d(a).tobytes(),7)); print(n,len(R),'frames',round(os.path.getsize(O+n+'.trk')/1e6,2),'MB, eye contact',round(float(G.mean()),2))
    # steps on stone and carpet, typing, the lift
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
                if fz[f]<.32 and not down: down=True; p=F[f]; soft=(-1.9<p[0]<3.2 and -.8<p[2]<1.5) or (abs(p[0])<1.5 and -4.9<p[2]<-2.2); E.append([nm('soft',3) if soft or n=='askhat' else nm('hard',4),round(f/30,3),[round(float(v),2) for v in p],.055 if soft or n=='askhat' else .085,n])
                elif fz[f]>.8: down=False
    L=J['lines']; al=json.load(open(V+'al.json')); tk={k:v[1] for k,v in json.load(open(V+'take.json')).items()}; end=lambda k:L[k][0]+al[tk[k]]['ch'][-1][2]
    for a,c in((.0,.35),(end('d1')+.5,L['s1'][0]-.2),(L['s3'][0]+1.4,L['s4'][0]+.6)):
        t=a
        while t<c: E.append([nm('click',6),round(t,3),[1.0,.93,-.95],.03,'dana']); t+=rs.uniform(.09,.24)
    mk=J['marks']; E+=[['noise/ding',round(mk['ding'],3),[6.9,2.4,-3.7],.16,'nurlan'],['noise/lift',round(mk['lift_open']-.1,3),[7.0,1.4,-3.7],.13,'nurlan'],['noise/lift',round(mk['lift_close']-.1,3),[7.0,1.4,-3.7],.11,'nurlan']]; E.sort(key=lambda e:e[1]); json.dump(E,open(O+'foley.json','w'))
    say={k:dict(text=al[t]['text'],dur=round(al[t]['dur'],3),letters=[[al[t]['text'][i],x,y] for i,x,y in al[t]['ch']]) for k,t in tk.items()}
    json.dump(dict(scenes=J['scenes'],loops=J['loops'],lines=J['lines'],marks=J['marks'],say=say),open(O+'film.json','w'),ensure_ascii=False); print('steps and small sounds',len(E),'| lines',len(say),'| on the time line',len(J['lines']))
if 'voice' in what:
    from concurrent.futures import ThreadPoolExecutor
    LV=dict(d1=-4,s1=.5,s2=-1,s3=0,s4=-3.5,r1a=-3,r1b=-.5,r1c=.5,s5=-1.5,s6=1,r2a=-2.5,r2b=.5,r2c=0,d2=-3.5,s7=-1,n1=0,n2=-1.5,n3=-2,r3a=-3,r3b=-1,r3c=-.5,n4=-1.5,r4a=-3,r4b=-1,r4c=.5,s8=1,n5=.5,s9=1,n6=.5,r5a=-3,r5b=.5,r5c=1,d3=-3,n7=-2.5,r6a=-.5,r6b=-2,r6c=1,e1=-3.5,e2=-3,e3=-3,e4=1,e5=1.2,e6=1,a10=.5,a15=1,a16=.5,a7=-1.5,a9=-1,a12=-3.5,a13=-3.5,b2=0,b3=-1,b6=-.5,b13=0,b14=1,b10=-3.5,b11=-3.5); tk={k:v[1] for k,v in json.load(open(V+'take.json')).items()}
    def one(k):
        y,sr=sf.read(V+tk[k]+'.wav'); e=np.convolve(y**2,np.ones(1200)/1200,'same'); y=y/np.sqrt((y[e>e.max()*.02]**2).mean())*.11*10**(LV.get(k,-3 if k[0]!='b' else -4)/20); y=np.tanh(y/.95)*.95; f=f'/tmp/v_{k}.wav'; sf.write(f,y,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af','highpass=f=70','-c:a','libopus','-b:a','72k',SN+k+'.ogg'],check=True); os.remove(f)
    list(ThreadPoolExecutor(3).map(one,tk)); print('voices',len(os.listdir(SN)),round(sum(os.path.getsize(SN+f) for f in os.listdir(SN))/1e6,2),'MB')
