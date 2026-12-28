# ready answers for the free talk: sound, words and lip timing in one folder of the game
import json,sys,subprocess,os,numpy as np,soundfile as sf; V='/home/user/work/voice/'; O='/home/user/what-if-videos/lobby-simulation/game/ref/talk/'; os.makedirs(O,exist_ok=True)
AL={}; [AL.update(json.load(open(V+f))) for f in('al_game.json','al_game4.json','al_game6.json')]; TK={**json.load(open(V+'take_game.json')),**json.load(open(V+'take_game4.json')),**json.load(open(V+'take_game6.json'))}; J={}
LV=dict(r1c=1.5,r2c=1.5,e_angry=1.5,f12=2,f16=2.5,f15=1,f13=.5,f11=.5)
for k in['r1a','r1b','r1c','r2a','r2b','r2c','e_calm','e_angry']+[f'f{i}' for i in range(1,24)]+[f'g{i}' for i in range(1,7)]+[f'h{i}' for i in range(1,13)]+['i1','i2','i3']:
    r=AL[TK[k]]; y,sr=sf.read(V+f'kz/{TK[k]}.wav'); a=max(0,r['ch'][0][1]-.08); b=min(len(y)/sr,r['ch'][-1][2]+.35); y=y[int(a*sr):int(b*sr)]; e=np.abs(y)>.02*np.abs(y).max(); y=y/np.sqrt((y[e]**2).mean())*.1*10**(LV.get(k,0)/20); y=np.tanh(y/.95)*.95; n=int(.03*sr); y[-n:]*=np.linspace(1,0,n)
    sf.write('/tmp/t.wav',y,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/t.wav','-af','highpass=f=75','-c:a','libopus','-b:a','56k',O+k+'.ogg'],check=True); J[k]=dict(text=r['text'],seconds=round(len(y)/sr,2),letters=[[r['text'][i].lower(),round(x-a,3),round(z-a,3)] for i,x,z in r['ch']])
json.dump(J,open(O+'talk.json','w'),ensure_ascii=False); print(len(J),'answers',round(sum(os.path.getsize(O+f) for f in os.listdir(O))/1e3),'KB')
