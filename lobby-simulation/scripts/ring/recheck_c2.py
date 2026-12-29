# the listener repeats short phrases in circles: compare with the best beginning of what it heard
import sys,json,glob,os,difflib,numpy as np,soundfile as sf,librosa; sys.path[:0]=['/home/user/work/case2','/home/user/what-if-videos/lobby-simulation/game']; os.environ['HF_HUB_OFFLINE']='1'
import server,re; from faster_whisper import WhisperModel; server.VOICE.asr=WhisperModel('/home/user/work/stt_kk',device='cpu',compute_type='int8',cpu_threads=3); sys.path.insert(0,'/home/user/work/case2'); import c2lines as l
N={x[0]:x[2] for p in(l.PART1,l.PART2,l.PART3,l.PART4,l.PART5,l.PART6,l.END,l.FREE) for x in p}
for i in range(1,7):
    for o in getattr(l,f'Q{i}')[1]: N[o[3]]=o[5]
nz=lambda t:re.sub(r'[^\w ]','',t.lower()).split()
V='/home/user/work/voice/c2/'; out={}
for k in sys.argv[1:]:
    r=[]
    for f in sorted(glob.glob(V+k+'_[0-9].wav')):
        x,sr=sf.read(f); h=server.VOICE.recognise(librosa.resample(x.astype('float32'),orig_sr=sr,target_sr=16000)); w=nz(h); t=' '.join(nz(N[k])); b=max((round(difflib.SequenceMatcher(None,t,' '.join(w[:n])).ratio(),2),-n) for n in range(1,len(w)+1)); r.append((b[0],os.path.basename(f)[:-4],' '.join(w[:-b[1]])))
    out[k]=max(r); print(k,'|',N[k],'|',r,flush=True)
