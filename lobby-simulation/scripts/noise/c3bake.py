# case 3, the performance: Асхат, Нұрлан and Дана on one common time line of named scenes
import sys,json,os; sys.path[:0]=['/home/user/work/act','/home/user/work/case3']; from rig import *; import story_tools as st,soundfile as sf, c3lines as l
V=os.environ.get('C3V','/home/user/work/voice/c3/'); OUT=os.environ.get('C3O','/home/user/work/act/c3/'); os.makedirs(OUT,exist_ok=True); AL=json.load(open(V+'al.json')); TK={k:v[1] for k,v in json.load(open(V+'take.json')).items()}; CAM=pt(0,0,1.6)
WHO={x[0]:x[1] for p in(l.PART1,l.PART2,l.PART3,l.PART4,l.PART5,l.PART6,l.END,l.FREE) for x in p}|{o[3]:o[4] for i in range(1,7) for o in getattr(l,f'Q{i}')[1]}; WHO={k:{'Асхат':'askhat','Нұрлан':'nurlan','Дана':'dana'}[v] for k,v in WHO.items()}
A_=lambda k:AL[TK[k]]; D=lambda k:A_(k)['ch'][-1][2]
SA,SB,SD=(-.40,1.44),(.42,1.44),(.96,.60)
INN=[(-8.05,5.7),(-7.75,4.5),(-6.7,3.8),(-5.3,3.2),(-3.4,2.3),(-1.9,1.92),(-1.05,1.66),SA]; ROOM=[SA,(-1.05,1.72),(-1.95,1.96),(-3.4,2.3),(-5.3,3.2),(-6.7,3.8),(-7.75,4.5),(-8.05,5.7)]
LIFT=[(7.80,3.70),(6.55,3.68),(5.2,3.05),(3.9,2.36),(2.85,2.02),(1.9,1.80),(1.08,1.62),SB]; TOLIFT=[SB,(1.08,1.72),(1.9,1.92),(2.9,2.12),(3.9,2.45),(5.2,3.1),(6.55,3.68),(7.8,3.7)]; STAFF=[SD,(1.65,.22),(2.45,-.35),(3.3,-.50),(4.15,-.75),(4.25,-1.75)]
ln=lambda p:np.hypot(*np.diff(np.array(p),axis=0).T).sum()
T={};LN={};MK={};cur=[0.]
def S(name,*steps,tail=.55,least=0):
    a=t=cur[0]
    for s in steps:
        if s[0]=='w': t+=s[1]
        elif s[0]=='m': MK[s[1]]=t
        elif s[0]=='at': t=max(t,a+s[1])
        else: t+=s[1] if len(s)>1 else .45; LN[s[0]]=t; t+=D(s[0])
    b=np.ceil(max(t+tail,a+least)*FPS)/FPS; T[name]=[a,b]; cur[0]=b
VA=1.66; go0=.6; AW=go0+ln(INN)/VA+.35   # Асхат comes with quick steps
S('s0',('d1',.5),('at',AW-1.2),('s1',.0),('s2',.45),('s3',.45),('s4',.5))
W=lambda n:S(n,('w',12.),tail=0)
W('w1'); [S(k,(k,.35)) for k in('r1a','r1b','r1c')]
S('p2',('s5',.35),('s6',.4)); W('w2'); [S(k,(k,.35)) for k in('r2a','r2b','r2c')]
VB=1.45; BW=ln(LIFT)/VB+.25
S('p3',('d2',.3),('m','dgo'),('s7',.25),('m','ago'),('w',1.5),('m','ding'),('w',1.35),('m','bgo'),('w',BW-1.1),('n1',.0),('n2',.45),('n3',.4)); W('w3'); [S(k,(k,.35)) for k in('r3a','r3b','r3c')]
S('p4',('n4',.4)); W('w4'); [S(k,(k,.35)) for k in('r4a','r4b','r4c')]
S('p5',('m','aback'),('w',ln(INN)/VA+.35-1.7),('s8',.0),('n5',.45),('s9',.35),('n6',.35)); W('w5'); [S(k,(k,.35)) for k in('r5a','r5b','r5c')]
S('p6',('m','dback'),('w',1.6),('d3',.0),('n7',.6)); W('w6'); [S(k,(k,.4)) for k in('r6a','r6b','r6c')]
S('eg',('e1',.7),('e2',.5),('m','hand'),('w',2.6),('m','eg_go'),('w',4.6),tail=0); S('em',('e3',.4),('m','em_go'),('w',5.0),tail=0); S('eb',('e4',.3),('e5',.12),('e6',.1),('w',1.2),tail=0); MK['hand']=LN['e2']+1.0
LOOP={}
def L(who,name,d): LOOP[who+'_'+name]=[cur[0],cur[0]+d]; cur[0]+=d
for n in('listen0','listen1','talk0','talk1','think'): L('askhat',n,14 if n!='think' else 8)
for n in('listen0','listen1','talk0','talk1','think'): L('nurlan',n,14 if n!='think' else 8)
for n in('idle','listen0','talk0','off'): L('dana',n,14 if n!='off' else 2)
L('askhat','off',2); L('nurlan','off',2)
DUR=cur[0]+.2; F=int(DUR*FPS); t=np.arange(F)/FPS; at=lambda n:T[n][0]; en=lambda n:T[n][1]
def loud(keys):
    x=np.zeros(F)
    for k in keys:
        y,sr=sf.read(V+TK[k]+'.wav'); r=np.sqrt(np.maximum(np.convolve(y**2,np.ones(800)/800,'same'),0)); i=np.arange(int(LN[k]*FPS)+1,min(F,int((LN[k]+len(y)/sr)*FPS))); x[i]=np.clip(r[np.clip(((i/FPS-LN[k])*sr).astype(int),0,len(r)-1)]/np.percentile(r,95),0,1)
    return x
def letters(keys): return [(A_(k)['text'][i],LN[k]+a,LN[k]+b) for k in keys for i,a,b in A_(k)['ch']]
said=lambda n:[k for k in LN if WHO[k]==n]
def nods(L): return sum(a*np.sin(np.pi*np.clip((t-t0)/d,0,1))**2*np.cos(2*np.pi*(t-t0)/d*n) if n else a*np.sin(np.pi*np.clip((t-t0)/d,0,1)) for t0,d,a,n in L) if L else np.zeros(F)
def scene_end(x): return min([b for a,b in list(T.values())+list(LOOP.values()) if a<=x+.02<b] or [DUR])
def play(A,x,c,f=0,sp=1.,fade=.6): n=clip(c)[0]['n']; f=min(f,max(0,n-70)); A.play(x,c,f=f,sp=sp,fade=fade,loop=(f,n-4),t1=scene_end(x)-.5/FPS,fo=1e-4)   # a movement ends with its scene, it does not run into the next ones
def put(A,x,pos,face): k=t>=x; A.X[k]=(pos[0],0,-pos[1]); A.yaw[k]=yaw_to(pos,face)
def cyc(c): return clip(c)[0]['n']-1
AF,BF=(-.02,.1),(.02,.1); AB,BA=(.10,1.18),(-.10,1.18)   # towards the student; towards the other guest
ab2=ab3=None
# ---- Асхат
A=Actor('askhat','Askhat',DUR); A.place(*INN[0],INN[1])
ac=dict(w1='m_idle_nervous_01',r1a='m_gestic_talk_relaxed_01',r1b='m_gestic_talk_angry_01',r1c='m_gestic_talk_angry_02',p2='m_gestic_talk_angry_02',w2='m_idle_angry_01',r2a='m_gestic_talk_neutral_03',r2b='m_gestic_talk_angry_01',r2c='m_gestic_shrug_01',p3='m_idle_breathe_02',w5='m_idle_angry_02',r5a='m_gestic_talk_neutral_02',r5b='m_idle_angry_01',r5c='m_gestic_talk_angry_02',p6='m_idle_nervous_02',w6='m_idle_neutral_02',r6a='m_idle_breathe_01',r6b='m_gestic_talk_nervous_01',r6c='m_gestic_talk_angry_01',eg='m_idle_breathe_01',em='m_gestic_talk_neutral_01',eb='m_idle_angry_01')
A.play(0,'m_idle_breathe_01',f=20,loop=(20,160)); off={'w3','r3a','r3b','r3c','p4','w4','r4a','r4b','r4c'}
for n in T:
    if n in ac: put(A,at(n),SA,AF); play(A,at(n),ac[n],f=10,fade=.01)
e=A.walk(go0,INN,v=VA,name='m_walk_fast_01',cyc=cyc('m_walk_fast_01'),step=1.5,end_face=AF); print('Асхат at the desk',round(e,2),'first word',round(LN['s1'],2)); play(A,e-.15,'m_gestic_talk_nervous_01',fade=.6); play(A,LN['s3']-.35,'m_gestic_talk_angry_01',f=5,fade=.6); play(A,LN['s4']-.45,'m_idle_breathe_02',f=10,fade=.7)
play(A,LN['s6']-.3,'m_gestic_talk_angry_01',f=60,fade=.5); play(A,LN['s7']-.35,'m_gestic_talk_neutral_03',f=5,fade=.5); ga=A.walk(MK['ago']-.1,ROOM,v=1.55,name='m_walk_fast_02',cyc=cyc('m_walk_fast_02'),step=1.5)
k=t>=at('p5'); A.X[k]=(INN[0][0],0,-INN[0][1]); A.yaw[k]=yaw_to(INN[0],INN[1]); play(A,at('p5'),'m_idle_breathe_01',fade=.01); e5=A.walk(at('p5')+.02,INN,v=VA,name='m_walk_fast_01',cyc=cyc('m_walk_fast_01'),step=1.5,end_face=AF); print('Асхат back',round(e5,2),'says',round(LN['s8'],2)); play(A,e5-.15,'m_gestic_talk_angry_01',f=20,fade=.5); play(A,LN['s9']-.3,'m_gestic_talk_angry_02',f=20,fade=.4); A.turn(LN['n5']+.2,AB,.6); play(A,LN['n6']-.1,'m_idle_angry_01',f=10,fade=.6); A.turn(LN['n6']+1.2,AF,.8)
for n in list(ac)[list(ac).index('w5'):]: k=(t>=at(n))&(t<en(n)); A.X[k]=(SA[0],0,-SA[1]); A.yaw[k]=yaw_to(SA,AF); play(A,at(n),ac[n],f=10,fade=.01)
A.yaw[(t>=at('w5'))&(t<en('w5'))]=yaw_to(SA,(-.0,.55)); A.turn(LN['r5c']+1.0,AB,.6); A.turn(at('p6')+1.0,(.45,.7),.8); A.turn(LN['n7']-.1,AF,.8); A.turn(at('eg')+.35,AB if 0 else (.42,1.50),.8); play(A,LN['e2']-.4,'m_gestic_talk_relaxed_01',f=5,fade=.6); play(A,MK['hand']-.5,'m_idle_breathe_02',f=20,fade=.6)
for x in(at('em'),at('eb')): k=t>=x; A.X[k]=(SA[0],0,-SA[1]); A.yaw[k]=yaw_to(SA,AF)
play(A,at('em'),ac['em'],fade=.01); play(A,at('eb'),ac['eb'],f=10,fade=.01); A.turn(at('eb')+.1,(.42,1.30),.5); play(A,LN['e5']-.3,'m_gestic_talk_angry_02',f=20,fade=.35); s5=env(t,LN['e5']-.2,en('eb')+9,.6,.1)*((t>=at('eb'))&(t<en('eb'))); A.X[:,0]+=.10*s5
A.walk(MK['eg_go'],ROOM,v=1.12,name='m_walk_neutral_02',cyc=37,step=1.21); k=t>=at('em'); A.X[k&(t<at('eb'))]=(SA[0],0,-SA[1]); A.yaw[k&(t<at('eb'))]=yaw_to(SA,AF)
play(A,at('em'),ac['em'],fade=.01); A.walk(MK['em_go'],ROOM,v=1.2,name='m_walk_slow_01',cyc=cyc('m_walk_slow_01'),step=1.1)
k=t>=at('eb'); A.X[k]=(SA[0],0,-SA[1]); A.yaw[k]=yaw_to(SA,AF); play(A,at('eb'),ac['eb'],f=10,fade=.01); A.turn(at('eb')+.1,(.42,1.30),.5); play(A,LN['e5']-.3,'m_gestic_talk_angry_02',f=20,fade=.35); A.X[:,0]+=.10*s5
for n,c,f in(('listen0','m_gestic_listen_neutral_02',0),('listen1','m_gestic_listen_angry_01',10),('talk0','m_gestic_talk_neutral_01',0),('talk1','m_gestic_talk_angry_01',0),('think','m_idle_breathe_02',10),('off','m_idle_breathe_01',0)): x=LOOP['askhat_'+n][0]; put(A,x,SA,AF); play(A,x,c,f=f,fade=.01)
av=np.ones(F)
for n in off: av[(t>=at(n))&(t<en(n))]=0
# ---- Нұрлан
B=Actor('nurlan','Nurlan',DUR); B.place(*LIFT[0],LIFT[1]); B.play(0,'m_idle_breathe_01',f=20,loop=(20,79))
bc=dict(w3='m_idle_waiting_01',r3a='m_gestic_shrug_01',r3b='m_gestic_talk_self_assured_02',r3c='m_gestic_talk_excited_02',p4='m_gestic_talk_self_assured_01',w4='m_idle_waiting_02',r4a='m_idle_scratch_head_01',r4b='m_gestic_talk_excited_01',r4c='m_gestic_talk_angry_01',p5='m_idle_look_around_01',w5='m_idle_angry_01',r5a='m_gestic_listen_neutral_01',r5b='m_gestic_talk_angry_01',r5c='m_gestic_shrug_02',p6='m_idle_breathe_02',w6='m_idle_waiting_01',r6a='m_gestic_talk_excited_01',r6b='m_idle_breathe_01',r6c='m_idle_neutral_03',eg='m_gestic_talk_nervous_01',em='m_gestic_shrug_01',eb='m_gestic_talk_angry_02')
k=t>=at('p3'); B.X[k]=(LIFT[0][0],0,-LIFT[0][1]); B.yaw[k]=yaw_to(LIFT[0],LIFT[1]); eb=B.walk(MK['bgo'],LIFT,v=VB,name='m_walk_cool_01',cyc=cyc('m_walk_cool_01'),step=1.3,end_face=BF); print('Нұрлан at the desk',round(eb,2),'first word',round(LN['n1'],2)); play(B,eb-.15,'m_gestic_talk_excited_01',f=5,fade=.6); play(B,LN['n2']-.35,'m_gestic_talk_self_assured_01',f=10,fade=.6); play(B,LN['n3']-.35,'m_gestic_talk_neutral_04',f=10,fade=.6)
for n in bc: put(B,at(n),SB,BF); play(B,at(n),bc[n],f=8,fade=.01)
B.turn(LN['s8']-.8,(-.6,1.75),.7); B.turn(LN['s8']+1.6,BA,.7); play(B,LN['n5']-.35,'m_gestic_talk_self_assured_01',f=30,fade=.5); play(B,LN['n6']-.35,'m_gestic_talk_excited_02',f=10,fade=.5); B.turn(LN['n6']+1.1,BF,.8); [B.yaw.__setitem__((t>=at(n))&(t<en(n)),yaw_to(SB,BF)) for n in('r5a','r5b','r5c')]; B.yaw[(t>=at('w5'))&(t<en('w5'))]=yaw_to(SB,(.0,.55)); B.turn(LN['r5b']+.1,BA,.5); B.turn(at('p6')+.9,(.75,.6),.8); B.turn(LN['n7']-.2,BF,.8); play(B,LN['n7']-.3,'m_gestic_shrug_01',f=0,fade=.5)
for n in('w6','r6a','r6b','r6c','eg','em','eb'): B.yaw[t>=at(n)]=yaw_to(SB,BF)
B.turn(at('eg')+.05,(-.40,1.50),.7); play(B,LN['e2']-.2,'m_idle_breathe_01',f=20,fade=.6); B.walk(MK['eg_go']+.5,TOLIFT,v=1.18,name='m_walk_neutral_01',cyc=37,step=1.21)
for n in('em','eb'): put(B,at(n),SB,BF); play(B,at(n),bc[n],f=8,fade=.01)
play(B,at('em'),'m_idle_breathe_02',f=20,fade=.01); B.turn(LN['e3']+.5,BA,.7); play(B,MK['em_go']+.5,'m_gestic_shrug_01',f=0,fade=.5); B.turn(MK['em_go']+3.2,BF,.8); B.yaw[t>=at('eb')]=yaw_to(SB,BF); B.turn(at('eb')-.05,(-.40,1.30),.5); s6=env(t,LN['e4']+.2,en('eb')+9,.6,.1)*((t>=at('eb'))&(t<en('eb'))); B.X[:,0]-=.08*s6
for n,c,f in(('listen0','m_gestic_listen_relaxed_01',0),('listen1','m_gestic_listen_neutral_01',10),('talk0','m_gestic_talk_self_assured_01',0),('talk1','m_gestic_talk_excited_01',0),('think','m_idle_waiting_01',10),('off','m_idle_breathe_01',0)): x=LOOP['nurlan_'+n][0]; put(B,x,SB,BF); play(B,x,c,f=f,fade=.01)
bv=np.ones(F); bv[t<MK['ding']]=0
# ---- Дана
N=Actor('dana','Business_Female_04',DUR); KEY=(1.02,1.25); N.place(*SD,KEY); N.play(0,'f_idle_breathe_01',f=20,loop=(20,77)); typ=[(.0,.35),(LN['d1']+D('d1')+.5,LN['s1']-.2),(LN['s3']+1.4,LN['s4']+.6)]; N.turn(LN['d1']-.35,(.35,.55),.7); play(N,LN['d1']-.35,'f_gestic_talk_relaxed_01',f=10); N.turn(LN['d1']+D('d1')+.2,KEY,.8); play(N,LN['d1']+D('d1')+.1,'f_idle_breathe_01',f=30); N.turn(LN['s1']-.1,(.3,1.3),.8); N.turn(LN['s3']+1.,KEY,.7); N.turn(LN['s4']+.7,(.3,1.3),.8)
HERE=[n for n in T if n in('s0','w1','r1a','r1b','r1c','p2','w2','r2a','r2b','r2c','p3','p6','w6','r6a','r6b','r6c','eg','em','eb')]; dv=np.ones(F); LK=(.15,1.3)
for i,n in enumerate(T):
    if n=='s0': continue
    if n in HERE: put(N,at(n),SD,LK if n!='p3' else (.2,.9)); play(N,at(n),['f_idle_breathe_01','f_idle_neutral_01','f_gestic_listen_neutral_01'][i%3],f=15,fade=.01)
    else: dv[(t>=at(n))&(t<en(n))]=0
play(N,LN['d2']-.3,'f_gestic_talk_neutral_02',f=10,fade=.5); N.turn(MK['dgo']-.3,(2.2,.1),.8); de=N.walk(MK['dgo'],STAFF,v=1.25,name='f_walk_neutral_01',cyc=36,step=1.21); dv[(t>=de-.15)&(t<at('p6'))]=0
k=t>=at('p6'); N.X[k]=(4.25,0,1.75); db=N.walk(at('p6'),STAFF[::-1],v=1.42,name='f_walk_neutral_02',cyc=cyc('f_walk_neutral_02'),step=1.21,end_face=(.0,.85)); print('Дана back',round(db,2),'says',round(LN['d3'],2)); play(N,db-.1,'f_gestic_talk_neutral_02',f=20,fade=.6); play(N,LN['d3']+D('d3')+.1,'f_idle_breathe_01',f=20,fade=.7)
for n in HERE[HERE.index('w6'):]: N.X[t>=at(n)]=(SD[0],0,-SD[1]); N.yaw[t>=at(n)]=yaw_to(SD,LK)
play(N,LN['e6']-.35,'f_gestic_talk_angry_01',f=20,fade=.35); N.turn(LN['e6']-.35,(2.4,.4),.5)
for n,c,f in(('idle','f_idle_neutral_01',0),('listen0','f_gestic_listen_neutral_01',0),('talk0','f_gestic_talk_neutral_01',0),('off','f_idle_breathe_01',0)): x=LOOP['dana_'+n][0]; put(N,x,SD,(.2,.7) if n!='idle' else LK); play(N,x,c,f=f,fade=.01); dv[(t>=x)&(t<LOOP['dana_'+n][1])]=n!='off'
# ---- eyes
for X in(A,B,N): X.fk()
hd=lambda X:X.P[:,X.i['Head']]+[0,.05,0]; HA,HB,HN=hd(A),hd(B),hd(N); HH=dict(askhat=HA,nurlan=HB,dana=HN); CA=np.repeat(CAM[None],F,0); fix=lambda *p:np.repeat(pt(*p)[None],F,0); down=lambda s:fix(s[0]*.8,.75,.95)
def look(K,first):
    o=first.copy()
    for k in sorted(K,key=lambda q:q[0]): z=sm5((t-k[0])/(k[2] if len(k)>2 else .36))[:,None]; o=o*(1-z)+k[1]*z
    return o
def others(K,me,skip=()): return K+[(LN[k]+.22,HH[WHO[k]]) for k in LN if WHO[k]!=me and k not in skip]
snap=lambda n,x:(at(n),x,.02); ends=lambda n:(LOOP[n][0],LOOP[n][1])
ak=[(.8,fix(-3.4,2.3,1.5)),(go0+ln(INN)/VA-2.4,CA)]+[snap(n,CA) for n in T if n!='s0']; ak=others(ak,'askhat')
ak+=[(LN['s1']-.1,CA),(LN['s3']+.7,fix(-2.6,2.6,2.3)),(LN['s3']+1.7,CA),(LN['s4']-.3,down(SA)),(LN['s4']+1.,CA),(LN['s5']+.2,fix(-2.6,2.6,2.2)),(LN['s5']+1.3,CA),(LN['s6']-.1,CA),(LN['s7']-.2,CA),(MK['ago']-.1,fix(-2.6,2.1,1.5)),(at('p5')+.05,fix(-4.,2.6,1.5),.02),(LN['s8']-.9,CA),(LN['s8']+1.7,HB),(LN['s8']+2.4,CA),(LN['s9']-.15,HB,.25),(LN['s9']+1.5,CA),(LN['n6']+D('n6')-.2,CA),(at('w1')+4,down(SA)),(at('w1')+5.4,CA),(at('w2')+3.5,fix(-2.6,2.6,2.0)),(at('w2')+4.6,CA),(at('w5')+2,HB),(at('w5')+4.5,CA),(at('w5')+8,HB),(at('w5')+9.6,CA),(at('w6')+3,HB),(at('w6')+4.6,CA),(at('w6')+7.5,down(SA)),(at('w6')+9,CA),(LN['r1a']+1.4,down(SA)),(LN['r1a']+2.5,CA),(LN['r1b']+.7,CA),(LN['r5a']+1.3,HB),(LN['r5a']+2.2,CA),(LN['r5c']+1.1,HB),(LN['r6b']+1.1,down(SA)),(LN['r6b']+2.1,CA),(LN['r6c']+1.7,HB),(LN['r6c']+2.6,CA),
 (at('eg')+.4,HB),(LN['e2']-.2,HB),(MK['hand']+.5,fix(.0,1.44,1.12)),(MK['hand']+1.2,HB),(MK['eg_go']-.4,CA),(MK['eg_go']+.5,fix(-3,2.2,1.5)),(LN['e3']-.1,CA),(MK['em_go']-.1,fix(-3,2.2,1.4)),(at('eb')+.1,HB,.3),(LN['e5']-.1,HB),(LN['e6']+.35,HN)]
ak+=[(x[0],CA,.02) for n,x in LOOP.items() if n.startswith('askhat')]+[(LOOP['askhat_think'][0]+1.2,down(SA)),(LOOP['askhat_think'][0]+5,CA),(LOOP['askhat_listen1'][0]+7,fix(-2.6,2.6,2.)),(LOOP['askhat_listen1'][0]+8.3,CA)]
bk=[(0,fix(4.,3.4,1.6),.02),(MK['bgo']+.5,fix(3.6,2.3,1.6)),(MK['bgo']+2.0,CA)]+[snap(n,CA) for n in T if t[0]+at(n)>at('p3')+1]; bk=others(bk,'nurlan',skip=[k for k in LN if LN[k]<MK['bgo']])
bk+=[(LN['n1']-.2,CA),(LN['n1']+1.6,fix(2.6,2.6,2.4)),(LN['n1']+2.5,CA),(LN['n2']+1.,HN if 0 else fix(-.9,1.2,1.3)),(LN['n2']+1.9,CA),(at('w3')+3,fix(.9,.8,1.2)),(at('w3')+4.4,CA),(at('w3')+8,fix(-1.6,2.4,1.5)),(at('w3')+9.4,CA),(at('w4')+4,fix(2.,2.6,1.6)),(at('w4')+5.4,CA),(LN['r3c']+1.1,fix(-3,2.8,1.6)),(LN['r3c']+2.2,CA),(LN['r4a']+1.4,down(SB)),(LN['r4a']+2.4,CA),(at('p5')+.9,fix(-3.4,2.4,1.55)),(at('p5')+1.8,HA),(LN['n5']-.2,HA,.25),(LN['n6']-.1,HA),(LN['n6']+1.1,CA),(LN['n6']+D('n6')+.1,CA),(at('w5')+3.5,HA),(at('w5')+6,CA),(at('w5')+9.8,HA),(LN['r5b']+.0,CA),(LN['r5b']+.6,HA),(LN['r5a']+2.,CA),(at('w6')+5,HA),(at('w6')+6.5,CA),(LN['n7']-.1,CA),(LN['r6a']+1.,HA),(LN['r6a']+1.9,CA),(LN['e1']-.45,HA),(LN['e1']+1.5,down(SB)),(LN['e1']+2.3,HA),(MK['eg_go']-.1,CA),(MK['eg_go']+1.1,fix(3,2.6,1.5)),(LN['e4']-.2,HA,.25),(LN['e3']+.4,HA),(MK['em_go']+3.,CA),(LN['e6']+.4,HN)]+[(x[0],CA,.02) for n,x in LOOP.items() if n.startswith('nurlan')]+[(LOOP['nurlan_think'][0]+1.,fix(1.2,1.6,1.9)),(LOOP['nurlan_think'][0]+4.6,CA),(LOOP['nurlan_talk1'][0]+6,fix(1.6,2.,1.6)),(LOOP['nurlan_talk1'][0]+7.2,CA)]
scr=fix(1.12,1.06,1.18); nk=[snap(n,HB if n in('eb',) else HA) for n in T if n!='s0']; nk=others(nk,'dana'); nk+=[(LN['d1']-.4,CA),(LN['d1']+D('d1')+.2,scr),(LN['s1']-.35,HA),(LN['s3']+1.1,scr),(LN['s4']+.8,HA),(LN['d2']-.2,HA),(LN['d2']+1.2,CA),(MK['dgo']-.1,fix(2.8,-.2,1.5)),(at('p6')+.05,fix(2.,.1,1.5),.05),(at('p6')+.7,CA),(LN['d3']+1.4,HB),(LN['d3']+2.4,CA),(LN['n7']+.3,HB),(LN['e6']-.4,fix(3.4,-.3,1.5),.25)]+[(x[0],CA if 'idle' not in n else scr,.02) for n,x in LOOP.items() if n.startswith('dana')]+[(LOOP['dana_idle'][0]+5,fix(-.36,1.4,1.6)),(LOOP['dana_idle'][0]+9,scr)]
walkw=lambda L_:1-sum(.75*env(t,a,b,.7,.7) for a,b in L_)
A.lean(.010*np.sin(2*np.pi*t/3.4)+.09*env(t,LN['s4']-.2,LN['s4']+D('s4')+.4,.6,.7)+.07*env(t,LN['s8']+.6,LN['s8']+D('s8')+.3,.4,.5)+.06*env(t,LN['s6']-.1,LN['s6']+D('s6')+.4,.4,.5)+.07*env(t,LN['e5']-.1,en('eb')+1,.4,.5)*(t<en('eb')))
A.aim(look(ak,CA),walkw([(MK['ago']+.2,en('p3')+.1),(MK['eg_go']+.4,en('eg')+.1),(MK['em_go']+.3,en('em')+.1)]),pitoff=nods([(LN['s2'],.8,.09,0),(LN['s6']+.2,.9,.10,1),(LN['r2a']+.1,.8,.11,0),(LN['r1a']+.05,.9,.12,0),(LN['r5a']+.05,.8,.10,0),(LN['e2']+.1,1.,.12,0),(LN['s9'],.7,.12,0),(MK['hand']+.4,.9,.12,0)]),leak=.15)
B.lean(.010*np.sin(2*np.pi*t/3.9)+.06*env(t,LN['n3']-.2,LN['n3']+D('n3')+.4,.5,.6)+.10*env(t,LN['e1']-.1,LN['e1']+2.4,.5,.7)+.06*env(t,LN['e4']-.1,en('eb')+1,.4,.5)*(t<en('eb'))); B.aim(look(bk,CA),walkw([(MK['eg_go']+.9,en('eg')+.1)]),pitoff=nods([(LN['n1']+.0,.8,.12,0),(LN['r3a']+.1,.9,.10,0),(LN['r4a']+.0,.9,.13,0),(LN['r6a']+.0,.8,.13,0),(LN['e1']+.0,.9,.13,0),(MK['hand']+.4,.9,.13,0),(LN['r3b']+.0,.8,.08,1)]),roll=nods([(LN['n3']+.2,1.6,.08,0),(LN['n4']+.1,1.4,-.07,0),(LN['n7']+.0,1.2,.07,0)]),leak=.17)
N.lean(.10*sum(env(t,a,b,.4,.4) for a,b in typ)); N.aim(look(nk,scr),walkw([(MK['dgo']+.3,de+.2)]),pitoff=nods([(LN['d1']+.1,.8,.09,0),(LN['d3']+.1,.8,.11,0),(LN['d2']+.1,.8,.10,0)]),leak=.2)
# ---- hands
def point(X,x,d,target,h='R',far=.44): X.fk(); s=X.P[:,X.i[h+'_UpperArm']]; v=nz(target-s-[0,.25,0]); w=env(t,x,x+d,.28,.45); X.reach(h,s+v*far+[0,-.03,0],w,v,(0,-1,0),pole=(-.6 if h=='R' else .6,-.8,0),pw=.6); X.curl(h,.8,w,'234'); X.fk()
up=lambda x:x[:]*0+pt(-2.6,2.6,3.2)
point(A,LN['s3']+.35,1.5,up(HA)); point(A,LN['s5']+.1,1.3,up(HA)); point(A,LN['s8']+1.7,.9,HB-[0,.12,0],'L',.38); point(B,LN['n5']+.15,1.4,HA-[0,.12,0],'R',.38); point(B,LN['e4']+.05,1.4,HA-[0,.05,0],far=.30); point(A,LN['e5']+.1,1.3,HB-[0,.05,0],far=.30)
def chest(X,x,d): X.fk(); w=env(t,x,x+d,.5,.6); X.reach('R',X.P[:,X.i['Spine2']]+st.front(X)*.17+st.side(X)*-.03+[0,-.02,0],w,st.side(X)+[0,.35,0],-st.front(X),pole=(-.5,-1,0),pw=.6,flat=.5); X.fk()
chest(B,LN['e1']+.0,2.2); chest(A,LN['s9']+.1,1.3); chest(B,LN['n1']+.15,1.4); chest(A,LN['r1a']+.0,1.5); chest(B,LN['r4a']+.1,1.8) if 0 else None
# a tired hand over the eyes
A.fk(); x=LN['s4']-.55; w=env(t,x,x+1.9,.55,.6); fr=nz(hd(A)*0+qr(A.W[:,A.i['Head']],np.broadcast_to(qr(qc(A.rW[A.i['Head']]),np.array([0,0,1.])),(F,3)))); e_=(A.P[:,A.i['LEye']]+A.P[:,A.i['REye']])/2; sdv=st.side(A); A.reach('R',e_+fr*.085+sdv*-.085+[0,-.085,0],w,sdv*.72+np.array([0,.72,0]),-fr,pole=(-.7,-.8,.2),pw=.7,flat=.5); A.fk()
# the handshake: right hands meet between the two men, two shakes
A.fk();B.fk(); h0=MK['hand']; w=env(t,h0-.25,h0+2.15,.55,.6); mid=pt(.01,1.45,1.15); sh=np.zeros((F,3)); sh[:,1]=.026*np.sin(2*np.pi*(t-h0-.45)*2.1)*env(t,h0+.4,h0+1.75,.25,.4)
xA,xB=np.array([1.,0,0]),np.array([-1.,0,0]); A.reach('R',mid+[-.088,.004,.014]+sh,w,xA+[0,.10,0],np.array([0,.0,-1.]),pole=(-.3,-1,0),pw=.7); B.reach('R',mid+[.088,.004,-.014]+sh,w,xB+[0,.10,0],np.array([0,.0,1.]),pole=(-.3,-1,0),pw=.7)
for X in(A,B): X.curl('R',.42,w*ss((t-h0-.1)/.3),'1234')
# Дана types
N.fk()
for sdn,x,q in(('L',1.09,1),('R',.89,2)): j=np.stack([.022*pn(t,30+q,2.6),.007*np.abs(pn(t,40+q,5)),.010*pn(t,50+q,2)],-1); ty=sum(env(t,a,b,.4,.4) for a,b in typ); N.reach(sdn,pt(x,.885,.995)+j,ty,(-.12 if sdn=='L' else .16,-.10,-1.),(0,-1,.0),pole=(.6 if sdn=='L' else -.6,-1,.4),flat=.25)
TIPS=['Hand']+[f'Finger{i}{j}' for i in range(5) for j in('','1','2')]
def clear(X,boxes,back,rounds=3):   # no finger inside a box (x0,x1,z0,z1,top): the hand goes up or back, whichever is shorter
    for r in range(rounds):
        worst=0
        for sd in 'LR':
            X.fk(); P=X.P[:,[X.i[sd+'_'+n] for n in TIPS if sd+'_'+n in X.i]]; P=X.P[:,[X.i[sd+'_'+n] for n in TIPS]]; tips=[TIPS.index(f'Finger{i}2') for i in range(5)]; mid_=[TIPS.index(f'Finger{i}1') for i in range(5)]; ext=P[:,tips]+(P[:,tips]-P[:,mid_])*.95; P=np.concatenate([P,(P[:,tips]+P[:,mid_])/2,ext],1); U=np.zeros(F); K_=np.zeros(F)
            for x0,x1,z0,z1,top in boxes:
                m=.016; I=(P[...,0]>x0-m)&(P[...,0]<x1+m)&(P[...,2]>z0-m)&(P[...,2]<z1+m)&(P[...,1]<top+m)&(P[...,1]>top-.5); u_=np.where(I,top+m-P[...,1],0).max(1); b_=np.where(I,(P[...,2]-(z0-m)) if back<0 else ((z1+m)-P[...,2]),0).max(1); c=u_<=b_*1.15; U=np.maximum(U,np.where(c,u_,0)); K_=np.maximum(K_,np.where(c,0,b_))
            worst=max(worst,U.max(),K_.max()); q=lambda v:np.convolve(np.pad(np.max(np.lib.stride_tricks.sliding_window_view(np.pad(v,5,'edge'),11),1),7,'edge'),np.hanning(17)[1:-1]/np.hanning(17).sum(),'valid')
            U,K_=q(U)*1.06,q(K_)*1.06; n=np.maximum(U,K_)
            if n.max()>.002: X.reach(sd,X.P[:,X.i[sd+'_Hand']]+np.stack([0*U,U,back*K_],-1),ss(n/.006),pw=0)
        print(X.name,'round',r,'deepest finger',round(float(worst)*100,1),'cm')
        if worst<.004: break
DESK=[(-1.25,.765,-1.105,-.70,1.112),(-.72,-.36,-1.0,-.86,1.215),(.44,.56,-1.0,-.86,1.155),(.68,1.9,-1.28,-.885,.945),(-1.9,-.68,-1.28,-.50,.945)]
clear(A,DESK,-1); clear(B,DESK,-1); clear(N,DESK,1)
def seg(p,a,b): d=b-a; u=np.clip(((p-a)*d).sum(-1)/np.maximum((d*d).sum(-1),1e-9),0,1); return np.linalg.norm(p-a-d*u[:,None],axis=1)
PTS=['Hand','Forearm']+[f'Finger{i}{j}' for i in range(5) for j in('','1','2')]; SEG=[(s_+a,s_+b,r) for s_ in('L_','R_') for a,b,r in(('UpperArm','Forearm',.05),('Forearm','Hand',.04),('Hand','Finger2',.035))]+[('Pelvis','Spine2',.155),('Spine2','Neck',.13),('Neck','Head',.09)]
def apart(X,Y,side,rounds=4):   # a hand of X never goes into Y: it stops before, on its own side
    near=(np.abs(X.X[:,0]-SB[0])<.2)&(np.abs(Y.X[:,0]-SA[0])<.2)&(np.abs(X.X[:,2]+SB[1])<.2)&(np.abs(Y.X[:,2]+SA[1])<.2)&(av>.5)&(bv>.5); near[(t>MK['hand']-.45)&(t<MK['hand']+2.35)]=False
    for r in range(rounds):
        worst=0; Y.fk()
        for sd in 'LR':
            X.fk(); g=np.full(F,9.)
            for q in PTS:
                for a,b,rr in SEG: g=np.minimum(g,seg(X.P[:,X.i[sd+'_'+q]],Y.P[:,Y.i[a]],Y.P[:,Y.i[b]])-rr-(.014 if 'Finger' in q else .035))
            U=np.where(near,np.clip(.022-g,0,.3),0); worst=max(worst,U.max()); U=np.convolve(np.pad(np.max(np.lib.stride_tricks.sliding_window_view(np.pad(U,7,'edge'),15),1),10,'edge'),np.hanning(23)[1:-1]/np.hanning(23).sum(),'valid')*1.08
            if U.max()>.002: X.reach(sd,X.P[:,X.i[sd+'_Hand']]+np.stack([side*U,0*U,0*U],-1),ss(U/.006),pw=0)
        print(X.name,'against',Y.name,'round',r,'deepest',round(float(worst)*100,1),'cm')
        if worst<.006: break
apart(B,A,1); clear(B,DESK,-1,1)
# ---- faces and speech
an=lambda x,**k:{**dict(BrowDown=.95*x,NoseSneer=.45*x,EyeSquint=.3*x,MouthFrown=.4*x),**k}; wo=lambda x,**k:{**dict(BrowInnerUp=.75*x,MouthFrown=.3*x,BrowDown=.1*x),**k}; sm=lambda x,**k:{**dict(MouthSmile=x,CheekSquint=.5*x),**k}; ti=lambda x,**k:{**dict(EyeSquint=.55*x,BrowInnerUp=.35*x,MouthFrown=.25*x),**k}
def faces(X,mood,extra): K=[]; [K.extend([(at(n) if n in T else LOOP[n][0],m),((en(n) if n in T else LOOP[n][1])-.05,m)]) for n,m in mood.items()]; K+=extra; X.face(sorted(K,key=lambda q:q[0]))
am=dict(s0=an(.4,BrowInnerUp=.3),w1=ti(.8,BrowDown=.3),r1a=ti(.6),r1b=an(.6),r1c=an(.85),p2=an(.6),w2=an(.6),r2a=an(.3,EyeSquint=.3),r2b=an(.75,BrowInnerUp=.2),r2c=an(.7),p3=an(.4),w3={},p4={},w4={},p5=an(.7),w5=an(.65),r5a=ti(.6,BrowDown=.2),r5b=an(.6),r5c=an(.85),p6=an(.35,BrowInnerUp=.2),w6=ti(.8),r6a=dict(BrowInnerUp=.35,MouthSmile=.12),r6b=wo(.9),r6c=an(.85),eg=dict(BrowInnerUp=.3,MouthSmile=.1),em=ti(.9),eb=an(.9),askhat_listen0=ti(.7),askhat_listen1=an(.55),askhat_talk0=ti(.6,BrowDown=.2),askhat_talk1=an(.65),askhat_think=ti(.8),askhat_off={})
faces(A,am,[(LN['s1'],an(.55)),(LN['s3'],an(.7)),(LN['s4']-.2,ti(1.)),(LN['e2']-.1,sm(.45,BrowInnerUp=.25)),(MK['hand']+.6,sm(.55)),(MK['eg_go']+1.2,sm(.25))])
bm=dict(s0={},p3=sm(.55),w3=sm(.22,BrowOuterUp=.2),r3a=sm(.12,BrowInnerUp=.35),r3b=an(.25,BrowOuterUp=.3),r3c=an(.35,MouthSmile=.15),p4=dict(BrowInnerUp=.4,BrowOuterUp=.3),w4=dict(BrowInnerUp=.25,MouthSmile=.06),r4a=wo(.5,MouthSmile=.15),r4b=an(.3,BrowInnerUp=.35),r4c=an(.75),p5=dict(BrowOuterUp=.35,EyeWide=.1),w5=an(.45),r5a=wo(.5),r5b=an(.7),r5c=an(.3,BrowInnerUp=.3),p6=dict(BrowInnerUp=.35),w6=dict(BrowInnerUp=.4),r6a=sm(.75,BrowOuterUp=.3),r6b=wo(.5),r6c=wo(.4),eg=wo(.7,MouthSmile=.15),em=wo(.7),eb=an(.85),nurlan_listen0=sm(.2,BrowOuterUp=.15),nurlan_listen1=dict(BrowInnerUp=.3),nurlan_talk0=sm(.25),nurlan_talk1=sm(.4,BrowOuterUp=.2),nurlan_think=dict(BrowInnerUp=.4,MouthPress=.15),nurlan_off={})
faces(B,bm,[(LN['n1'],sm(.7,BrowOuterUp=.25)),(LN['n2'],dict(BrowInnerUp=.35,BrowOuterUp=.3)),(LN['n3'],sm(.35,BrowInnerUp=.3)),(LN['n5'],dict(BrowOuterUp=.6,BrowInnerUp=.4,EyeWide=.3)),(LN['s9']+.8,wo(.4)),(LN['n6']-.1,an(.35,BrowInnerUp=.3)),(LN['e1']+1.6,wo(.8,MouthSmile=.1)),(LN['e2']+1.2,sm(.6,BrowInnerUp=.2)),(MK['eg_go']+1.2,sm(.5))])
faces(N,{n:(dict(BrowInnerUp=.35,MouthFrown=.08) if n not in('s0','eg') else sm(.2)) for n in T}|{'dana_idle':dict(BrowInnerUp=.25),'dana_listen0':dict(BrowInnerUp=.3),'dana_talk0':dict(BrowInnerUp=.25,MouthSmile=.12)},[(LN['d1'],sm(.25)),(LN['s1']+.2,dict(BrowInnerUp=.55,MouthFrown=.1)),(LN['d3']-.2,sm(.4,BrowOuterUp=.2)),(LN['e2'],sm(.4)),(LN['e6']-.2,wo(.8,EyeWide=.35))])
for X,n,bk_ in((A,'askhat',11),(B,'nurlan',23),(N,'dana',5)):
    K=said(n); lo=loud(K); X.speak(letters(K),lo,1.); j=X.mi['AK_25_JawOpen']; X.m[:,j]=np.maximum(X.m[:,j],np.convolve(lo,np.ones(3)/3,'same')*.12*(1-.9*getattr(X,'close',0))); X.blink(bk_)
def away(X,v,hide): y=-X.X[:,2]; v[hide(X.X[:,0],y)]=0; return v
A.vis=away(A,av,lambda x,y:(x<-7.2)&(y>5.15)); B.vis=bv; N.vis=dv
for n in('askhat_off',): A.vis[(t>=LOOP[n][0])&(t<LOOP[n][1])]=0
B.vis[(t>=LOOP['nurlan_off'][0])&(t<LOOP['nurlan_off'][1])]=0
for X in(A,B,N): X.save(OUT+X.name+'.act')
json.dump(dict(scenes=T,loops=LOOP,lines={k:[LN[k],WHO[k]] for k in LN},marks={**MK,'lift_open':MK['ding']+.35,'lift_close':MK['bgo']+2.4,'dana_gone':de,'dana_back':db},dur=DUR),open(OUT+'time.json','w'),default=float); print('ok',F,'frames |',{k:round(v[1]-v[0],1) for k,v in T.items()})
