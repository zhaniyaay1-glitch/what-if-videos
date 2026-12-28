# where every line sits in time. B stretches the silent beats
import json,numpy as np,soundfile as sf,os
V='/home/user/work/voice/'; AL=json.load(open(V+'al_main.json')); 
if os.path.exists(V+'al_p1.json'): AL.update(json.load(open(V+'al_p1.json')))
TAKE=dict(a1='a1_2',d1='d1_1',a2='a2_1',d2='d2_2',d3='d3_2',a3='a3_2',d4='d4_2',a4='a4_2',a5='a5_2',a6='a6_1',a7='a7_1',a8='a8_3',a9='a9_1',a10='a10_1',a11='a11_1',a12='a12_1',a13='a13_2',a14='a14_3',a15='a15_2',p1='p1_9')
AL.update(json.load(open(V+'al_game2.json'))); TAKE.update(json.load(open(V+'take_game2.json')))
WHO=dict(a='arman',n='arman',d='dana',p='prev',b='q2'); B=1.
SEG=[]; EV=dict(arman=[],dana=[],prev=[],q2=[]); T={}
def parts(id,cuts):
    r=AL[TAKE[id]]; tx=r['text']; ch=r['ch']; idx=[0]
    for c in cuts: idx.append(tx.index(c))
    idx.append(len(tx)); out=[]
    for a,b in zip(idx,idx[1:]): c=[x for x in ch if a<=x[0]<b]; out.append(c)
    return tx,out,r['dur']
def say(t,id,cuts=(),gaps=()):
    # speech of the line starts at t; extra silence gaps[i] goes in before cut i. returns end of speech
    tx,ps,dur=parts(id,cuts); t0=t; T[id]=[]
    for i,c in enumerate(ps):
        a,b=c[0][1],c[-1][2]; pa=max(0,a-.14) if i==0 else (ps[i-1][-1][2]+a)/2; pb=min(dur,b+.45) if i==len(ps)-1 else (b+ps[i+1][0][1])/2
        if i: t+=(a-ps[i-1][-1][2])+gaps[i-1]*B
        SEG.append((TAKE[id],WHO[id[0]],pa,pb,t-(a-pa))); EV[WHO[id[0]]]+=[(tx[k],t+x-a,t+y-a) for k,x,y in c]; T[id].append((t,t+b-a)); t+=b-a
    T[id+'_end']=t; return t
b=lambda x:x*B
# episode 1
T['tk']=.35; t=say(1.5,'p1'); T['prev_go']=t+.05; T['arr_go']=T['prev_go']+.9
t=say(T['arr_go']+2.5,'a1',['Ақыры','Менің','Он бес'],[.05,.2,.25]); t=say(t+.3,'d1',['Сейітов...','Стандарт'],[1.2,.25]); T['pass_go']=t-.6
t=say(t+.45,'a2',['Тезірек'],[.8]); t=say(t+1.5,'d2'); T['type_end']=t+2.0
# episode 2
t=say(T['type_end']+.3,'d3',['Тазалау','Шамамен'],[.15,.15]); t=say(t+.3,'a3',['Мен сіз'],[.2]); t=say(t+.35,'d4',['Бір минут'],[.1]); T['dana_go']=t+.15
T['alone']=T['dana_go']+2.6; t=say(T['alone']+1.0,'a4',['Маған','Құжат','Ал мен'],[.45,.3,.35]); t=say(t+.45,'n1',['басқа'],[.1]); T['quiet1']=t
t=say(t+1.2,'a5'); T['P1']=t+.1; T['H1']=t+1.2
# episode 3
t=say(T['H1']+.3,'a6',['Маған сөз'],[.1]); t=say(t+.45,'a7',['Мен төрт','Бұл қандай'],[.25,.25]); T['whisper']=T['a7'][1][0]+.4; T['hips']=t+.2
t=say(t+1.5,'a8',['ақшасын','хабарл','бәрін','Сонда','Мен бе'],[.03,.03,.08,.3,.25]); t=say(t+.7,'n2',['ал мен'],[.15]); t=say(t+.9,'a9',['Қазір'],[.1]); T['a9e']=t
t=say(t+1.5,'a10',['Сізге'],[.15]); T['P2']=t+.1; T['H2']=t+1.2
# episode 4
t=say(T['H2']+1.0,'a11',['Жарайды'],[.25]); T['rub']=t+.15; t=say(t+2.3,'a12',['Мен бұл'],[.3]); t=say(t+.8,'a13',['Маған'],[.3]); T['lounge_look']=t+.35
t=say(t+1.7,'a14'); T['P3']=t+.1; T['H3']=t+1.2
t=say(T['H3']+.5,'a15',['Анда','Бөлме'],[.2,.25]); T['leave']=t+.15
# the second guest: Dana comes back, he walks up to the desk
T['back']=T['leave']+3.2; T['go2']=T['leave']+4.6; t=say(T['back']+4.4,'d5',['Айтпақшы','Ертең'],[.25,.2]); t=say(t+.4,'b1',['Ерлан'],[.15]); t=say(t+.5,'b2',['Мен осы'],[.2]); t=say(t+.6,'b3',['бассейн'],[.1]); T['P4']=t+.1; T['H4']=t+4
if __name__=='__main__':
    f=lambda s:f'{int(s//60)}:{s%60:04.1f}'
    for k in('a1','d3','a5','P1','a10','P2','a14','P3','a15','leave','d5','b1','P4'): v=T[k]; print(k,f(v if np.isscalar(v) else v[0][0]),end='  ')
    print()
