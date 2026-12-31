# case 2, the performance: Мадина, Гүлнар and Дана on one common time line of named scenes. Every question, reaction and ending is a scene
import sys,json,os; sys.path.insert(0,'/home/user/work/act'); from rig import *; import story_tools as st,soundfile as sf
V=os.environ.get('C2V','/home/user/work/voice/c2/'); OUT=os.environ.get('C2O','/home/user/work/act/c2/'); os.makedirs(OUT,exist_ok=True); AL=json.load(open(V+'al.json')); TK={k:v[1] for k,v in json.load(open(V+'take.json')).items()}; CAM=pt(0,0,1.6)
A_=lambda k:AL[TK[k]]; D=lambda k:A_(k)['ch'][-1][2]
SM,SG,SD=(.28,1.41),(-.58,1.53),(.96,.60); GW=(-2.06,3.12); INN=[(-8.6,3.8),(-6.9,3.75),(-5.3,3.2),(-3.4,2.3),(-1.9,1.92),(-.7,1.58),SM]; DOOR=[SM,(.12,1.95),(-.30,3.1),(-.22,5.2),(0,7.0),(0,8.6),(0,10.2)]; ROOM=lambda s:[s,(s[0]-.65,1.68),(-1.95,1.95),(-3.4,2.3),(-5.3,3.2),(-6.9,3.75),(-8.6,3.8)]; GOIN=[GW,(-2.02,2.32),(-1.30,1.74),SG]; STAFF=[SD,(1.65,.22),(2.45,-.35),(3.3,-.50),(4.15,-.75),(4.25,-1.75)]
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
MW=1.0+ln(INN)/1.62+.35   # Мадина hurries in
S('s0',('d1',.5),('at',MW-.75),('m1',.0),('m2',.45),('m3',.5),('m4',.5))
W=lambda n:S(n,('w',12.),tail=0)
W('w1'); [S(k,(k,.35)) for k in('r1a','r1b','r1c')]
S('p2',('m5',.3),('m6',.5),('m7',.5)); W('w2'); [S(k,(k,.35)) for k in('r2a','r2b','r2c')]
S('p3',('d2',.3),('m','dgo'),('w',.1),('m','ggo'),('w',ln(GOIN)/1.12-.1),('g1',.0),('m8',.35),('g2',.4),('g3',.7)); W('w3'); [S(k,(k,.35)) for k in('r3a','r3b','r3c')]
S('p4',('g4',.4),('m9',.35)); W('w4'); [S(k,(k,.35)) for k in('r4a','r4b','r4c')]
S('p5',('m','dback'),('w',1.5),('d3',.0),('m','put'),('w',.6),('m10',.5)); W('w5'); [S(k,(k,.55)) for k in('r5a','r5b','r5c')]
S('p6',('g5',.4)); W('w6'); S('r6a',('r6a',.35)); S('r6b',('r6b',.35)); S('r6c',('r6c',.35),('m','gquit'),('w',3.2),tail=0)
S('eg',('e1',.5),('e2',.55),('m','eg_go'),('w',4.2),tail=0); S('em',('e3',.4),('m','em_go'),('w',ln(DOOR)/1.3+.3),tail=0); S('eb',('e4',.4),('m','eb_go'),('w',ln(DOOR)/1.42+.3),tail=0)
LOOP={}
def L(who,name,d): LOOP[who+'_'+name]=[cur[0],cur[0]+d]; cur[0]+=d
for n in('listen0','listen1','talk0','talk1','think'): L('madina',n,14 if n!='think' else 8)
for n in('listen0','talk0','talk1','think'): L('gulnar',n,14 if n!='think' else 8)
for n in('idle','listen0','talk0','off'): L('dana',n,14 if n!='off' else 2)
L('gulnar','off',2); L('gulnar','work',12)
DUR=cur[0]+.2; F=int(DUR*FPS); t=np.arange(F)/FPS
at=lambda n:T[n][0]; en=lambda n:T[n][1]
def loud(keys):
    x=np.zeros(F)
    for k in keys:
        y,sr=sf.read(V+TK[k]+'.wav'); r=np.sqrt(np.maximum(np.convolve(y**2,np.ones(800)/800,'same'),0)); i=np.arange(int(LN[k]*FPS)+1,min(F,int((LN[k]+len(y)/sr)*FPS))); x[i]=np.clip(r[np.clip(((i/FPS-LN[k])*sr).astype(int),0,len(r)-1)]/np.percentile(r,95),0,1)
    return x
def letters(keys): return [(A_(k)['text'][i],LN[k]+a,LN[k]+b) for k in keys for i,a,b in A_(k)['ch']]
who=lambda c:[k for k in LN if (k[0]=='d')==(c=='d') and (c=='d' or (k in GK)==(c=='g'))]; GK={k for k in LN if k[0]=='g'}|{'r3a','r3b','r3c','r4c','r6a','r6b','r6c','e2'}
def nods(L): return sum(a*np.sin(np.pi*np.clip((t-t0)/d,0,1))**2*np.cos(2*np.pi*(t-t0)/d*n) if n else a*np.sin(np.pi*np.clip((t-t0)/d,0,1)) for t0,d,a,n in L) if L else np.zeros(F)
def scene_end(x): return min([b for a,b in list(T.values())+list(LOOP.values()) if a<=x+.02<b] or [DUR])
def play(A,x,c,f=0,sp=1.,fade=.6): n=clip(c)[0]['n']; f=min(f,max(0,n-70)); A.play(x,c,f=f,sp=sp,fade=fade,loop=(f,n-4),t1=scene_end(x)-.5/FPS,fo=1e-4)   # a movement ends with its scene, it does not run into the next ones
def put(A,x,pos,face): k=t>=x; A.X[k]=(pos[0],0,-pos[1]); A.yaw[k]=yaw_to(pos,face)
STU=(0,0)
# ---- Мадина
M=Actor('madina','Business_Female_03',DUR); M.place(*INN[0],INN[1]); MF=(.02,.1); TOG=(-.42,.62)
mc=dict(w1='f_idle_nervous_01',w2='f_idle_angry_01',w3='f_idle_angry_02',w4='f_idle_nervous_02',w5='f_idle_breathe_01',w6='f_idle_breathe_02',r1a='f_gestic_talk_sad_01',r1b='f_gestic_talk_angry_01',r1c='f_gestic_talk_femalestressed_01',p2='f_gestic_talk_neutral_02',r2a='f_gestic_talk_neutral_03',r2b='f_gestic_talk_angry_02',r2c='f_gestic_talk_angry_01',p3='f_idle_nervous_03',r3a='f_gestic_listen_angry_01',r3b='f_idle_angry_01',r3c='f_idle_angry_02',p4='f_idle_angry_01',r4a='f_gestic_talk_neutral_04',r4b='f_gestic_talk_femalestressed_01',r4c='f_gestic_listen_angry_01',p5='f_idle_nervous_01',r5a='f_idle_breathe_01',r5b='f_gestic_talk_neutral_05',r5c='f_gestic_talk_angry_02',p6='f_idle_breathe_01',r6a='f_idle_breathe_02',r6b='f_idle_neutral_04',r6c='f_idle_neutral_05',eg='f_gestic_talk_sad_01',em='f_gestic_talk_neutral_02',eb='f_gestic_talk_angry_01')
M.play(0,'f_idle_breathe_01',f=20,loop=(20,160))
for n in T:
    if n!='s0': put(M,at(n),SM,TOG if n in('p4','w4','r4c','r3a','r3b','r3c','w3') else MF); play(M,at(n),mc[n],f=10,fade=.01)
e=M.walk(1.0,INN,v=1.62,name='f_walk_fast_01',cyc=clip('f_walk_fast_01')[0]['n']-1,step=1.5,end_face=MF); print('Мадина at the desk',round(e,2),'first word',round(LN['m1'],2)); play(M,e-.15,'f_gestic_talk_nervous_01',fade=.6); play(M,LN['m3']-.4,'f_idle_breathe_02',f=20); play(M,LN['m4']-.35,'f_gestic_talk_nervous_02',fade=.7)
play(M,LN['m6']-.4,'f_gestic_talk_angry_01',f=10); play(M,LN['m7']-.35,'f_gestic_talk_angry_02',f=5); M.turn(LN['g1']-.5,TOG,.8); play(M,LN['m8']-.4,'f_idle_angry_02',f=5,fade=.4); M.turn(LN['g3']-.2,(-.2,.5),.8); play(M,LN['m9']-.4,'f_gestic_talk_angry_02',f=30); M.turn(LN['m9']-.3,MF,.7); M.turn(at('p5')+.9,(.75,.75),.8); play(M,LN['m10']-.7,'f_idle_touch_face_01',f=10,fade=.7); M.turn(LN['m10']+1.,MF,.8)
M.turn(at('p6')+.3,TOG,.9); [M.yaw.__setitem__((t>=at(n))&(t<en(n)),yaw_to(SM,TOG)) for n in('w6','r6a','r6b','r6c')]; M.yaw[(t>=at('eg'))&(t<MK['eg_go'])]=yaw_to(SM,(-.62,1.0)); vis=np.ones(F); vis[t<1.]=1
eg=M.walk(MK['eg_go']+1.2,[SM,(.05,1.80),(-.45,2.10),(-.95,2.05),(-1.45,1.88),(-1.95,1.95),(-3.4,2.3),(-5.3,3.2),(-6.9,3.75),(-8.6,3.8)],v=1.15,name='f_walk_neutral_01',cyc=36,step=1.21); k=t>=at('em'); M.X[k]=(SM[0],0,-SM[1]); M.yaw[k]=yaw_to(SM,MF); play(M,at('em'),mc['em'],fade=.01); M.walk(MK['em_go']+.1,DOOR,v=1.3,name='f_walk_neutral_02',cyc=clip('f_walk_neutral_02')[0]['n']-1,step=1.21)
k=t>=at('eb'); M.X[k]=(SM[0],0,-SM[1]); M.yaw[k]=yaw_to(SM,MF); play(M,at('eb'),mc['eb'],f=20,fade=.01); M.walk(MK['eb_go'],DOOR,v=1.42,name='f_walk_fast_01',cyc=clip('f_walk_fast_01')[0]['n']-1,step=1.5)
for n,c,f in(('listen0','f_gestic_listen_neutral_02',0),('listen1','f_gestic_listen_angry_01',10),('talk0','f_gestic_talk_neutral_01',0),('talk1','f_gestic_talk_angry_01',0),('think','f_idle_breathe_02',10)): x=LOOP['madina_'+n][0]; put(M,x,SM,MF); play(M,x,c,f=f,fade=.01)
# ---- Гүлнар
G=Actor('gulnar','Gulnar',DUR); G.place(*GW,(-3.1,3.12)); GF=(-.03,.15); TOM=(.35,.95); play(G,0,'f_work_mid',f=0)
gc=dict(w3='f_idle_nervous_02',r3a='f_gestic_talk_neutral_02',r3b='f_gestic_talk_sad_01',r3c='f_gestic_talk_sad_01',p4='f_gestic_talk_neutral_03',w4='f_idle_nervous_01',r4a='f_idle_neutral_02',r4b='f_idle_nervous_03',r4c='f_gestic_talk_femalestressed_01',p5='f_idle_nervous_02',w5='f_idle_neutral_03',r5a='f_idle_neutral_04',r5b='f_idle_neutral_03',r5c='f_idle_neutral_02',p6='f_gestic_talk_sad_01',w6='f_idle_nervous_01',r6a='f_gestic_talk_relaxed_01',r6b='f_idle_neutral_05',r6c='f_gestic_talk_sad_01',eg='f_gestic_listen_neutral_02',em='f_idle_neutral_03',eb='f_idle_nervous_02')
for i,n in enumerate(T):
    if n in gc: put(G,at(n),SG,GF); play(G,at(n),gc[n],f=8,fade=.01)
    elif n!='s0': put(G,at(n),GW,(-3.1,3.12)); play(G,at(n),'f_work_mid',f=40*(i%5),fade=.01)
g=MK['ggo']; G.turn(g-.9,(-1.2,2.),.9); play(G,g-1.,'f_idle_breathe_02',f=10,fade=.6); ga=G.walk(g,GOIN,v=1.12,name='f_walk_neutral_03',cyc=clip('f_walk_neutral_03')[0]['n']-1,step=1.21,end_face=GF); print('Гүлнар at the desk',round(ga,2),'first word',round(LN['g1'],2)); play(G,ga-.1,'f_idle_breathe_02',f=20,fade=.6); play(G,LN['g2']-.4,'f_gestic_talk_nervous_01',f=0); G.turn(LN['m8']-.1,TOM,.7); G.turn(LN['g3']-.4,GF,.7); play(G,LN['g3']-.4,'f_gestic_talk_sad_01',f=30)
k=t>=at('w3'); put(G,at('w3'),SG,GF); G.yaw[(t>=at('w3'))&(t<en('w3'))]=yaw_to(SG,GF)
for n in list(gc)[list(gc).index('r3a'):]: G.X[t>=at(n)]=(SG[0],0,-SG[1]); G.yaw[t>=at(n)]=yaw_to(SG,GF)
G.turn(LN['m9'],TOM,.8); G.turn(LN['e1']-.2,(.15,1.05),.8); G.walk(MK['gquit'],ROOM(SG),v=1.0,name='f_walk_slow_01',cyc=clip('f_walk_slow_01')[0]['n']-1,step=1.05); k=t>=at('eg'); G.X[k]=(SG[0],0,-SG[1]); G.yaw[k]=yaw_to(SG,(.0,.6)); play(G,at('eg'),gc['eg'],f=8,fade=.01); play(G,LN['e2']-.4,'f_gestic_talk_relaxed_01',f=10)
for n in('em','eb'): put(G,at(n),SG,GF); play(G,at(n),gc[n],f=8,fade=.01)
for n,c,f in(('listen0','f_gestic_listen_neutral_01',0),('talk0','f_gestic_talk_neutral_02',0),('talk1','f_gestic_talk_sad_01',0),('think','f_idle_nervous_01',10),('off','f_idle_breathe_01',0)): x=LOOP['gulnar_'+n][0]; put(G,x,SG,GF); play(G,x,c,f=f,fade=.01)
x=LOOP['gulnar_work'][0]; put(G,x,GW,(-3.1,3.12)); play(G,x,'f_work_mid',f=100,fade=.01); gv=np.ones(F); gv[(t>=LOOP['gulnar_off'][0])&(t<LOOP['gulnar_off'][1])]=0
# ---- Дана
N=Actor('dana','Business_Female_04',DUR); KEY=(1.02,1.25); N.place(*SD,KEY); N.play(0,'f_idle_breathe_01',f=20,loop=(20,77)); typ=[(.0,.35),(LN['d1']+D('d1')+.6,LN['m1']-.3),(LN['m2']+.6,LN['m3']+.4)]; N.turn(LN['d1']-.35,(.35,.55),.7); play(N,LN['d1']-.35,'f_gestic_talk_relaxed_01',f=10); N.turn(LN['d1']+D('d1')+.3,KEY,.8); play(N,LN['d1']+D('d1')+.2,'f_idle_breathe_01',f=30); N.turn(LN['m1']-.1,(.4,1.25),.8); N.turn(LN['m2']+.3,KEY,.7); N.turn(LN['m3']+.4,(.4,1.25),.8)
HERE=[n for n in T if n in('s0','w1','r1a','r1b','r1c','p2','w2','r2a','r2b','r2c','p3','w5','r5a','r5b','r5c','p6','w6','r6a','r6b','r6c','eg','em','eb','p5')]; dv=np.ones(F)
for i,n in enumerate(T):
    if n=='s0': continue
    if n in HERE: put(N,at(n),SD,(.42,1.2) if n!='p3' else (.3,.9)); play(N,at(n),['f_idle_breathe_01','f_idle_neutral_01','f_gestic_listen_neutral_01'][i%3],f=15,fade=.01)
    else: dv[(t>=at(n))&(t<en(n))]=0
play(N,LN['d2']-.3,'f_gestic_talk_neutral_02',f=10,fade=.5); N.turn(MK['dgo']-.3,(2.2,.1),.8); de=N.walk(MK['dgo'],STAFF,v=1.2,name='f_walk_neutral_01',cyc=36,step=1.21); dv[(t>=de-.15)&(t<at('p5'))]=0
k=t>=at('p5'); N.X[k]=(4.25,0,1.75); db=N.walk(at('p5'),STAFF[::-1],v=1.38,name='f_walk_neutral_02',cyc=clip('f_walk_neutral_02')[0]['n']-1,step=1.21,end_face=(.42,1.05)); print('Дана back',round(db,2),'says',round(LN['d3'],2),'puts the ring',round(MK['put'],2)); MK['put']=max(MK['put'],db+.55); play(N,db-.1,'f_idle_breathe_01',f=30,fade=.6)
k=t>=en('p5'); 
for n in HERE[HERE.index('w5'):]: N.X[t>=at(n)]=(SD[0],0,-SD[1]); N.yaw[t>=at(n)]=yaw_to(SD,(.42,1.2))
for n,c,f in(('idle','f_idle_neutral_01',0),('listen0','f_gestic_listen_neutral_01',0),('talk0','f_gestic_talk_neutral_01',0),('off','f_idle_breathe_01',0)): x=LOOP['dana_'+n][0]; put(N,x,SD,(.2,.7) if n!='idle' else (.42,1.2)); play(N,x,c,f=f,fade=.01); dv[(t>=x)&(t<LOOP['dana_'+n][1])]=n!='off'
# ---- eyes: everybody looks at the one who speaks
for A in(M,G,N): A.fk()
hd=lambda A:A.P[:,A.i['Head']]+[0,.05,0]; HM,HG,HN=hd(M),hd(G),hd(N); CA=np.repeat(CAM[None],F,0); fix=lambda *p:np.repeat(pt(*p)[None],F,0)
def look(K,first):
    o=first.copy()
    for k in sorted(K,key=lambda q:q[0]): z=sm5((t-k[0])/(k[2] if len(k)>2 else .36))[:,None]; o=o*(1-z)+k[1]*z
    return o
def others(K,me):   # turns to each speaker a moment after the first word
    for k in LN:
        w='d' if k[0]=='d' else 'g' if k in GK else 'm'
        if w!=me: K.append((LN[k]+.22,dict(d=HN,g=HG,m=HM)[w]))
    return K
snap=lambda n,x:(at(n),x,.02); RING=fix(.33,.97,1.11); down=lambda s:fix(s[0]*.8,.75,.95)
mk=[(.8,fix(-3.4,2.3,1.5)),(1.0+ln(INN)/1.62-1.6,CA)]+[snap(n,HG if n in('w6','r6a','r6b','r6c','p6','r3a','r3b','r3c','r4c') else CA) for n in T if n!='s0']; others(mk,'m')
mk+=[(LN['m2']-.1,CA),(LN['m3']+.6,down(SM)),(LN['m3']+1.7,CA),(LN['m4']+1.,fix(-2,2.5,1.5)),(LN['m4']+1.8,CA),(LN['m5']-.1,CA),(LN['m6']+1.4,HG),(LN['m6']+2.5,CA),(LN['m8']-.35,HG,.25),(LN['g2']+D('g2')+.1,CA),(LN['g3']+.3,HG),(LN['m9']-.2,CA),(LN['m10']-.9,RING),(LN['m10']+.9,down(SM)),(LN['m10']+2.,CA),(at('w1')+5,down(SM)),(at('w1')+6.4,CA),(at('w2')+5,HG),(at('w2')+6.5,CA),(at('w3')+2,HG),(at('w3')+4,CA),(at('w3')+8,HG),(at('w3')+10,CA),(at('w4')+4,HG),(at('w4')+6,CA),(at('w5')+3,RING),(at('w5')+5.5,CA),(LN['r1a']+1.2,down(SM)),(LN['r1a']+2.4,CA),(LN['r5a']-.45,RING),(LN['r5a']+.6,CA),(LN['r5a']+1.7,down(SM)),(LN['r5b']-.45,RING),(LN['r5b']+.5,CA),(LN['r5c']-.45,RING),(LN['r5c']+.1,CA),(LN['r2b']+1.,HG),(LN['r2b']+2.2,CA),(LN['e1']-.3,HG),(LN['e2']+1.,HG),(MK['eg_go']+.3,CA),(MK['eg_go']+1.1,fix(-3,2.2,1.5)),(LN['e3']-.1,CA),(MK['em_go']-.1,fix(-.2,5,1.5)),(LN['e4']-.1,CA),(MK['eb_go']-.1,fix(-.2,5,1.5))]
mk+=[(x[0],CA,.02) for n,x in LOOP.items() if n.startswith('madina')]+[(LOOP['madina_think'][0]+1.2,down(SM)),(LOOP['madina_think'][0]+5,CA),(LOOP['madina_listen1'][0]+7,HN*0+fix(.9,.6,1.5)),(LOOP['madina_listen1'][0]+8.4,CA)]
gk=[snap(n,(CA if n in gc else fix(-3.0,3.12,1.35))) for n in T if n!='s0']; others(gk,'g'); gk=[k for k in gk if not(k[0]<MK['ggo']-1.2 and k[1] is not None and k[2:]!=(.02,) and k[0]>1)]; gk+=[(1.0+ln(INN)/1.62*.55,HM),(1.0+ln(INN)/1.62*.95,fix(-3.0,3.12,1.35)),(LN['m6']+.7,HM),(LN['m6']+2.6,fix(-3.0,3.12,1.2)),(LN['m7']+.3,HM),(MK['ggo']-1.,HM),(LN['g1']-.2,CA),(LN['m8']+.15,HM,.25),(LN['g2']+1.,HM),(LN['g2']+2.6,CA),(LN['g3']-.1,CA),(LN['g4']-.1,CA),(LN['g4']+1.9,HM),(LN['g4']+3.,CA),(at('w3')+6,down(SG)),(at('w3')+7.5,CA),(at('w4')+3,HM),(at('w4')+5,down(SG)),(at('w4')+7,CA),(at('w5')+2,HM),(at('w5')+8,CA),(at('w6')+5,down(SG)),(at('w6')+6.8,CA),(LN['r3b']+1.1,down(SG)),(LN['r3b']+2.3,CA),(LN['r3c']+.4,CA),(LN['r4c']+.0,CA),(LN['g5']-.1,CA),(LN['g5']+1.6,HM),(LN['g5']+2.6,CA),(LN['r6b']+.6,down(SG)),(LN['r6c']+1.5,down(SG)),(MK['gquit'],fix(-3,2.0,1.1)),(LN['e1']+.2,HM),(LN['e2']-.1,HM),(LN['e2']+D('e2')+.2,CA)]+[(x[0],CA if 'work' not in n else fix(-3.0,3.12,1.35),.02) for n,x in LOOP.items() if n.startswith('gulnar')]+[(LOOP['gulnar_think'][0]+1.,down(SG)),(LOOP['gulnar_think'][0]+5,CA),(LOOP['gulnar_talk1'][0]+6,down(SG)),(LOOP['gulnar_talk1'][0]+7.5,CA)]
scr=fix(1.12,1.06,1.18); nk=[snap(n,HM) for n in T if n!='s0']; others(nk,'d'); nk+=[(LN['d1']-.4,CA),(LN['d1']+D('d1')+.3,scr),(LN['m1']-.35,HM),(LN['m2']+.7,scr),(LN['m3']+.5,HM),(LN['d2']-.2,HM),(LN['d2']+1.2,CA),(MK['dgo']-.1,fix(2.8,-.2,1.5)),(at('p5')+.05,fix(2.,.1,1.5),.05),(at('p5')+.7,CA),(LN['d3']+1.1,HM),(MK['put']-.55,RING),(MK['put']+.5,HM)]+[(x[0],CA if 'idle' not in n else scr,.02) for n,x in LOOP.items() if n.startswith('dana')]+[(LOOP['dana_idle'][0]+5,HM*0+fix(.28,1.33,1.55)),(LOOP['dana_idle'][0]+9,scr)]
walkw=lambda L_:1-sum(.75*env(t,a,b,.7,.7) for a,b in L_)
M.lean(.012*np.sin(2*np.pi*t/3.3)+.10*env(t,LN['m3']+.3,LN['m3']+2.4,.6,.7)+.13*env(t,LN['e1']+.2,LN['e1']+2.6,.6,.8)+.07*env(t,LN['r5a']+1.4,LN['r5a']+D('r5a')+.3,.5,.6)+.06*env(t,LN['m8']-.2,LN['m8']+D('m8')+.3,.3,.5))
M.aim(look(mk,CA),walkw([(MK['eg_go']+1.6,en('eg')+.1),(MK['em_go']+.4,en('em')+.1),(MK['eb_go']+.3,en('eb')+.1)]),pitoff=nods([(LN['m2'],.8,.09,0),(LN['m7']+.2,.9,.10,1),(LN['r2a']+.1,.8,.10,0),(LN['r4a']+.1,.9,.11,0),(LN['r5b']+.0,.9,.12,0),(LN['e3']+.1,.8,.10,0),(LN['m9']+.1,.9,.09,1),(LN['r1b']+.05,.8,.10,0)]),leak=.15)
G.lean(.010*np.sin(2*np.pi*t/3.8)+.05*env(t,at('w3'),en('w3'),1,1)+.07*env(t,LN['r6c'],MK['gquit']+3,1,1)); G.aim(look(gk,fix(-3.0,3.12,1.35)),walkw([(MK['gquit']+.4,en('r6c')+.1)]),pitoff=nods([(LN['g1']+.1,.9,.13,0),(LN['g4']+.1,.8,.09,0),(LN['r3a']+.1,.9,.12,0),(LN['r6a']+.1,1.,.13,0),(LN['r6b']+.1,.9,.12,0),(LN['e2']+.1,1.,.11,0)]),roll=nods([(LN['g3']+.2,1.6,.07,0)]),leak=.17)
N.lean(.10*sum(env(t,a,b,.4,.4) for a,b in typ)+.09*env(t,MK['put']-.5,MK['put']+.5,.4,.5)); N.aim(look(nk,scr),walkw([(MK['dgo']+.3,de+.2)]),pitoff=nods([(LN['d1']+.1,.8,.09,0),(LN['d3']+.1,.8,.12,0),(LN['d2']+.1,.8,.10,0)]),leak=.2)
# ---- hands
M.fk(); fr,sd=st.front(M),st.side(M)
def point(A,x,d,target):   # the right hand points at somebody
    A.fk(); s=A.P[:,A.i['R_UpperArm']]; v=nz(target-s-[0,.25,0]); w=env(t,x,x+d,.28,.45); A.reach('R',s+v*.44+[0,-.03,0],w,v,(0,-1,0),pole=(-.6,-.8,0),pw=.6); A.curl('R',.8,w,'234'); A.fk()
point(M,LN['m8']+.15,1.5,HG); point(M,LN['m6']+1.55,1.2,HG)
def chest(A,x,d,hand='R'): A.fk(); s=st.side(A)*(-.03 if hand=='R' else .03); w=env(t,x,x+d,.5,.6); A.reach(hand,A.P[:,A.i['Spine2']]+st.front(A)*.155+s+[0,-.02,0],w,st.side(A)*(1 if hand=='R' else -1)+[0,.35,0],-st.front(A),pole=(-.5 if hand=='R' else .5,-1,0),pw=.6,flat=.5); A.fk()
chest(M,LN['m3']+.5,2.3); chest(M,LN['e1']+.1,3.); 0; chest(G,LN['g2']+.3,2.6); chest(G,LN['r6a']+.2,2.2); chest(G,LN['g5']+.4,2.)
# hands folded in front: Гүлнар waits like this
G.fk(); fold=np.maximum.reduce([env(t,at(n)-.5,en(n)+.5,.02,.02) for n in('w3','w4','w5','w6','r4a','r4b','r5a','r5b','r5c','em','eb','p5')]+[env(t,LN['g1']-.3,LN['g2']-.3,.5,.5),env(t,at('r6b')-.5,en('r6b')+.5,.02,.02),env(t,LOOP['gulnar_listen0'][0]-.5,LOOP['gulnar_listen0'][1]+.5,.02,.02),env(t,LOOP['gulnar_think'][0]-.5,LOOP['gulnar_think'][1]+.5,.02,.02),env(t,LN['e1']-.4,LN['e2']-.4,.5,.5)]); hip=G.P[:,G.i['Spine']]
fold=np.where((t>=at('p4'))&(t<LN['g4']+D('g4')),0,fold)
for h,s in(('R',-1),('L',1)): G.reach(h,hip+st.front(G)*(.205 if h=='R' else .225)+st.side(G)*(.055*s)+[0,-.02 if h=='R' else .0,0],fold,-s*st.side(G)*.9+[0,-.42,0]+st.front(G)*.12,-st.front(G)*.75+[0,-.2,0],pole=(.7*s,-.75,-.2),pw=.75,flat=.35); G.curl(h,.35,fold,'1234')
# the ring: Дана brings it on a small dark pad and puts it on the counter, Мадина takes it
N.fk(); pr,fN,sN=MK['put'],st.front(N),st.side(N); carry=N.P[:,N.i['Spine2']]+fN*.30+sN*-.08+[0,-.13,0]; rest=pt(.33,.97,1.110); goR=sm5((t-(pr-.75))/.75)[:,None]; back=sm5((t-pr-.15)/.6)[:,None]; w=env(t,at('p5')+.05,pr+.85,.05,.6)
hand=carry*(1-goR)+(rest+[.045,.055,-.06])*goR; N.reach('R',hand,w,(fN*(1-goR)+np.array([-.75,-.12,-.55])*goR),np.array([0,1.,0])*(1-goR)+np.array([0,-1.,0])*goR*1.0,pole=(-.6,-1,0),pw=.6); N.curl('R',.18,w,'1234')
for sdn,x,q in(('L',1.09,1),('R',.89,2)):
    j=np.stack([.022*pn(t,30+q,2.6),.007*np.abs(pn(t,40+q,5)),.010*pn(t,50+q,2)],-1); ty=sum(env(t,a,b,.4,.4) for a,b in typ); N.reach(sdn,pt(x,.885,.995)+j,ty,(-.12 if sdn=='L' else .16,-.10,-1.),(0,-1,.0),pole=(.6 if sdn=='L' else -.6,-1,.4),flat=.25)
M.fk(); take={}
for n in('r5a','r5b','r5c'):
    x=LN[n]-.25; take[n]=x; hold=n=='r5a'; w=env(t,x-.6,en(n)+.3 if hold else x+.75,.5,.3 if hold else .6)*(t<en(n)); tg=rest+np.array([-.02,.075,-.085]); up=M.P[:,M.i['Spine2']]+st.front(M)*.24+st.side(M)*.06+[0,-.06,0]; b=sm5((t-x-.08)/.6)[:,None]; M.reach('L',tg*(1-b)+up*b,w,np.array([.15,-.55,.8]),np.array([0,-.9,-.3]),pole=(.7,-.7,0),pw=.6); M.curl('L',.62,w,'1234')
# after a kind answer the ring stays at her heart, the other hand over it
M.fk(); x=LN['r5a']+.75; w=env(t,x,en('r5a')+.3,.7,.3)*(t<en('r5a')); c=M.P[:,M.i['L_Hand']]; M.reach('R',c+st.front(M)*.085+st.side(M)*-.05+[0,.005,0],w,st.side(M)*.9+[0,.42,0]+st.front(M)*.10,-st.front(M),pole=(-.5,-1,.35),pw=.6,flat=.5); M.fk()
TIPS=['Hand']+[f'Finger{i}{j}' for i in range(5) for j in('','1','2')]
def clear(A,boxes,back,rounds=3):   # no finger inside a box (x0,x1,z0,z1,top): the hand goes up or back, whichever is shorter
    for r in range(rounds):
        worst=0
        for sd in 'LR':
            A.fk(); P=A.P[:,[A.i[sd+'_'+n] for n in TIPS]]; a=P[:,[A.i[sd+'_'+n] for n in[]]] if 0 else P; tips=[TIPS.index(f'Finger{i}2') for i in range(5)]; mid=[TIPS.index(f'Finger{i}1') for i in range(5)]; ext=P[:,tips]+(P[:,tips]-P[:,mid])*.95; P=np.concatenate([P,(P[:,tips]+P[:,mid])/2,ext],1); U=np.zeros(F); K_=np.zeros(F)
            for x0,x1,z0,z1,top in boxes:
                m=.016; I=(P[...,0]>x0-m)&(P[...,0]<x1+m)&(P[...,2]>z0-m)&(P[...,2]<z1+m)&(P[...,1]<top+m)&(P[...,1]>top-.5); up=np.where(I,top+m-P[...,1],0).max(1); bk=np.where(I,(P[...,2]-(z0-m)) if back<0 else ((z1+m)-P[...,2]),0).max(1); c=up<=bk*1.15; U=np.maximum(U,np.where(c,up,0)); K_=np.maximum(K_,np.where(c,0,bk))
            worst=max(worst,U.max(),K_.max()); q=lambda v:np.convolve(np.pad(np.max(np.lib.stride_tricks.sliding_window_view(np.pad(v,5,'edge'),11),1),7,'edge'),np.hanning(17)[1:-1]/np.hanning(17).sum(),'valid')
            U,K_=q(U)*1.06,q(K_)*1.06; n=np.maximum(U,K_)
            if n.max()>.002: A.reach(sd,A.P[:,A.i[sd+'_Hand']]+np.stack([0*U,U,back*K_],-1),ss(n/.006),pw=0)
        print(A.name,'round',r,'deepest finger',round(float(worst)*100,1),'cm')
        if worst<.004: break
DESK=[(-1.25,.765,-1.105,-.70,1.112),(-.72,-.36,-1.0,-.86,1.215),(.44,.56,-1.0,-.86,1.155),(.68,1.9,-1.28,-.885,.945),(-1.9,-.68,-1.28,-.50,.945)]
clear(M,DESK,-1); clear(G,DESK,-1); clear(N,DESK,1); clear(G,[(-3.3,-2.68,-3.75,-2.93,2.2)],0) if 0 else None
# ---- faces and speech
an=lambda x,**k:{**dict(BrowDown=.95*x,NoseSneer=.45*x,EyeSquint=.3*x,MouthFrown=.4*x),**k}; wo=lambda x,**k:{**dict(BrowInnerUp=.75*x,MouthFrown=.3*x,BrowDown=.1*x),**k}; sm=lambda x,**k:{**dict(MouthSmile=x,CheekSquint=.5*x),**k}
def faces(A,mood,extra): K=[]; [K.extend([(at(n) if n in T else LOOP[n][0],m),((en(n) if n in T else LOOP[n][1])-.05,m)]) for n,m in mood.items()]; K+=extra; A.face(sorted(K,key=lambda q:q[0]))
mm=dict(s0=wo(.8),w1=wo(.8),r1a=wo(.95),r1b=an(.5,BrowInnerUp=.3),r1c=an(.65,BrowInnerUp=.3),p2=wo(.6,BrowDown=.3),w2=an(.6),r2a=an(.2,BrowInnerUp=.35),r2b=an(.75),r2c=an(.55),p3=an(.6),w3=an(.7),r3a=an(.55),r3b=an(.6),r3c=an(.4),p4=an(.7),w4=an(.6,BrowInnerUp=.2),r4a=an(.1,BrowInnerUp=.4),r4b=an(.7,BrowInnerUp=.3),r4c=an(.3,BrowInnerUp=.4),p5=wo(.6),w5=wo(.8,MouthPress=.2),r5a=wo(.8,MouthSmile=.18),r5b=wo(.5),r5c=an(.85),p6=wo(.7),w6=wo(.8),r6a=wo(.6,MouthSmile=.12),r6b=wo(.6),r6c=wo(.9),eg=wo(.9),em=wo(.3),eb=an(.8),madina_listen0=wo(.6),madina_listen1=an(.6),madina_talk0=wo(.6),madina_talk1=an(.65),madina_think=wo(.7))
faces(M,mm,[(LN['m6']+.4,an(.6)),(LN['m7'],an(.75)),(LN['m8']-.3,an(.85)),(LN['d3']+.5,dict(BrowInnerUp=.7,BrowOuterUp=.5,EyeWide=.35)),(LN['m10']+1.4,wo(.9,MouthPress=.15)),(LN['e2']+1.2,wo(.5,MouthSmile=.35,CheekSquint=.2)),(MK['eg_go']+.8,sm(.4,BrowInnerUp=.35))])
gm=dict(s0=dict(MouthSmile=.08),w1=dict(BrowInnerUp=.1),r1a={},r1b={},r1c={},p2=dict(BrowInnerUp=.2),w2=wo(.5),r2a=wo(.5),r2b=wo(.6),r2c=wo(.7),p3=wo(.55),w3=wo(.95),r3a=wo(.5,MouthSmile=.15),r3b=wo(.95),r3c=wo(1.1),p4=wo(.7),w4=wo(.95),r4a=wo(.6),r4b=wo(.8),r4c=wo(1.,BrowDown=.35),p5=wo(.8),w5=wo(.5,MouthSmile=.1),r5a=wo(.5,MouthSmile=.12),r5b=wo(.6),r5c=wo(.7),p6=wo(1.),w6=wo(.9),r6a=sm(.45,BrowInnerUp=.4),r6b=wo(.7,MouthPress=.2),r6c=wo(1.1),eg=wo(.4,MouthSmile=.2),em=wo(.6,MouthPress=.15),eb=wo(.8),gulnar_listen0=wo(.7),gulnar_talk0=wo(.6),gulnar_talk1=wo(1.),gulnar_think=wo(.8),gulnar_work=dict(MouthSmile=.08))
faces(G,gm,[(LN['m8']+.5,wo(1.1,EyeWide=.3)),(LN['d3']+.7,dict(BrowInnerUp=.7,EyeWide=.25,MouthSmile=.15)),(LN['m10']+1.5,wo(.6,MouthSmile=.2)),(LN['e2'],sm(.55,BrowInnerUp=.35)),(MK['eg_go']+1,sm(.5))])
faces(N,{n:(dict(BrowInnerUp=.35,MouthFrown=.08) if n not in('s0','eg') else sm(.2)) for n in T}|{'dana_idle':dict(BrowInnerUp=.25),'dana_listen0':dict(BrowInnerUp=.3),'dana_talk0':dict(BrowInnerUp=.25,MouthSmile=.12)},[(LN['d1'],sm(.4)),(LN['m1']+.2,dict(BrowInnerUp=.5)),(LN['d3']-.2,sm(.45,BrowOuterUp=.2)),(MK['put']+.8,sm(.2))])
for A,c,bk in((M,'m',11),(G,'g',23),(N,'d',5)):
    K=who(c); lo=loud(K); A.speak(letters(K),lo,1.); j=A.mi['AK_25_JawOpen']; A.m[:,j]=np.maximum(A.m[:,j],np.convolve(lo,np.ones(3)/3,'same')*.12*(1-.9*getattr(A,'close',0))); A.blink(bk)
y=-M.X[:,2]; vis[(y>9.7)|(M.X[:,0]<-8.05)]=0; gv[G.X[:,0]<-8.05]=0; M.vis,G.vis,N.vis=vis,gv,dv
for A in(M,G,N): A.save(OUT+A.name+'.act')
# ---- props: 8 numbers a frame (place, turn, visible), on the common time line
N.fk(); H=N.i['R_Hand']; lf,lp=N.hand_axes('R'); hc=N.P[:,H]+qr(N.W[:,H],np.broadcast_to(lf*.115+lp*.022,(F,3))); q0=np.repeat(qa((0,1,0),.25).reshape(1,4),F,0); on=(t>=at('p5'))[:,None]; pad=np.where((t<pr)[:,None],hc*(1-goR)+rest*goR,rest); pv=((t>=at('p5')+.2)&(t<at('p5')+1e3)); pv=(t>=at('p5')+.05)*1.; np.concatenate([pad,q0,pv[:,None]],1).astype('<f4').tofile(OUT+'pad.prop')
M.fk(); H=M.i['L_Hand']; lf,lp=M.hand_axes('L'); mh=M.P[:,H]+qr(M.W[:,H],np.broadcast_to(lf*.115+lp*.03,(F,3))); ring=pad+[0,.0045,0]; rv=pv.copy()
for n,x in take.items(): k=(t>=x)&(t<en(n)); ring[k]=mh[k]; rv[(t>=(en(n)-.02 if n=='r5a' else x+.75))&(t<en(n))]=0
for n in('p6','w6','r6a','r6b','r6c','eg','em','eb'): rv[(t>=at(n))&(t<en(n))]=0
np.concatenate([ring,q0,rv[:,None]],1).astype('<f4').tofile(OUT+'ring.prop')
json.dump(dict(scenes=T,loops=LOOP,lines={k:[LN[k],{'d':'dana'}.get(k[0],'gulnar' if k in GK else 'madina')] for k in LN},marks={**MK,'dana_gone':de,'dana_back':db},dur=DUR),open(OUT+'time.json','w'),default=float); f=lambda x:f'{int(x//60)}:{x%60:04.1f}'; print('ok',F,'frames |',{k:round(v[1]-v[0],1) for k,v in T.items()})
