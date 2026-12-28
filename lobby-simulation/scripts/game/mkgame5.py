# short lines for the free talk with the second and the third guest
import sys,os,re,difflib,json; sys.path.insert(0,'/home/user/work/voice'); sys.path.insert(0,'/home/user/what-if-videos/lobby-simulation/game'); os.environ['HF_HUB_OFFLINE']='1'
N=dict(k2a=('Кешіріңіз, түсінбедім. Қайталап айтыңызшы.','E'),k2b=('Неге үндемейсіз? Жауап беріңізші.','E'),k1a=('Кешіріңіз, түсінбедім. Қайталап айтыңызшы.','W'),k1b=('Мені естіп тұрсыз ба? Жауап беріңізші.','W'),r6d=('Рахмет сізге! Мен қазір өзім барамын.','W'))
if __name__=='__main__':
    import torch,soundfile as sf,numpy as np,librosa,server; from omnivoice import OmniVoice,VoiceClonePrompt; from faster_whisper import WhisperModel
    V='/home/user/work/voice/'; m=OmniVoice.from_pretrained(server.model_folder("k2-fsa/OmniVoice"),device_map="cpu",dtype=torch.bfloat16); W=WhisperModel('/home/user/work/stt_kk',device='cpu',compute_type='int8',cpu_threads=4); nz=lambda s:re.sub(r'[^\w]','',s.lower()); P={'E':VoiceClonePrompt.load(V+'erlan.voice'),'W':VoiceClonePrompt.load(V+'aigul.voice')}; T={}
    for sd in(1,2):
        for k,(t,r) in N.items():
            if k in T and T[k][0]>=.96: continue
            torch.manual_seed(sd*17+3); x=m.generate(text=t,language='Kazakh',voice_clone_prompt=P[r],num_step=16)[0]; sf.write(V+f'kz/{k}_{sd}.wav',x,24000); y=librosa.resample(np.asarray(x,dtype='float32'),orig_sr=24000,target_sr=16000); h=''.join(p.text for p in W.transcribe(y,language='kk',beam_size=1,without_timestamps=True)[0]); q=round(difflib.SequenceMatcher(None,nz(t),nz(h)).ratio(),2); print(k,sd,round(len(x)/24000,1),'match',q,h,flush=True)
            if k not in T or q>T[k][0]: T[k]=(q,f'{k}_{sd}')
    json.dump({k:v[1] for k,v in T.items()},open(V+'take_game5.json','w')); print('done')
