# packs the voices of the new lines: data/extra.json (who, text, letters in time) and snd/x/*.ogg. Run with venv-omni
import sys,os,json,subprocess,numpy as np,soundfile as sf; from concurrent.futures import ThreadPoolExecutor
W='/home/user/work/'; sys.path.insert(0,W+'extra'); import xlines as l; V=W+'voice/x/'; O=W+'game/web/snd/x/'; os.makedirs(O,exist_ok=True)
N={x[0]:x for L in(*l.HINT.values(),l.TOUCH) for x in L}; tk={k:v[1] for k,v in json.load(open(V+'take.json')).items()}; al=json.load(open(V+'al.json')); assert set(N)==set(tk),set(N)^set(tk)
json.dump({k:dict(who=N[k][1],text=N[k][2],dur=round(al[t]['dur'],3),letters=[[al[t]['text'][i],a,b] for i,a,b in al[t]['ch']]) for k,t in tk.items()},open(W+'game/web/data/extra.json','w'),ensure_ascii=False)
def one(k):
    lv=-3 if k[0]=='h' else 1 if k.endswith('_t3') or k=='dana_stop' else -.5
    y,sr=sf.read(V+tk[k]+'.wav'); e=np.convolve(y**2,np.ones(1200)/1200,'same'); y=y/np.sqrt((y[e>e.max()*.02]**2).mean())*.11*10**(lv/20); y=np.tanh(y/.95)*.95; f=f'/tmp/vx_{k}.wav'; sf.write(f,y,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af','highpass=f=75'+(',rubberband=pitch=0.9:formant=preserved:pitchq=quality' if N[k][1]=='Гүлнар' else ''),'-c:a','libopus','-b:a','72k',O+k+'.ogg'],check=True); os.remove(f)
list(ThreadPoolExecutor(3).map(one,tk)); print('voices',len(os.listdir(O)),round(sum(os.path.getsize(O+f) for f in os.listdir(O))/1e6,2),'MB')
