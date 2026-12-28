# acting for the guest's reactions to the player's answers
import sys,os,json; sys.path.insert(0,'/home/user/work/act'); from rig import *; import story_tools as st, soundfile as sf
from game_bake import MOOD,an,nod  # noqa
OUT='/home/user/work/act/gout/'; CAM=pt(0,0,1.6); V='/home/user/work/voice/kz/'; AL=json.load(open('/home/user/work/voice/al_game.json')); TAKE=json.load(open('/home/user/work/voice/take_game.json')); LEAD=.35
P=[('r1a','m_gestic_talk_neutral_03',0,1),('r1b','m_gestic_talk_nervous_01',0,1),('r1c','m_gestic_talk_angry_01',20,2),('r2a','m_gestic_talk_relaxed_01',0,0),('r2b','m_gestic_talk_angry_02',0,2),('r2c','m_gestic_talk_angry_01',150,2),('e_calm','m_gestic_talk_relaxed_02',0,0),('e_angry','m_gestic_talk_neutral_02',60,1)]
D={k:len(sf.read(V+TAKE[k]+'.wav')[0])/24000 for k,*_ in P}; SEG={}; a=0; T=sum(LEAD+D[k]+1. for k in D); A=Actor('arman','Business_Male_02',T); A.place(0,1.30,(0,0)); t=A.t; F=A.F; K=[]; ev=[]; lo=np.zeros(F); nods=[]; lean=np.zeros(F); look=[(0,CAM)]
for k,c,f,m in P:
    d=LEAD+D[k]+1.; n=clip(c)[0]['n']; A.play(a,c,f=f,sp=1.,fade=.01,loop=(min(f,n-60),n-4)); SEG[k]=['arman',int(a*FPS),int((a+d)*FPS)]; s=a+LEAD; r=AL[TAKE[k]]; ev+=[(r['text'][i],s+x,s+y) for i,x,y in r['ch']]
    y,sr=sf.read(V+TAKE[k]+'.wav'); q=np.sqrt(np.maximum(np.convolve(y**2,np.ones(800)/800,'same'),0)); ix=np.arange(int(s*FPS)+1,min(F,int((s+D[k])*FPS))); lo[ix]=np.clip(q[np.clip(((ix/FPS-s)*sr).astype(int),0,len(q)-1)]/np.percentile(q,95),0,1)
    base=dict(MOOD[m]); base.pop('MouthPress',None)
    if k=='e_angry': base=an(.6)
    K+=[(a,base),(a+d-.05,base)]; nods+=[(s+.05,.8,.09 if m else .13)]
    if k=='r2a': nods+=[(s+D[k]-.7,1.,.12)]
    if k=='e_calm': nods+=[(s+D[k]*.45,1.,.12)]
    if m==2: lean+=.09*env(t,s-.1,s+D[k]+.3,.5,.6)
    a+=d
A.lean(.010*np.sin(2*np.pi*t/3.4)+lean); A.aim(np.repeat(CAM[None],F,0),np.ones(F),pitoff=nod(t,nods),leak=.12); st.off_desk(A); A.face(K); A.speak(ev,lo,1.); j=A.mi['AK_25_JawOpen']; k3=np.ones(3)/3; A.m[:,j]=np.maximum(A.m[:,j],np.convolve(lo,k3,'same')*.13*(1-.9*getattr(A,'close',0))); A.blink(17); A.save(OUT+'arman_react.act'); json.dump(SEG,open(OUT+'react.json','w')); print({k:round((v[2]-v[1])/30,1) for k,v in SEG.items()})
