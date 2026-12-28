# voices: the third guest (a woman with a voice of her own), and ready answers for the free talk without a paid AI
import sys,time,os,re,difflib,json; sys.path.insert(0,'/home/user/work/voice'); sys.path.insert(0,'/home/user/what-if-videos/lobby-simulation/game'); os.environ['HF_HUB_OFFLINE']='1'
N=dict(
 w1=('Сәлеметсіз бе! Осында әпкем тұрады, аты Сәуле Ахметова.','W'),w2=('Екі сағаттан бері телефонын көтермейді. Қатты алаңдап тұрмын.','W'),w3=('Өтінемін, оның бөлме нөмірін айтыңызшы. Өзім барып көрейін.','W'),
 r6a=('Дұрыс айтасыз, ереже ғой. Онда тезірек қоңырау шалыңызшы.','W'),r6b=('Мен бөгде адам емеспін, туған сіңлісімін! Неге сенбейсіз?','W'),r6c=('Үш жүз он екінші ме? Рахмет, мен кеттім!','W'),
 w4=('Ал егер ол тұтқаны көтермесе ше? Оған бірдеңе болып қалса, не істейміз?','W'),r7a=('Құдайға шүкір! Сізге үлкен рахмет. Мен осында күтемін.','W'),r7b=('Сізге бәрібір екен ғой. Мен басшылығыңызға шағымданамын. Сау болыңыз.','W'),
 d6=('Сәуле ханым жауап берді. Ұйықтап қалған екен, қазір төмен түседі.','d4'),d7=('Бұлай болмайды. Қонақтың бөлме нөмірін ешкімге айтпаймыз, бұл оның қауіпсіздігі үшін.','d4'),
 f1=('Сәлеметсіз бе. Бөлмем қашан дайын болады?','a3'),f2=('Жарайды, кешірімді қабылдадым. Енді не істейміз?','a12'),f3=('Түсінгеніңізге рахмет. Бірақ маған нақты көмек керек.','a12'),f4=('Жақсы, тыныш жер болса, жұмысымды бастай беремін.','a13'),
 f5=('Шай болса, жақсы болар еді. Жолдан шаршап келдім.','a12'),f6=('Интернет керек еді. Ертеңге құжаттарымды дайындаймын.','a13'),f7=('Жеңілдік жасасаңыздар, бұл әділ болады.','a13'),f8=('Жақсы, менеджермен сөйлесейін.','a13'),
 f9=('Нақты уақытын айтқаныңыз дұрыс болды. Бірақ бұдан артық кешікпесін.','a12'),f10=('Басқа бөлме болса, қазір кіре берейін.','a13'),f11=('Маған себеп емес, бөлме керек.','a3'),f12=('Мен сабырлымын! Тек маған бөлмемді беріңіз.','a7'),
 f13=('Күте беруден шаршадым. Қанша күтемін?','a3'),f14=('Сонда маған кім көмектеседі?','a3'),f15=('Білмесеңіз, білетін адамды шақырыңыз.','a3'),f16=('Қонақпен осылай сөйлесуге бола ма? Бұл сыйламаушылық!','a7'),
 f17=('Неге үндемейсіз? Мен жауап күтіп тұрмын.','a3'),f18=('Маған демалып, жұмыс істейтін тыныш жер керек.','a12'),f19=('Жақсы. Мен сізге сенемін, бірақ ұзаққа созбаңыз.','a13'),f20=('Кешіріңіз, түсінбедім. Қайталап айтыңызшы.','a12'),
 f21=('Оны қоя тұрыңыз. Менің бөлмем не болады?','a3'),f22=('Жақсы, тексеріп беріңіз. Мен осында тұрмын.','a12'),f23=('Жарайды, сізге сендім. Бөлме дайын болғанша анда отырамын.','a13'),
 g1=('Өкінішке қарай, қазір басқа бос бөлме жоқ.','d4'),g2=('Тазалау қызметі қазір сол бөлмеде. Жарты сағатта дайын болады.','d4'),g3=('Иә, тыныш жерде бос үстел бар. Қазір дайындап берейін.','d4'),g4=('Жақсы, менеджерге қазір хабарласамын.','d4'),g5=('Шай мен кофені қазір әкеліп береді.','d4'),g6=('Жақсы. Қонаққа нақты уақыт пен ыңғайлы орын ұсынайық.','d4'))
if __name__=='__main__':
    import torch,soundfile as sf,numpy as np,librosa,server; from lines import L; from omnivoice import OmniVoice; from faster_whisper import WhisperModel
    torch.set_num_threads(4); D={i:(w,kk,ru) for i,w,kk,ru,d in L}; V='/home/user/work/voice/'; m=OmniVoice.from_pretrained(server.model_folder("k2-fsa/OmniVoice"),device_map="cpu",dtype=torch.bfloat16); W=WhisperModel('/home/user/work/stt_kk',device='cpu',compute_type='int8',cpu_threads=4); nz=lambda s:re.sub(r'[^\w]','',s.lower())
    def check(x,t): y=librosa.resample(np.asarray(x,dtype='float32'),orig_sr=24000,target_sr=16000); h=''.join(p.text for p in W.transcribe(y,language='kk',beam_size=1,without_timestamps=True)[0]); f=librosa.pyin(y,fmin=65,fmax=400,sr=16000)[0]; return round(difflib.SequenceMatcher(None,nz(t),nz(h)).ratio(),2),float(np.nanmedian(f).round()),h.strip()
    ref='Сәлеметсіз бе! Осында әпкем тұрады, аты Сәуле Ахметова. Екі сағаттан бері телефонын көтермейді.'; best=None
    for s,ins in((1,'female, middle-aged, moderate pitch'),(2,'female, middle-aged, low pitch'),(3,'female, young adult, moderate pitch')):
        torch.manual_seed(s); x=m.generate(text=ref,language='Kazakh',instruct=ins,num_step=20)[0]; q,f,h=check(x,ref); sf.write(V+f'ref/W{s}.wav',x,24000); sc=q-abs(f-205)/400; print('voice',s,ins,round(len(x)/24000,1),'match',q,'pitch',f,flush=True)
        if best is None or sc>best[0]: best=(sc,s)
    s=best[1]; print('chosen voice',s,flush=True); P={'W':m.create_voice_clone_prompt(ref_audio=V+f'ref/W{s}.wav',ref_text=ref)}; P['W'].save(V+'aigul.voice')
    for k in('a3','a7','a12','a13','d4'): P[k]=m.create_voice_clone_prompt(ref_audio=V+f'ref/{k}.wav',ref_text=D[k][2])
    T={}
    for sd in(1,2,3):
        for k,(t,r) in N.items():
            if k in T and T[k][0]>=.96: continue
            torch.manual_seed(sd*17+3); x=m.generate(text=t,language='Kazakh',voice_clone_prompt=P[r],num_step=16)[0]; q,f,h=check(x,t); sf.write(V+f'kz/{k}_{sd}.wav',x,24000); print(k,sd,round(len(x)/24000,1),'match',q,'pitch',f,h if q<.96 else '',flush=True)
            if k not in T or q>T[k][0]: T[k]=(q,f'{k}_{sd}')
        json.dump({k:v[1] for k,v in T.items()},open(V+'take_game3.json','w'))
    print('done',T)
