# the third guest: a worried woman from the queue. She comes to the desk, asks for a room number, and takes the answers in different ways
import sys,json; sys.path.insert(0,'/home/user/work/act'); from gstory import *
AL3=json.load(open(sched.V+'al_game3.json')); TK3=json.load(open(sched.V+'take_game3.json'))
WAY=dict(rooms=[(0,1.30),(-.75,1.62),(-1.9,1.92),(-3.4,2.3),(-5.3,3.2),(-6.9,3.75),(-8.6,3.8)],doors=[(0,1.30),(-.45,1.95),(-.62,3.2),(-.35,5.2),(0,7.0),(0,8.6),(0,10.2)],aside=[(0,1.30),(.75,1.62),(1.75,1.92),(2.75,2.35)])
W0=dict(BrowInnerUp=.55,MouthFrown=.22,BrowDown=.08); W1=dict(BrowInnerUp=.45,BrowDown=.45,MouthFrown=.3,NoseSneer=.12); GL=dict(MouthSmile=.42,CheekSquint=.25,BrowInnerUp=.3); GL2=dict(MouthSmile=.3,BrowInnerUp=.2,BrowOuterUp=.15)
def third():
    # name, seconds (0: as long as the line), body, start frame, speed, way out, face
    P=[('come',0,'f_gestic_talk_nervous_01',0,1.,None,W0),('wait6',14,'f_idle_nervous_01',0,.85,None,W0),('wait7',14,'f_gestic_listen_nervous_01',0,.85,None,W0),('r6a',0,'f_gestic_talk_neutral_02',5,1.,None,dict(BrowInnerUp=.4,MouthPress=.1)),('r6b',0,'f_gestic_talk_femalestressed_01',0,1.,None,W1),('r6c',0,'f_gestic_talk_neutral_01',10,1.,'rooms',GL2),
       ('w4',0,'f_gestic_talk_nervous_02',0,1.,None,W0),('listen',7,'f_gestic_listen_neutral_01',0,1.,None,dict(BrowInnerUp=.5,BrowOuterUp=.2)),('r7a',0,'f_gestic_talk_relaxed_01',0,1.,'aside',GL),('r7b',0,'f_gestic_talk_angry_01',0,1.,'doors',W1)]
    D=lambda k:AL3[TK3[k]]['dur']; X=[]; a=0; wl=np.hypot(*np.diff(np.array([(.70,2.78),(.52,2.1),(.16,1.6),(0,1.30)]),axis=0).T).sum()
    for n,d,c,f,sp,way,mo in P:
        lines=['w1','w2','w3'] if n=='come' else [n] if n in TK3 else []; s=.6+wl/1.0+.55 if n=='come' else .3; L=[]
        for k in lines: L.append((k,s)); s+=D(k)+.25
        ln=np.hypot(*np.diff(np.array(WAY[way]),axis=0).T).sum() if way else 0; d=d or s+(.35+ln/1.15+(1.2 if way!='aside' else 4.) if way else .5); X.append((n,a,d,c,f,sp,way,mo,L,s)); a+=d
    A=Actor('q1','Female_Adult_09',a); tt=A.t; n_=A.F; A.place(.70,2.78,(.1,1.0)); K=[(0,pt(-.2,3.0,1.6))]; FK=[]; ev=[]; lo=np.zeros(n_); nod=[]; vis=np.ones(n_); w=np.ones(n_); S={}; dana_=pt(.96,.60,1.60); down=pt(-.1,.9,1.1)
    for n,a,d,c,f,sp,way,mo,L,say in X:
        nn=clip(c)[0]['n']; k=tt>=a; S['q1_'+n]=[int(a*FPS),int((a+d)*FPS)]; FK+=[(a,mo),(a+d-.05,mo)]
        if n=='come':
            A.play(0,'f_idle_neutral_04',f=60,loop=(5,clip('f_idle_neutral_04')[0]['n']-5)); e=A.walk(.6,[(.70,2.78),(.52,2.1),(.16,1.6),(0,1.30)],v=1.0,name='f_walk_neutral_01',cyc=36,step=1.21,end_face=(0,0)); print('at the desk',round(e,2),'first word',round(L[0][1],2)); A.play(max(e-.1,L[0][1]-.5),c,f=f,sp=sp,fade=.7,loop=(min(f,nn-60),nn-4)); A.play(L[2][1]-.4,'f_gestic_talk_sad_01',fade=.7,loop=(5,clip('f_gestic_talk_sad_01')[0]['n']-4))
            K+=[(.3,CAM,.5),(L[1][1]+.6,down,.35),(L[1][1]+2.0,CAM),(L[2][1]+1.2,dana_,.35),(L[2][1]+2.2,CAM)]; S['q1_say']=[[TK3[k_],round(s,3)] for k_,s in L]
        else:
            A.X[k]=(0,0,-1.30); A.yaw[k]=0; A.play(a,c,f=f,sp=sp,fade=.01,loop=(min(f,nn-60),nn-4)); K.append((a,CAM,.02))
            if n=='wait6': K+=[(a+4,dana_),(a+5.4,CAM),(a+9.5,down),(a+10.6,CAM)]
            if n=='wait7': K+=[(a+5,down),(a+6.2,CAM)]
            if n=='listen': K+=[(a+.25,dana_),(a+4.9,CAM)]; nod+=[(a+3.4,.9,.10,0)]
        for k_,s in L:
            r=AL3[TK3[k_]]; s0=a+s; ev+=[(r['text'][i],s0+x,s0+y) for i,x,y in r['ch']]; y,sr=sf.read(sched.V+f'kz/{TK3[k_]}.wav'); q=np.sqrt(np.maximum(np.convolve(y**2,np.ones(800)/800,'same'),0)); ix=np.arange(int(s0*FPS)+1,min(n_,int((s0+r['dur'])*FPS))); lo[ix]=np.clip(q[np.clip(((ix/FPS-s0)*sr).astype(int),0,len(q)-1)]/np.percentile(q,95),0,1); nod.append((s0+.05,.8,.09,0))
        if n=='r7a': nod.append((a+1.6,1.0,.12,0))
        if way:
            g=a+say+.3; e=A.walk(g,WAY[way],v=1.15,name='f_walk_neutral_01',cyc=36,step=1.21,**({'end_face':(.2,.6)} if way=='aside' else {})); K+=[(g-.35,pt(*WAY[way][1],1.5),.4),(g+.7,pt(*WAY[way][-1],1.5),.6)]; k=(tt>=a)&(tt<a+d); y=-A.X[:,2]; x=A.X[:,0]
            if way=='aside': K+=[(e-.4,pt(-.1,.2,1.5),.7)]; A.play(e,'f_idle_waiting_01',f=30,fade=.7,loop=(10,clip('f_idle_waiting_01')[0]['n']-5))
            else: w*=1-.75*env(tt,g+1,a+d,.8,.05); vis[k&((y>9.7)|(x<-8.0))]=0
    out=np.repeat(np.asarray(K[0][1],float)[None],n_,0)
    for k in K: z=sm5((tt-k[0])/(k[2] if len(k)>2 else .38))[:,None]; out=out*(1-z)+np.asarray(k[1],float)*z
    A.vis=vis; nd=sum(q*np.sin(np.pi*np.clip((tt-t0)/d,0,1)) for t0,d,q,_ in nod); A.lean(.010*np.sin(2*np.pi*tt/3.2)); A.aim(out,w,pitoff=nd,leak=.15); st.off_desk(A); A.face(FK); A.speak(ev,lo,1.); j=A.mi['AK_25_JawOpen']; A.m[:,j]=np.maximum(A.m[:,j],np.convolve(lo,np.ones(3)/3,'same')*.12*(1-.9*getattr(A,'close',0))); A.blink(47); A.save(OUT+'q1_third.act')
    S['say']={k:dict(take=TK3[k],dur=AL3[TK3[k]]['dur'],letters=[[AL3[TK3[k]]['text'][i],x,y] for i,x,y in AL3[TK3[k]]['ch']]) for k in('d6','d7')}; json.dump(S,open(OUT+'third.json','w')); print({k:round((v[1]-v[0])/30,1) for k,v in S.items() if k not in('say','q1_say')}); return S
if __name__=='__main__': third()
