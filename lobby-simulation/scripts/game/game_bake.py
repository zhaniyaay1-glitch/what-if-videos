# extra acting for the game: waiting for the answer, listening, thinking and talking in three moods, all in place at the desk
import sys,os; sys.path.insert(0,'/home/user/work/act'); from rig import *
OUT='/home/user/work/act/gout/'; os.makedirs(OUT,exist_ok=True); CAM=pt(0,0,1.6); SEGS={}
an=lambda x,**k:{**dict(BrowDown=.95*x,NoseSneer=.5*x,EyeSquint=.35*x,MouthFrown=.42*x),**k}
MOOD={0:dict(BrowInnerUp=.18,MouthSmile=.10),1:an(.32,BrowInnerUp=.12,MouthPress=.12),2:an(.8,MouthPress=.28)}
def nod(t,L): return sum(a*np.sin(np.pi*np.clip((t-t0)/d,0,1)) for t0,d,a in L)
def arman():
    # name, seconds, body clip, start frame, speed, mood
    P=[('wait0',14,'m_idle_breathe_01',10,.8,0),('wait1',14,'m_idle_waiting_01',60,.8,1),('wait2',14,'m_gestic_listen_angry_01',10,.8,2),
       ('listen0',16,'m_gestic_listen_neutral_01',0,.9,0),('listen1',16,'m_idle_breathe_02',10,.9,1),('listen2',16,'m_gestic_listen_angry_01',40,.8,2),
       ('think0',8,'m_idle_breathe_01',30,.9,0),('think1',8,'m_idle_breathe_02',40,.9,1),('think2',8,'m_idle_angry_01',0,.9,2),
       ('talk0',18,'m_gestic_talk_neutral_01',0,.95,0),('talk1',18,'m_gestic_talk_neutral_02',0,1.,1),('talk2',18,'m_gestic_talk_angry_01',0,1.,2)]
    A=Actor('arman','Business_Male_02',sum(p[1] for p in P)); A.place(0,1.30,(0,0)); t=A.t; F=A.F; a=0; K=[]; look=[]; nods=[]; blk=[]; rs=np.random.RandomState(4)
    for n,d,c,f,sp,m in P:
        nmax=clip(c)[0]['n']; A.play(a,c,f=f,sp=sp,fade=.01,loop=(min(f,nmax-60),nmax-4)); SEGS['arman_'+n]=[int(a*FPS),int((a+d)*FPS)]; K+=[(a,MOOD[m]),(a+d-.05,MOOD[m])]; look.append((a,CAM))
        if n.startswith('think'): look+=[(a+.5,pt(-.6,.2,1.25)),(a+d*.55,pt(.35,.1,1.95)),(a+d-1.6,CAM)]
        elif n in('wait1','wait2'): look+=[(a+d*.45,pt(1.5,-.2,1.5)),(a+d*.45+1.3,CAM)]
        if n.startswith('talk'):
            x=a+.6
            while x<a+d-1: nods.append((x,rs.uniform(.5,.9),rs.uniform(.05,.12))); x+=rs.uniform(1.,2.2)
        if n=='listen0': nods+=[(a+3,.9,.10),(a+9.5,1.,.12)]
        a+=d
    tg=np.repeat(CAM[None],F,0)
    for k in look: w=sm5((t-k[0])/(.34 if k[1] is not CAM else .30))[:,None]; tg=tg*(1-w)+np.asarray(k[1])*w
    A.lean(.012*np.sin(2*np.pi*t/3.6)); A.aim(tg,np.ones(F),pitoff=nod(t,nods),leak=.14)
    import story_tools as st; st.off_desk(A); A.face(K); A.blink(5); A.save(OUT+'arman_loops.act')
def dana():
    P=[('listen0',16,'f_gestic_listen_neutral_01',0),('think0',8,'f_idle_breathe_01',20),('talk0',18,'f_gestic_talk_neutral_01',0),('idle',14,'f_idle_neutral_01',0)]
    D=Actor('dana','Business_Female_04',sum(p[1] for p in P)); D.place(.96,.60,(.15,.45)); t=D.t; a=0; look=[]; nods=[]; rs=np.random.RandomState(8); scr=pt(1.12,1.06,1.18)
    for n,d,c,f in P:
        m=clip(c)[0]['n']; D.play(a,c,f=f,sp=.95,fade=.01,loop=(min(f,m-60),m-4)); SEGS['dana_'+n]=[int(a*FPS),int((a+d)*FPS)]; look.append((a,CAM))
        if n=='think0': look+=[(a+.5,scr),(a+d-1.6,CAM)]
        if n=='idle': look+=[(a+1,scr),(a+6,pt(0,1.3,1.6)),(a+9,scr)]
        if n=='talk0':
            x=a+.6
            while x<a+d-1: nods.append((x,rs.uniform(.5,.9),rs.uniform(.05,.11))); x+=rs.uniform(1.1,2.4)
        a+=d
    tg=np.repeat(CAM[None],D.F,0)
    for k in look: w=sm5((t-k[0])/.34)[:,None]; tg=tg*(1-w)+np.asarray(k[1])*w
    D.aim(tg,np.ones(D.F),pitoff=nod(t,nods),leak=.18); D.face([(0,dict(BrowInnerUp=.2,MouthSmile=.18)),(a,dict(BrowInnerUp=.2,MouthSmile=.18))]); D.blink(9); D.save(OUT+'dana_loops.act')
def queue():
    for n,c,x,y,cl,al in(('q1','Female_Adult_09',.70,2.78,'f_idle_waiting_01','f_idle_neutral_04'),('q2','Male_Adult_10',1.10,3.02,'m_idle_neutral_03','m_idle_waiting_02')):
        a=Actor(n,c,30); a.place(x,y,(.1,1.)); m=clip(al)[0]['n']; a.play(0,al,f=5,loop=(5,m-5)); m=clip(cl)[0]['n']; a.play(15,cl,f=5,loop=(5,m-5),fade=1.); ah=pt(0,1.3,1.62); tg=np.repeat(ah[None],a.F,0)
        for k in((7,pt(1.6,1.,1.)),(10,ah),(17+(n=='q2'),pt(-2.5,4,1.4)),(21,ah)): w=sm5((a.t-k[0])/.7)[:,None]; tg=tg*(1-w)+np.asarray(k[1])*w
        a.aim(tg,np.ones(a.F),leak=.25,cl=1.2); a.face([(0,dict(MouthPress=.1))]); a.blink(12 if n=='q1' else 13); a.save(OUT+n+'_loops.act'); SEGS[n+'_idle']=[0,a.F]
if __name__=='__main__': arman(); dana(); queue(); json.dump(SEGS,open(OUT+'segs.json','w')); print(SEGS)
