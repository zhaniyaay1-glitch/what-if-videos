# voices of case 2: Мадина (guest) and Гүлнар (housekeeper) get voices of their own, Дана keeps hers
import sys,os,re,difflib,json; sys.path[:0]=['/home/user/work/voice','/home/user/what-if-videos/lobby-simulation/game','/home/user/work/case2']; os.environ['HF_HUB_OFFLINE']='1'
import c2lines as l
N={x[0]:(x[2],x[1]) for p in(l.PART1,l.PART2,l.PART3,l.PART4,l.PART5,l.PART6,l.END,l.FREE) for x in p}; N.update({o[3]:(o[5],o[4]) for q in(l.Q1,l.Q2,l.Q3,l.Q4,l.Q5,l.Q6) for o in q[1]})
# how fast a line is said: excited lines quicker, sad and ashamed ones slower
FAST='m1 m4 m6 m7 m8 m9 r1b r1c r2b r2c r4b r5c e4 a6 a7 a8 a9 a10 a15 a16 a18'.split(); SLOW='m3 m10 r1a r5a e1 g3 g5 r3b r3c r6c b7 b9 b10 a13 a14 e2'.split()
if __name__=='__main__':
    import torch,soundfile as sf,numpy as np,librosa,server; from omnivoice import OmniVoice,VoiceClonePrompt; from faster_whisper import WhisperModel; torch.set_num_threads(4); V='/home/user/work/voice/'; O=V+'c2/'; os.makedirs(O,exist_ok=True)
    m=OmniVoice.from_pretrained(server.model_folder("k2-fsa/OmniVoice"),device_map="cpu",dtype=torch.bfloat16); W=WhisperModel('/home/user/work/stt_kk',device='cpu',compute_type='int8',cpu_threads=4); server.VOICE.asr=W; nz=lambda s:re.sub(r'[^\w]','',s.lower())
    def check(x,t): y=librosa.resample(np.asarray(x,dtype='float32'),orig_sr=24000,target_sr=16000); h=server.VOICE.recognise(y); f=librosa.pyin(y,fmin=65,fmax=400,sr=16000)[0]; return round(difflib.SequenceMatcher(None,nz(t),nz(h)).ratio(),2),float(np.nanmedian(f).round()),h
    P={}
    for who,ref,opts,aim in(('Мадина','Алтын сақинам жоғалды. Ол маған анамнан қалған. Кеше кешке үстелде жатқан, бүгін таңертең жоқ!',['female, middle-aged, moderate pitch','female, young adult, moderate pitch','female, middle-aged, low pitch'],222),('Гүлнар','Мен мұнда он жыл істеймін, қызым. Ешқашан біреудің затын алған емеспін. Тексеріңіздер, жасыратын ештеңем жоқ.',['female, elderly, low pitch','female, middle-aged, low pitch','female, elderly, moderate pitch'],192)):
        f=O+who+'.voice'
        if os.path.exists(f): P[who]=VoiceClonePrompt.load(f); continue
        best=None
        for s,ins in enumerate(opts,11):
            for k in(0,1):
                torch.manual_seed(s*7+k*100); x=m.generate(text=ref,language='Kazakh',instruct=ins,num_step=20)[0]; q,p,h=check(x,ref); sc=q-abs(p-aim)/250; print('voice',who,ins,k,'match',q,'pitch',p,flush=True); sf.write(O+f'ref_{who}_{s}_{k}.wav',x,24000)
                if best is None or sc>best[0]: best=(sc,O+f'ref_{who}_{s}_{k}.wav',ins,p)
        print('chosen',who,best,flush=True); P[who]=m.create_voice_clone_prompt(ref_audio=best[1],ref_text=ref); P[who].save(f)
    P['Дана']=VoiceClonePrompt.load('/home/user/what-if-videos/lobby-simulation/game/ref/dana.voice')
    T=json.load(open(O+'take.json')) if os.path.exists(O+'take.json') else {}
    for sd in(1,2,3):
        for k,(t,w) in N.items():
            if k in T and (T[k][0]>=.96 or T[k][2]>=sd): continue
            torch.manual_seed(sd*17+3); sp=1.1 if k in FAST else .93 if k in SLOW else 1.; x=m.generate(text=t,language='Kazakh',voice_clone_prompt=P[w],num_step=16,speed=sp)[0]; q,f,h=check(x,t); sf.write(O+f'{k}_{sd}.wav',x,24000); print(k,sd,w,round(len(x)/24000,1),'match',q,'pitch',f,h if q<.96 else '',flush=True)
            if k not in T or q>T[k][0]: T[k]=(q,f'{k}_{sd}',sd)
            else: T[k]=(T[k][0],T[k][1],sd)
            json.dump(T,open(O+'take.json','w'))
    print('done',flush=True)
