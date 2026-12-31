# voices of the new lines: everybody keeps the voice of the game
import sys,os,re,difflib,json; sys.path[:0]=['/home/user/work/voice','/home/user/what-if-videos/lobby-simulation/game','/home/user/work/extra']; os.environ['HF_HUB_OFFLINE']='1'
import xlines as l
N={x[0]:(x[2].replace('«','').replace('»',''),x[1]) for L in(*l.HINT.values(),l.TOUCH) for x in L}
FAST=[k for k in N if k.endswith('_t3')]+['dana_stop','nurlan_t2','arman_t2','madina_t2','askhat_t2']; G='/home/user/what-if-videos/lobby-simulation/game/ref/'; V='/home/user/work/voice/'; O=V+'x/'
VO={'Арман':G+'arman.voice','Дана':G+'dana.voice','Ерлан':V+'erlan.voice','Сестра':V+'aigul.voice','Мадина':V+'c2/Мадина.voice','Гүлнар':V+'c2/Гүлнар.voice','Асхат':V+'c3/Асхат.voice','Нұрлан':V+'c3/Нұрлан.voice'}
if __name__=='__main__':
    import torch,soundfile as sf,numpy as np,librosa,server; from omnivoice import OmniVoice,VoiceClonePrompt; from faster_whisper import WhisperModel; torch.set_num_threads(4); os.makedirs(O,exist_ok=True); print({k:os.path.exists(v) for k,v in VO.items()},flush=True)
    m=OmniVoice.from_pretrained(server.model_folder("k2-fsa/OmniVoice"),device_map="cpu",dtype=torch.bfloat16); W=WhisperModel('/home/user/work/stt_kk',device='cpu',compute_type='int8',cpu_threads=4); server.VOICE.asr=W; nz=lambda s:re.sub(r'[^\w]','',s.lower())
    def check(x,t): y=librosa.resample(np.asarray(x,dtype='float32'),orig_sr=24000,target_sr=16000); h=server.VOICE.recognise(y); f=librosa.pyin(y,fmin=65,fmax=400,sr=16000)[0]; w=h.split(); q,n=max((round(difflib.SequenceMatcher(None,nz(t),nz(' '.join(w[:n]))).ratio(),2),-n) for n in range(1,len(w)+1)) if w else (0,0); return q,float(np.nanmedian(f).round()),' '.join(w[:-n])
    P={k:VoiceClonePrompt.load(v) for k,v in VO.items()}; T=json.load(open(O+'take.json')) if os.path.exists(O+'take.json') else {}; only=sys.argv[1:]
    for sd in(1,2,3,4):
        for k,(t,w) in N.items():
            if only and k not in only or k in T and (T[k][0]>=.96 or T[k][2]>=sd): continue
            torch.manual_seed(sd*17+3); x=m.generate(text=t,language='Kazakh',voice_clone_prompt=P[w],num_step=16,speed=1.1 if k in FAST else 1.)[0]; q,f,h=check(x,t); sf.write(O+f'{k}_{sd}.wav',x,24000); print(k,sd,w,round(len(x)/24000,1),'match',q,'pitch',f,h if q<.96 else '',flush=True)
            if k not in T or q>T[k][0]: T[k]=(q,f'{k}_{sd}',sd)
            else: T[k]=(T[k][0],T[k][1],sd)
            json.dump(T,open(O+'take.json','w'))
    print('done',flush=True)
