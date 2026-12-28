# everything the web page needs for the free talk without a computer: rules, prompts and recorded lines, taken from the program for the computer
import sys,json,shutil,os; G='/home/user/what-if-videos/lobby-simulation/game/'; W='/home/user/work/game/web/'; sys.path.insert(0,G); import ready_talk as r, server as s
L=json.load(open(G+'ref/talk/talk.json')); os.makedirs(W+'talk',exist_ok=True)
for f in os.listdir(W+'talk'): os.remove(W+'talk/'+f)
for k in L: shutil.copy(G+f'ref/talk/{k}.ogg',W+f'talk/{k}.ogg')
json.dump(dict(lines=L,words=r.WORDS,order=r.ORDER,all=r.ORDER_ALL,say={k:[v[0],v[1]] for k,v in r.SAY.items()},good=sorted(r.GOOD),dana=r.DANA,choice={str(q):v for q,v in r.CHOICE.items()},plain=[''.join(chr(k) for k in r.PLAIN),''.join(chr(v) for v in r.PLAIN.values())],
 ai=dict(model=s.CONFIG['model'],effort=s.CONFIG['effort'],turns=s.CONFIG['max_turns'],scene=s.SCENE+s.PICK+'\n'.join(f"{k} ({s.READY.who(k)}): {v['text']}" for k,v in L.items()),opening=s.OPENING,feedback=s.FEEDBACK,ways=s.WAYS,way={str(k):v for k,v in s.WAY.items()},ends=s.ENDS)),open(W+'data/talk.json','w'),ensure_ascii=False); print(len(L),'lines',round(os.path.getsize(W+'data/talk.json')/1e3),'KB, sounds',round(sum(os.path.getsize(W+'talk/'+f) for f in os.listdir(W+'talk'))/1e6,2),'MB')
