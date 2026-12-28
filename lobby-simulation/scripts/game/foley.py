# the same steps, typing and taps as in the film, but as separate short sounds that come from their place in the room
import re,json,subprocess,numpy as np,soundfile as sf
s=open('/home/user/work/act/mix.py').read(); EV=[]; SND={}
head,rest=s.split('# voices: same loudness first')[0],s[s.index('# footsteps where a heel comes down'):s.index('# suitcase wheels')]; thuds=s[s.index('def thud('):s.index('# room\n')]
g={}; exec(head,g); exec(rest.split('ns=0')[0],g); st=g['step']; np.random.seed(0)
for k in range(4): SND[f'hard{k}']=st(False); 
for k in range(3): SND[f'soft{k}']=st(True)
rs=np.random.RandomState(5); cnt={}
def nm(k,n): cnt[k]=cnt.get(k,-1)+1; return f'{k}{cnt[k]%n}'
def put(x,t,pos,gn=1.,w=.25,ref=1.2): EV.append([x,round(float(t),3),[round(float(v),2) for v in pos],round(float(gn),3)])
g['step']=lambda soft:nm('soft',3) if soft else nm('hard',4); g['put']=put; r2=rest[rest.index('ns=0'):]; a,b=r2.split('# typing'); exec(a,g)
exec('# typing'+b.split('def typing')[0],g); ck=g['click']
for k in range(6): SND[f'click{k}']=ck()
g['click']=lambda:nm('click',6); exec('def typing'+b.split('def typing')[1],g)
bp=g['bp']; SR=48000
def thud(lo,hi,dec,gn,t,p):
    k=f'thud_{lo}_{hi}'; n=int(.3*SR); SND.setdefault(k,bp(np.random.randn(n),lo,hi)*np.exp(-np.arange(n)/SR*dec)); put(k,t,p,gn)
g['thud']=thud; exec(thuds.split('\n',1)[1],g)
n=SR*3; w=bp(np.random.randn(n+SR//2),110,900); f=np.linspace(0,1,SR//2); w[:SR//2]=w[:SR//2]*np.sqrt(f)+w[n:n+SR//2]*np.sqrt(1-f); SND['wheels']=w[:n]*.8
n=SR*6; b=np.cumsum(np.random.randn(n+SR))*.02; b=bp(b,45,420,1); b/=b.std(); h=bp(np.random.randn(n+SR),500,4000,1); h/=h.std(); x=b*.030+h*.0085; f=np.linspace(0,1,SR); x[:SR]=x[:SR]*np.sqrt(f)+x[n:n+SR]*np.sqrt(1-f); SND['room']=x[:n]*3
t=np.arange(int(.09*SR))/SR; SND['tick']=np.sin(2*np.pi*1250*t)*np.exp(-t*70)*.35; t=np.arange(int(.35*SR))/SR; SND['pick']=(np.sin(2*np.pi*660*t)+.6*np.sin(2*np.pi*990*t))*np.exp(-t*13)*.25
n=int(.75*SR); t=np.arange(n)/SR; ir=np.stack([bp(np.random.randn(n),180,5200,1)*np.exp(-t*8.4)*np.clip((t-.012)/.01,0,1) for _ in range(2)],1); SND['ir']=ir/np.abs(ir).max()*.9
D='/home/user/work/game/web/snd/'
for k,x in SND.items():
    x=np.asarray(x); pk=np.abs(x).max(); x=x/pk*.95 if pk>.95 else x; sf.write('/tmp/f.wav',x,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/f.wav','-c:a','libopus','-b:a','96k' if k in('ir','room') else '64k',D+k+'.ogg'],check=True)
EV.sort(key=lambda e:e[1]); json.dump(EV,open('/home/user/work/game/web/data/foley.json','w')); print(len(EV),'events',sorted(SND),EV[:3])
