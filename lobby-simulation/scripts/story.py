# the whole performance: Arman, Dana, two people in the queue, the guest before Arman
import sys,os; sys.path.insert(0,'/home/user/work/act'); from rig import *; import sched; from sched import T,EV,B; import soundfile as sf
OUT='/home/user/work/act/out/'; os.makedirs(OUT,exist_ok=True); b=lambda x:x*B
SIT_ARR=None; DUR=T['leave']+22; t=np.arange(int(DUR*FPS))/FPS; F=len(t); CAM=pt(0,0,1.6)
def L_(k,i=0): return T[k][i][0]
def E_(k): return T[k+'_end']
# loudness of each voice per frame
def loud(who):
    x=np.zeros(F)
    for tk,w,a,c,s in sched.SEG:
        if w!=who: continue
        y,sr=sf.read(sched.V+f'kz/{tk}.wav',start=int(a*24000),stop=int(c*24000)); n=800; r=np.sqrt(np.maximum(np.convolve(y**2,np.ones(n)/n,'same'),0)); f=np.arange(int(s*FPS)+1,min(F,int((s+c-a)*FPS))); i=((f/FPS-s)*sr).astype(int); i=np.clip(i,0,len(r)-1); x[f]=np.maximum(x[f],np.clip(r[i]/np.percentile(r,95),0,1))
    return x
def targets(K,fade=.38): # K=[(t,point or array)] : head target switches with a quick eased move
    out=np.repeat(np.asarray(K[0][1],float)[None],F,0) if np.ndim(K[0][1])==1 else K[0][1].copy()
    for k in K[1:]: w=sm5((t-k[0])/(k[2] if len(k)>2 else fade))[:,None]; out=out*(1-w)+np.asarray(k[1],float)*w
    return out
def ease(p,n=5): k=np.ones(n)/n; return np.apply_along_axis(lambda v:np.convolve(np.pad(v,n//2,'edge'),k,'valid'),0,p)
def nods(L): return sum(a*np.sin(np.pi*np.clip((t-t0)/d,0,1))**2*np.cos(2*np.pi*(t-t0)/d*n) if n else a*np.sin(np.pi*np.clip((t-t0)/d,0,1)) for t0,d,a,n in L)
def swing(L): return sum(a*np.sin(2*np.pi*n*np.clip((t-t0)/d,0,1))*np.sin(np.pi*np.clip((t-t0)/d,0,1)) for t0,d,a,n in L)
def off_desk(A,front=1.095):   # hands may never pass through the counter
    for sd in 'LR':
        A.fk(); P=A.P[:,A.i[sd+'_Hand']]; tip=A.P[:,A.i[sd+'_Finger22']]; mn=np.minimum(P[:,1],tip[:,1]-.0); reach=np.maximum(P[:,2],tip[:,2])+front+.05; need=np.clip((1.150-mn),0,.4)*ss(reach/.07)*(np.abs(P[:,0])<1.2); need=np.convolve(np.pad(need,8,'edge'),np.hanning(17)/np.hanning(17).sum(),'valid')
        if need.max()>.002: tg=P+np.stack([0*need,need*1.25,0*need],-1); A.reach(sd,tg,ss(need/.01),pw=0)
P1,H1,P2,H2,P3,H3=(T[k] for k in('P1','H1','P2','H2','P3','H3')); LV=T['leave']; HOLD=[(L_('a5')-.3,H1),(L_('a10')-.3,H2),(L_('a14')-.3,H3)]
def dana():
    D=Actor('dana','Business_Female_04',DUR); pos=(.96,.60); go=T['dana_go']; key=(1.02,1.25); D.place(*pos,key); D.play(0,'f_idle_breathe_01',f=20,loop=(20,160))
    for k,cl,f in(('d1','f_gestic_talk_neutral_01',10),('d3','f_gestic_talk_neutral_02',5),('d4','f_gestic_talk_neutral_01',120)): D.play(L_(k)-.35,cl,f=f,fade=.6); D.play(E_(k)+.2,'f_idle_breathe_01',f=30,loop=(20,160),fade=.8)
    D.play(E_('d3')+.7,'f_gestic_listen_neutral_01',fade=.6)
    for a,c in((.2,(.35,1.3)),(L_('d1',0)+3.0,key),(E_('d1')-2.2,(.45,1.3)),(E_('a2')-1.0,key),(L_('d3')-.7,(.35,1.25))): D.turn(a,c,.9)
    D.turn(go-.1,(2.2,.1),.8); e=D.walk(go+.35,[pos,(1.65,.22),(2.45,-.35),(3.3,-.50),(4.15,-.75),(4.25,-1.75)],v=1.05,name='f_walk_neutral_01',cyc=36,step=1.21); D.vis=(t<e-.2)*1.; face=np.zeros((F,3)); 
    ar=pt(0,1.30,1.60); scr=pt(1.12,1.06,1.18); kb=pt(.99,.96,.96); pas=pt(-.05,.95,1.12); prev=pt(0,1.3,1.62)
    look=targets([(0,scr),(T['prev_go']-2.6,prev),(T['prev_go']+1.0,scr),(L_('a1')-.4,ar),(L_('d1',0)+2.6,scr),(L_('d1',1)+.6,ar),(L_('a2')+1.2,pas),(L_('a2',1)+.2,ar),(E_('a2')+.6,scr),(E_('a2')+b(1.6),kb),(E_('a2')+b(2.0),scr),(E_('d2')+1.0,scr),(L_('d3')-.6,ar),(L_('d4')+3.2,pt(3.2,-.45,1.5)),(L_('d4')+4.3,ar),(go,pt(2.8,-.2,1.5)),(go+1.6,pt(4.2,-.6,1.5))])
    # typing
    ty=np.maximum.reduce([env(t,L_('d1',0)+3.1,L_('d1',1)+.5,.6,.5),env(t,E_('a2')+.9,L_('d3')-1.1,.6,.6),env(t,.6,T['prev_go']-3,.5,.5)]); act=ty*(pn(t,5,.9)>-.45)
    D.lean(.10*ty); D.aim(look,np.ones(F),pitoff=nods([(L_('d1')+1.0,.7,.10,0),(L_('d3')+1.6,.8,.10,0),(L_('d4')+.1,.8,.13,1),(L_('a3')+2,.6,.08,0)]),leak=.22)
    for sd,x,s in(('L',1.09,1),('R',.89,2)): 
        j=ease(np.stack([.022*pn(t,30+s,2.6),.007*np.abs(pn(t,40+s,5)),.010*pn(t,50+s,2)],-1)); D.reach(sd,pt(x,.885,.995)+j,ty,(-.12 if sd=='L' else .16,-.10,-1.),(0,-1,.0),pole=(.6 if sd=='L' else -.6,-1,.4),flat=.25)
        for q in '1234': D.curl(sd,.16+.20*np.maximum(0,pn(t,60+int(q)*7+s,6)),act,fingers=q)
    lo=loud('dana'); D.speak(EV['dana'],lo,.95); f0=T['d2'][0][0]
    D.face([(0,dict(MouthSmile=.12)),(L_('a1')-.5,dict(MouthSmile=.12)),(L_('a1')+.4,dict(MouthSmile=.32,CheekSquint=.15)),(E_('d1'),dict(MouthSmile=.22)),(E_('a2')+1.2,dict(MouthSmile=.05)),(f0-1.4,dict(BrowDown=.1)),(f0-.4,dict(BrowDown=.55,EyeSquint=.25,MouthPress=.2)),(T['type_end']-.4,dict(BrowDown=.5,EyeSquint=.2,MouthPress=.3)),(L_('d3'),dict(BrowInnerUp=.55,MouthFrown=.12)),(E_('d4'),dict(BrowInnerUp=.6,MouthFrown=.15)),(go+1,dict(BrowInnerUp=.3))]); D.blink(4); D.save(OUT+'dana.act'); return D
def arman(D):
    A=Actor('arman','Business_Male_02',DUR); w0=(-.78,2.72); S=(0.,1.30); A.place(*w0,(.05,1.2)); go=T['arr_go']; dk=D.P[:,D.i['Head']].copy()+[0,.06,0]
    A.play(0,'m_idle_waiting_01',f=40,loop=(40,420))
    seq=[(go+1.2,'m_idle_breathe_01',20,1.),(L_('a1')-.4,'m_gestic_talk_neutral_01',0,1.),(E_('a1')+.3,'m_idle_breathe_01',10,1.),(L_('a2')-.3,'m_idle_neutral_02',10,1.),(E_('a2')+1.2,'m_idle_waiting_01',60,1.),(L_('d3')-.6,'m_gestic_listen_neutral_01',0,1.),(L_('a3')-.35,'m_gestic_talk_angry_01',0,1.),(E_('a3')+.4,'m_gestic_listen_angry_01',10,1.),(T['dana_go']+.4,'m_idle_breathe_02',0,1.),(T['alone']+1.5,'m_idle_nervous_01',0,1.),(L_('a4')-.5,'m_gestic_talk_nervous_01',0,1.),(L_('a4',2)-.3,'m_gestic_talk_neutral_02',0,1.),(E_('a4')+.4,'m_gestic_listen_angry_01',0,.8),(L_('a5')-2.6,'m_idle_breathe_01',0,.8),
     (H1+.3,'m_gestic_listen_deny_01',0,1.),(L_('a7')-.4,'m_gestic_talk_angry_02',0,1.),(T['hips'],'m_gestic_listen_angry_01',0,1.),(L_('a8')-.9,'m_idle_breathe_02',0,1.),(E_('a8')+b(1.4),'m_idle_angry_01',0,.9),(L_('a9')-.4,'m_gestic_talk_angry_01',60,1.),(T['a9e']+.5,'m_idle_angry_02',0,.8),(L_('a10')-2.4,'m_idle_breathe_01',30,.9),
     (H2+.4,'m_idle_breathe_02',10,1.),(T['rub']-.2,'m_idle_touch_face_02',30,1.),(L_('a12')-.4,'m_gestic_talk_neutral_03',0,1.),(E_('a12')+.6,'m_idle_look_around_01',0,.9),(L_('a13')-.4,'m_gestic_talk_neutral_01',80,1.),(E_('a13')+.5,'m_idle_waiting_01',60,1.),(L_('a14')-2.4,'m_idle_breathe_01',10,.9),(H3+.2,'m_idle_breathe_01',60,1.),(L_('a15')-.3,'m_gestic_talk_relaxed_01',0,1.),(E_('a15')+.2,'m_idle_breathe_02',0,1.)]
    for a,c,f,sp in seq: n=clip(c)[0]['n']; A.play(a,c,f=f,sp=sp,fade=.75,loop=(min(f,n-60),n-4))
    A.yaw+=0
    A.walk(go,[w0,(-.35,1.95),S],v=.95,end_face=(0,0)); A.turn(E_('d1')-3,(.12,0),.8); A.turn(L_('d3')-.6,(.35,.1),.8); A.turn(T['dana_go']+.6,(1.3,.1),1.1); A.turn(T['alone']+b(4.0),(0,0),1.1)
    # leaving: around the left end of the desk to the armchair
    ch=(-3.45,-1.95); fd=np.array([1.15,1.0])/np.hypot(1.15,1.); fr=(ch[0]+fd[0]*.53,ch[1]+fd[1]*.53); e=A.walk(LV+1.5,[S,(-.75,1.72),(-1.9,1.88),(-2.62,1.25),(-2.80,.3),(-2.72,-.75),fr],v=1.05,end_face=(ch[0]+fd[0]*9,ch[1]+fd[1]*9),turn=1.5); T['arrive']=e; sit=e+.35; A.play(sit,'m_sit_down_chair_01',fade=.4,keep=0); n=clip('m_sit_down_chair_01')[0]['n']; se=sit+n/30-.1; T['sat']=se; A.play(se,'m_sit_chair_idle_neutral_01',fade=.6,keep=0,off=-.461*A.hip/.895)
    # hands: passport, watch, counter
    pg=T['pass_go']; pl=L_('a2')+1.9; rp=lambda x,y,z:np.array(pt(x,y,z))
    A.spinelean=None; ln=np.maximum(env(t,L_('a8')-.8,E_('a8')+b(1.9),.9,.9),0); sm=env(t,L_('a10')-1.6,H2+.3,1.2,.9); br=.012*np.sin(2*np.pi*t/3.6)*(1+1.2*env(t,T['alone'],T['alone']+b(4),1,1)+1.6*env(t,T['a9e'],L_('a10')-2,1,1)); sigh=nods([(T['alone']+b(3.0),2.6,-.06,0),(H2+.8,2.8,-.07,0),(E_('a4')+b(2.6),2.4,-.05,0)])
    A.lean(.36*ln+.10*sm+.10*env(t,pl-.9,pl+.6,.6,.6)+br+sigh+.05*env(t,L_('a9')-.3,T['a9e']+1,.5,1.2),twist=.10*swing([(L_('a7'),6,1,1)]))
    wa=[(1.6,4.6),(E_('a2')-3.0,E_('a2')+.6),(T['alone']+.4,T['alone']+3.6),(E_('a4')+b(3.6),E_('a4')+b(3.6)+2.8)]; wt=np.maximum.reduce([env(t,a,c,.7,.6) for a,c in wa]); 
    stf=pt(3.2,-.45,1.5); clk=pt(-1.3,-1.5,2.2); sofa=pt(-3.4,-1.9,.9); case=pt(.40,1.40,.5); que=pt(.9,2.9,1.55); desk=pt(-.05,.95,1.12)
    A.fk(); wrist=lambda:A.P[:,A.i['L_Hand']]
    K=[(0,pt(0.02,1.3,1.5)),(T['prev_go']+.2,pt(-1.2,1.7,1.5)),(go-.2,pt(.2,.6,1.4)),(go+1.0,CAM),(L_('a1',2)+.1,dk),(L_('a1',2)+2.6,CAM),(E_('a1')+.4,dk),(pg+.3,pt(-.1,1.15,1.2)),(L_('a2')+.0,dk),(pl-.6,desk),(L_('a2',1)+.6,CAM),(E_('a2')+.8,dk),(E_('a2')+b(2.4),clk),(E_('a2')+b(3.3),dk),(L_('d2')-.2,dk),(E_('d2')+b(1.6),pt(-2.5,-1,1.5)),(E_('d2')+b(2.8),dk),(L_('d3')-.6,dk),(L_('a3',1)+2.2,CAM),(L_('a3',1)+3.6,dk),(T['dana_go']+.1,dk),(T['dana_go']+4.8,stf),(T['alone']+b(4.2),CAM),(L_('a4',1)+1.8,pt(-.4,-.2,1.3)),(L_('a4',1)+2.9,CAM),(L_('a4',3)+.3,case),(L_('a4',3)+1.6,CAM),(E_('a4')+b(1.2),stf),(E_('a4')+b(3.2),CAM),(E_('a4')+b(5.4),pt(-1.5,.3,1.2)),(L_('a5')-2.3,CAM),
       (H1+.5,pt(-.6,0,1.1)),(L_('a6',1)-.2,CAM),(E_('a7')+b(.8),stf),(E_('a7')+b(2.4),CAM),(E_('a7')+b(4.2),pt(.6,-.3,1.0)),(L_('a8')-1.0,CAM),(E_('a8')+b(2.4),stf),(L_('a9')-.5,CAM),(L_('a9',1)+.1,desk),(L_('a9',1)+.8,CAM),(T['a9e']+b(1.2),stf),(T['a9e']+b(3.6),que,.7),(T['a9e']+b(4.6),pt(-.5,0,1.1)),(L_('a10')-2.2,CAM),
       (H2+.6,pt(-.1,.5,.7),.8),(L_('a11',1)-.2,CAM),(T['rub']+.2,pt(0,.5,.8)),(L_('a12')-.6,CAM),(E_('a12')+b(.9),pt(-3,1,1.4),.8),(E_('a12')+b(2.4),pt(-3.2,-1.2,1.2),.8),(L_('a13')-.3,CAM),(T['lounge_look']+.3,sofa,.7),(T['lounge_look']+b(1.9),CAM),(T['lounge_look']+b(3.4),desk),(L_('a14')-2.1,CAM),
       (L_('a15',1)+.0,sofa,.6),(L_('a15',1)+1.1,CAM),(LV+.1,case,.5),(LV+1.7,pt(-2.6,1.2,1.4),.7),(LV+4.0,pt(-3.0,-1.5,1.0),1.),(T['arrive']-1.2,pt(-1.5,0,1.4),1.),(T['sat']+.2,pt(-1.2,.9,1.3),1.2)]
    tg=targets(K)
    A.aim(tg,1-.75*env(t,LV+2,T['arrive']-1,1,1),pitoff=nods([(L_('a1')+.2,.9,.13,0),(L_('a2')+.0,.8,.14,1),(L_('a5')-.1,1.4,-.05,0),(L_('a10')-.1,.9,-.06,0),(L_('a10',1)+.1,1.0,.09,0),(L_('a8',3),1.0,.10,0),(L_('a9')+.1,1.0,.10,0),(H3+.6,1.5,.16,1),(L_('a15'),.9,.14,0)])+.13*env(t,T['alone']+b(1.0),T['alone']+b(3.9),1,1)*0+sigh*-1.2,yawoff=swing([(H1+.6,2.4,.24,2.5),(E_('a7')+b(4.0),2.2,.16,2),(E_('a4')+b(.2),1.8,.12,1.5)]),roll=nods([(L_('a5')-.5,3.6,.05,0),(L_('a8',4)-.1,2.4,-.07,0)]),leak=.16)
    A.fk(); f_=qr(qa((0,1,0),A.yaw),np.broadcast_to([0,0,1.],(F,3))); r_=qr(qa((0,1,0),A.yaw),np.broadcast_to([1.,0,0],(F,3))); ch_=A.P[:,A.i['Spine2']]
    wp=ch_+f_*.27+r_*.02+[0,-.02,0]; wp=ease(wp,9); A.reach('L',wp,wt,-r_,-f_*.25+[0,-1.,0],pole=(.5,-1,0),pw=.7); w2=wt*(1-sm5((t-T['sat'])/1)); tgw=A.P[:,A.i['L_Hand']]; tg2=tg*(1-w2[:,None])+tgw*w2[:,None]; A.aim(tg2,np.maximum(w2,0),leak=.1,pitoff=0) if w2.max()>0 else None
    for sd,s in(('L',1),('R',-1)): A.reach(sd,pt(.27*s,1.0,1.128),ln,(.10*-s,-.03,1.),(0,-1,.03),pole=(s*1.,-.25,-.2),pw=.8,flat=.85)
    # right hand: pocket -> passport on the counter
    kp=[(pg,wp[0]*0),(pg+.9,0),(pl-.55,0),(pl,0),(pl+.35,0),(pl+1.1,0)]; ins=ch_+f_*.13+r_*.05+[0,.02,0]; mid=ch_+f_*.33+r_*-.10+[0,-.05,0]; put=np.repeat(pt(-.13,1.03,1.150)[None],F,0); wk=lambda a,c:sm5((t-a)/(c-a))[:,None]; pth=ins*(1-wk(pg+1.0,pg+1.7))+mid*wk(pg+1.0,pg+1.7); pth=pth*(1-wk(pl-.7,pl))+put*wk(pl-.7,pl); wr=env(t,pg,pl+1.2,.75,.8); fd1=(f_*.35+r_*.9)*(1-wk(pg+1.0,pg+1.7))+f_*wk(pg+1.0,pg+1.7)+[0,-.12,0]; A.reach('R',pth,wr,fd1,np.array([0,-1,.0])*wk(pg+1.0,pg+1.7)+(-f_*(1-wk(pg+1.0,pg+1.7))),pole=(-1,-.6,0),pw=.6); A.curl('R',.32,env(t,pg+.7,pl+.3,.3,.3),'1234')
    tk=LV-.5; put2=np.repeat(pt(-.13,1.03,1.150)[None],F,0); wq=env(t,tk-.9,tk+1.0,.8,.7); A.reach('R',put2*(1-wk(tk+.1,tk+.8))+ins*wk(tk+.1,tk+.8),wq,f_+[0,-.12,0],(0,-1,0),pole=(-1,-.6,0),pw=.6); A.curl('R',.32,env(t,tk-.1,tk+.9,.2,.3))
    # index finger pointing at the counter on "right now, here"
    g=L_('a9',1); wv=env(t,g-.5,g+1.9,.35,.6); tap=.035*np.maximum(0,np.sin(2*np.pi*2.0*(t-g+.12)))*env(t,g-.05,g+1.1,.1,.1); A.reach('R',pt(-.17,1.045,1.255)+np.stack([0*t,tap,0*t],-1),wv,(.05,-.92,.42),(0,-.4,-.9),pole=(-1,.1,-.3),pw=.6); A.curl('R',.75,wv,'234')
    # suitcase handle in the right hand while walking and waiting
    hw=np.maximum(1-ss((t-go-1.9)/.5),env(t,LV+.6,T['arrive']+.4,.7,.5)); hw[t<0]=1; hp=A.X+r_*-.27+f_*-.10+[0,.86,0]; mv=np.clip(A.spd/.9,0,1); hp=hp-f_*(.14*mv)[:,None]; A.reach('R',hp,hw*(1-wq*0),(f_*.25+[0,-1,0]),-r_*-1,pole=(-.3,0,-1),pw=.5); A.curl('R',.75,hw,'1234')
    off_desk(A) if 1 else None
    tired=dict(BrowInnerUp=.22,MouthFrown=.10); an=lambda x,**k:{**dict(BrowDown=.95*x,NoseSneer=.5*x,EyeSquint=.35*x,MouthFrown=.42*x),**k}
    A.face([(0,tired),(L_('a1')-.3,{**tired,'MouthSmile':.12}),(L_('a1',2),tired),(L_('a1',3),an(.18,BrowInnerUp=.1)),(E_('a1'),tired),(E_('a2')+1,{**tired,'MouthPress':.2}),(E_('d2')+1,an(.25,MouthPress=.35)),(L_('d3')+1.5,an(.15,BrowInnerUp=.1)),(E_('d3')-1.5,an(.5,MouthPress=.2)),(L_('a3'),an(.45,BrowOuterUp=.35)),(E_('a3'),an(.55)),(E_('a3')+.8,an(.5,MouthPress=.4)),(T['alone']+b(1),an(.4,MouthPress=.3)),(T['alone']+b(3.2),{**tired,'CheekPuff':.25,'MouthPucker':.2}),(L_('a4')-.4,an(.35,BrowInnerUp=.2)),(L_('a4',1),an(.35)),(L_('a4',3),an(.5)),(E_('a4')+.6,an(.45,MouthPress=.45)),(L_('a5')-1.5,an(.5,MouthPress=.3)),(L_('a5'),an(.55)),(P1,an(.6,MouthPress=.25)),(H1,an(.6,MouthPress=.3)),
      (L_('a6'),an(.55,BrowOuterUp=.2)),(L_('a7'),an(.7)),(E_('a7'),an(.8)),(T['hips']+.6,an(.75,MouthPress=.5)),(L_('a8'),an(.7)),(L_('a8',4),an(.7,BrowOuterUp=.45)),(E_('a8')+.4,an(.85,MouthPress=.3)),(L_('a9')-.3,an(.9)),(T['a9e'],an(1.)),(T['a9e']+1,an(.9,MouthPress=.4)),(L_('a10')-1,an(.85,MouthPress=.35)),(L_('a10'),an(.95)),(P2,an(.95,EyeWide=.2)),(H2,an(.9,MouthPress=.2)),
      (H2+1.8,an(.3,BrowInnerUp=.4,CheekPuff=.2,MouthPucker=.2)),(L_('a11'),dict(BrowInnerUp=.45,MouthFrown=.25)),(T['rub']+2,dict(BrowInnerUp=.4,MouthFrown=.3,EyeSquint=.3)),(L_('a12'),an(.3,BrowInnerUp=.25)),(E_('a12'),an(.3,MouthPress=.3)),(L_('a13'),dict(BrowInnerUp=.35,BrowOuterUp=.2)),(E_('a13')+1,dict(BrowInnerUp=.2,MouthPress=.25)),(L_('a14'),dict(BrowInnerUp=.25,BrowOuterUp=.3)),(P3,dict(BrowInnerUp=.22,BrowOuterUp=.22,MouthPress=.1)),(H3,dict(BrowInnerUp=.2,BrowOuterUp=.15,MouthPress=.1)),(L_('a15'),dict(BrowInnerUp=.15)),(LV+2,dict(BrowInnerUp=.2)),(T['sat'],dict(BrowInnerUp=.35,MouthFrown=.15))])
    lo=loud('arman'); A.speak(EV['arman'],lo,1.); ep3=env(t,L_('a7')-1,H2,2,1); j=A.mi['AK_25_JawOpen']; A.m[:,j]=np.maximum(A.m[:,j],ease(lo[:,None],3)[:,0]*(.10+.16*ep3)*(1-.9*getattr(A,'close',0))); j=[A.mi[k] for k in('AK_48_MouthUpperUpLeft','AK_49_MouthUpperUpRight','AK_34_MouthLowerDownLeft','AK_35_MouthLowerDownRight')]; 
    for q in j: A.m[:,q]=np.maximum(A.m[:,q],ease(lo[:,None],3)[:,0]*(.08+.22*ep3)*(1-getattr(A,'close',0)))
    j=[A.mi['AK_09_EyeBlinkLeft'],A.mi['AK_10_EyeBlinkRight']]; rub=env(t,T['rub']+.8,T['rub']+b(3.2),.4,.5)
    for q in j: A.m[:,q]=np.maximum(A.m[:,q],np.maximum(.08,rub*.9))
    A.blink(11,avoid=[(p-.7,p+2.7) for p in(P1,P2,P3)]); A.save(OUT+'arman.act')
    # props: passport and suitcase
    A.fk(); H=A.i['R_Hand']; lf,ln_=A.hand_axes('R'); hc=A.P[:,H]+qr(A.W[:,H],np.broadcast_to(lf*.115+ln_*.028,(F,3))); hq=qm(A.W[:,H],np.broadcast_to(qc(basis(lf[None],-ln_[None])[0]),(F,4))*[1,1,1,1]); hq=basis(qr(A.W[:,H],np.broadcast_to(lf,(F,3))),-qr(A.W[:,H],np.broadcast_to(ln_,(F,3)))); k=int((pl+.02)*FPS); rest=np.r_[hc[k][0],1.1085,hc[k][2]]; rq=qa((0,1,0),yaw_to((0,0),(0,0)) if 0 else np.arctan2(qr(hq[k],np.array([0,0,1.]))[0],qr(hq[k],np.array([0,0,1.]))[2])); k2=int((tk+.05)*FPS); ps=np.where((t<pl)[:,None],hc,rest); qs=np.where((t<pl)[:,None],hq,rq); ps=np.where((t>tk+.05)[:,None],hc,ps); qs=np.where((t>tk+.05)[:,None],hq,qs); vis=((t>pg+1.15)&(t<tk+.75))*1.
    np.concatenate([ps,qs,vis[:,None]],1).astype('<f4').tofile(OUT+'passport.prop')
    Hc=.99; hnd=A.P[:,H]+qr(A.W[:,H],np.broadcast_to(lf*.07,(F,3))); park=int((go+2.2)*FPS); pk2=int((LV+1.35)*FPS); pk3=int((T['arrive']+.15)*FPS); cos=np.clip(hnd[:,1]/Hc,.5,.9999); tilt=np.arccos(cos)*np.clip(A.spd/.35,0,1); tilt=ease(tilt[:,None],9)[:,0]; base=np.stack([hnd[:,0],0*t,hnd[:,2]],-1)-f_*(np.sin(tilt)*Hc)[:,None]; base[:,1]=.0; yq=qm(qa((0,1,0),A.yaw),qa((1,0,0),tilt)); 
    for a,c in((park,pk2),(pk3,F)): 
        w=ss((np.arange(a,min(c,F))-a)/6)[:,None]; base[a:c]=base[a:c]*(1-w)+base[a]*w if 0 else base[a]; yq[a:c]=yq[a]
    np.concatenate([base,yq,np.ones((F,1))],1).astype('<f4').tofile(OUT+'suitcase.prop'); return A
def queue(A):
    ah=A.P[:,A.i['Head']]+[0,.06,0]; w1=T['whisper']; Q=[]
    for n,c,x,y,cl,s in(('q1','Female_Adult_09',.70,2.78,'f_idle_waiting_01',3),('q2','Male_Adult_10',1.10,3.02,'m_idle_neutral_03',8)):
        a=Actor(n,c,DUR); a.place(x,y,(0.1,1.0)); m=clip(cl)[0]['n']; a.play(0,cl,f=30*s,loop=(10,m-5)); alt='f_idle_neutral_04' if n=='q1' else 'm_idle_waiting_02'; m2=clip(alt)[0]['n']; a.play(E_('d3'),alt,fade=1.2,loop=(5,m2-5)); a.play(H1+4,cl,fade=1.2,loop=(10,m-5)); a.play(H2+2,alt,fade=1.2,loop=(5,m2-5)); Q.append(a)
    q1,q2=Q; q1.turn(w1+.6,(.75,2.2),1.); q2.turn(w1+.9,(.3,2.2),1.); q1.turn(w1+b(9),(.1,1.),1.4); q2.turn(w1+b(9.5),(.1,1.),1.4)
    for a in Q: a.fk()
    h1,h2=(a.P[:,a.i['Head']]+[0,.06,0] for a in Q); door=pt(-1.5,6,1.5)
    base=lambda o,s:[(0,pt(0,1.2,1.4)),(3+s,pt(.9,.6,1.4)),(9+s,ah),(20+s*2,pt(-3,3,1.5),.7),(24+s*2,ah),(38+s*3,pt(.3,1.5,.9),.8),(46+s*2,ah),(60+s,pt(-1,6,1.4),.8),(66+s,ah),(T['dana_go']+1.5+s,pt(2.6,-.3,1.5),.6),(T['dana_go']+6+s,ah),(L_('a4',2)+s,pt(1.5,1.0,.8),.8),(E_('a4')+1+s,ah),(L_('a7',1)+.3+s*.2,ah,.3),(w1+.5+s*.3,o,.4)]
    tail=lambda o,s:[(T['hips']+b(3.6)+s,ah),(L_('a8',3)+s*.5,o,.5),(L_('a8',4)+1.2,ah),(L_('a9')+.35+s*.1,ah,.25),(T['a9e']+b(1.4)+s*.3,o,.5),(T['a9e']+b(3.4)+s,pt(.8,1.2,.7),.7),(L_('a10')+.3,ah,.3),(H2+3+s,pt(1.6,3.5,.6),.8),(E_('a12')+s,ah),(E_('a13')+2+s,pt(2.8,-.3,1.5),.8),(H3+2+s*.4,ah),(LV+4+s*.3,ah),(LV+9+s,pt(.2,.5,1.4),.9)]
    q1.aim(targets(base(h2,0)+tail(h2,0)),np.ones(F),leak=.25,cl=1.2); le=np.maximum(env(t,w1+.9,T['hips']+b(3.3),.8,.8),env(t,T['a9e']+b(1.7),T['a9e']+b(3.2),.6,.6)); q2.lean(.10*le,side=.12*le); q2.aim(targets(base(h1,1)+tail(h1,1)),np.ones(F),leak=.25,cl=1.2)
    q2.fk(); hd=q2.P[:,q2.i['Head']]; W=q2.W[:,q2.i['Head']]; fw=qr(qm(W,np.broadcast_to(qc(q2.rW[q2.i['Head']]),(F,4))),np.broadcast_to([0,0,1.],(F,3))); rt=np.cross([0,1.,0],fw); q2.reach('R',ease(hd+fw*.17-rt*.10+[0,.0,0],7),le,(fw*.1+rt*.45+[0,.9,0]),(-fw+rt*.3),pole=(-.6,-1,0),pw=.6)
    rs=np.random.RandomState(3); ev=[]; 
    for a,c in((w1+1.6,T['hips']+b(2.8)),(T['a9e']+b(2.0),T['a9e']+b(3.0))):
        x=a
        while x<c: d=rs.uniform(.07,.15); ev.append((rs.choice(list('аеыітқнсжбрлұо')),x,x+d)); x+=d+(.45 if rs.rand()<.12 else 0)
    q2.speak(ev,np.full(F,.25),.55); q1.face([(0,dict(MouthPress=.1)),(L_('a7')+1,dict(MouthPress=.1)),(L_('a7')+2.2,dict(BrowInnerUp=.4,BrowOuterUp=.35,EyeWide=.2)),(L_('a9'),dict(BrowInnerUp=.4,MouthPress=.3)),(L_('a9')+.6,dict(BrowOuterUp=.5,EyeWide=.35,MouthStretch=.2)),(H2+3,dict(MouthPress=.2,BrowInnerUp=.2))]); q2.face([(0,dict(MouthFrown=.1)),(w1,dict(BrowDown=.3)),(L_('a9')+.4,dict(BrowDown=.35,MouthFrown=.3)),(H2+4,dict(MouthFrown=.1))]); q1.blink(21); q2.blink(33)
    for a in Q: a.save(OUT+a.name+'.act')
def prev():
    a=Actor('prev','Male_Adult_07',DUR); a.place(.02,1.30,(.15,0)); a.play(0,'m_idle_neutral_05',f=20,loop=(20,300)); go=T['prev_go']; tk=2.7; e=a.walk(go,[(.02,1.30),(-.75,1.60),(-1.9,1.92),(-3.4,2.3),(-5.3,3.2),(-6.9,3.75),(-8.6,3.8)],v=1.12,name='m_walk_neutral_02',cyc=37,step=1.21); a.vis=(t<e-.4)*1.
    dh=pt(.96,.60,1.55); a.aim(targets([(0,dh),(tk-.6,pt(.12,.97,1.11)),(tk+.9,dh),(L_('p1')-.2,CAM),(go-.1,pt(-1.5,1.8,1.4)),(go+2,pt(-6,3.4,1.5))]),1-.6*ss((t-go-1)/1),pitoff=nods([(L_('p1')-.1,1.1,.16,0)]),leak=.2)
    w=env(t,tk-.9,tk+1.5,.8,.8); w3=ss((t-tk-.25)/.7)[:,None]; a.fk(); f_=qr(qa((0,1,0),a.yaw),np.broadcast_to([0,0,1.],(F,3))); r_=qr(qa((0,1,0),a.yaw),np.broadcast_to([1.,0,0],(F,3))); a.reach('R',pt(-.06,1.045,1.145)*(1-w3)+(a.P[:,a.i['Spine2']]+f_*.26-r_*.12-[0,.1,0])*w3,w,f_+[0,-.12,0],(0,-1,0),pole=(-1,-.5,0),pw=.6); a.curl('R',.30,env(t,tk-.1,go+3,.25,.5)); off_desk(a)
    a.face([(0,dict(MouthSmile=.1)),(L_('p1')-.3,dict(MouthSmile=.4,CheekSquint=.2)),(go+2,dict(MouthSmile=.12))]); a.speak(EV['prev'],loud('prev'),1.); a.blink(7); a.save(OUT+'prev.act'); a.fk(); H=a.i['R_Hand']; lf,ln_=a.hand_axes('R'); hc=a.P[:,H]+qr(a.W[:,H],np.broadcast_to(lf*.12+ln_*.03,(F,3))); hq=basis(qr(a.W[:,H],np.broadcast_to(lf,(F,3))),-qr(a.W[:,H],np.broadcast_to(ln_,(F,3)))); k=int(tk*FPS); on=(t<tk)[:,None]; np.concatenate([np.where(on,[hc[k][0],1.1065,hc[k][2]],hc),np.where(on,qa((0,1,0),.4),hq),(t<go+1.2)[:,None]],1).astype('<f4').tofile(OUT+'key.prop')
if __name__=='__main__':
    import time; s=time.time(); D=dana(); A=arman(D); queue(A); prev(); T['fade']=T['sat']+3.0; T['end']=T['fade']+2.0; json.dump({k:(v if np.isscalar(v) else [list(x) for x in v]) for k,v in T.items()},open(OUT+'times.json','w')); json.dump(sched.SEG,open(OUT+'seg.json','w')); print('ok',round(time.time()-s,1),'s; leave',round(LV,1),'arrive',round(T['arrive'],1),'sat',round(T['sat'],1),'end',round(T['end'],2),'of',round(DUR,1),'P',round(P1,2),round(P2,2),round(P3,2))
