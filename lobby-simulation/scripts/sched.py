# where every line sits in time. B stretches the silent beats
import json,numpy as np,soundfile as sf,os
V='/home/user/work/voice/'; AL=json.load(open(V+'al_main.json')); 
if os.path.exists(V+'al_p1.json'): AL.update(json.load(open(V+'al_p1.json')))
TAKE=dict(a1='a1_2',d1='d1_1',a2='a2_1',d2='d2_2',d3='d3_2',a3='a3_2',d4='d4_2',a4='a4_2',a5='a5_2',a6='a6_1',a7='a7_1',a8='a8_3',a9='a9_1',a10='a10_1',a11='a11_1',a12='a12_1',a13='a13_2',a14='a14_3',a15='a15_2',p1='p1_9')
WHO=dict(a='arman',d='dana',p='prev'); B=1.95
SEG=[]; EV=dict(arman=[],dana=[],prev=[]); T={}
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
t=say(5.2,'p1'); T['prev_go']=t+.5; T['arr_go']=T['prev_go']+1.9
t=T['arr_go']+b(3.3); t=say(t,'a1',['Ақыры','Менің','Он бес'],[.1,.35,.4])
t=say(t+b(.7),'d1',['Сейітов...','Стандарт'],[2.6,.5]); T['pass_go']=t-.6
t=say(t+b(1.1),'a2',['Тезірек'],[1.7]); t=say(t+b(4.6),'d2'); T['type_end']=t+b(5.6)
# episode 2
t=say(T['type_end']+b(1.0),'d3',['Тазалау','Шамамен'],[.3,.3]); t=say(t+b(.55),'a3',['Мен сіз'],[.35]); t=say(t+b(.8),'d4',['Бір минут'],[.2]); T['dana_go']=t+.35
T['alone']=T['dana_go']+6.2; t=T['alone']+b(6.2); t=say(t,'a4',['Маған','Құжат','Ал мен'],[1.0,.7,.8]); T['quiet1']=t
t=say(t+b(8.2),'a5'); T['P1']=t+.5; T['H1']=t+3.1
# episode 3
t=say(T['H1']+b(1.0),'a6',['Маған сөз'],[.2]); t=say(t+b(1.3),'a7',['Мен төрт','Бұл қандай'],[.5,.5]); T['whisper']=T['a7'][1][0]+.4; T['hips']=t+.6
t=say(t+b(7.0),'a8',['ақшасын','хабарл','бәрін','Сонда','Мен бе'],[.05,.05,.15,.6,.5]); t=say(t+b(4.6),'a9',['Қазір'],[.25]); T['a9e']=t
t=say(t+b(8.0),'a10',['Сізге'],[.3]); T['P2']=t+.5; T['H2']=t+3.1
# episode 4
t=say(T['H2']+b(2.6),'a11',['Жарайды'],[.5]); T['rub']=t+.3; t=say(t+b(5.6),'a12',['Мен бұл'],[.7]); t=say(t+b(4.6),'a13',['Маған'],[.7]); T['lounge_look']=t+.6
t=say(t+b(7.0),'a14'); T['P3']=t+.5; T['H3']=t+3.1
# ending
t=say(T['H3']+b(1.4),'a15',['Анда','Бөлме'],[.3,.4]); T['leave']=t+b(.8)
if __name__=='__main__':
    f=lambda s:f'{int(s//60)}:{s%60:04.1f}'
    for k in('a1','d3','a5','P1','a10','P2','a14','P3','a15','leave'): v=T[k]; print(k,f(v if np.isscalar(v) else v[0][0]),end='  ')
    print()
