# letter timings for every take: CTC forced alignment, own Viterbi
import torch,numpy as np,soundfile as sf,librosa,json,sys,glob,os
sys.path.insert(0,'/home/user/work/voice'); from lines import L
from transformers import Wav2Vec2ForCTC,AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(2); N="MahmoudAshraf/mms-300m-1130-forced-aligner"
m=Wav2Vec2ForCTC.from_pretrained(N).eval(); V=AutoTokenizer.from_pretrained(N).get_vocab()
R=dict(zip('аәбвгғдеёжзийкқлмнңоөпрстуұүфхһцшыіэ',['a','a','b','v','g','g','d','e','io','j','z','i','y','k','q','l','m','n','ng','o','o','p','r','s','t','w','u','u','f','kh','h','ts','sh','y','i','e']))|{'ч':'ch','щ':'sh','ь':'','ъ':'','ю':'iu','я':'ia'}
import os as _o; _o.chdir('/home/user/work/voice'); import mkc2; T={k:v[0] for k,v in mkc2.N.items()}
def run(f):
    i=os.path.basename(f)[:-4].rsplit('_',1)[0]; x,_=librosa.load(f,sr=16000); lp=torch.log_softmax(m(torch.tensor((x-x.mean())/(x.std()+1e-6))[None].float()).logits[0],-1).numpy(); dt=len(x)/16000/len(lp)
    toks=[];own=[]
    for k,c in enumerate(T[i].lower()):
        for r in R.get(c,''): toks.append(V[r]); own.append(k)
    bl=V.get('<blank>',0); S=[bl]
    for t in toks: S+=[t,bl]
    n=len(S); D=np.full(n,-1e9); D[0]=lp[0,S[0]]; D[1]=lp[0,S[1]]; B=np.zeros((len(lp),n),np.int8)
    for t in range(1,len(lp)):
        a=D; b=np.r_[-1e9,D[:-1]]; c=np.r_[-1e9,-1e9,D[:-2]].copy()
        for s in range(2,n):
            if S[s]==bl or S[s]==S[s-2]: c[s]=-1e9
        k=np.argmax(np.stack([a,b,c]),0); D=np.stack([a,b,c])[k,np.arange(n)]+lp[t,S]; B[t]=k
    s=n-1 if D[n-1]>D[n-2] else n-2; path=[0]*len(lp)
    for t in range(len(lp)-1,-1,-1): path[t]=s; s-=int(B[t][s])
    out={}
    for t,s in enumerate(path):
        if s%2: k=own[(s-1)//2]; a=out.setdefault(k,[t*dt,0,[]]); a[1]=(t+1)*dt; a[2].append(lp[t,S[s]])
    return dict(text=T[i],dur=len(x)/16000,ch=[[k,round(v[0],3),round(v[1],3)] for k,v in sorted(out.items())],score=round(float(np.mean([p for v in out.values() for p in v[2]])),2))
J={}
for f in sorted(sys.argv[2:]): J[os.path.basename(f)[:-4]]=r=run(f); print(os.path.basename(f),r['score'],[(T[f.split('/')[-1][:-4].rsplit('_',1)[0]][k],a) for k,a,b in r['ch'][:3]],flush=True)
json.dump(J,open(sys.argv[1],'w'),ensure_ascii=False)
