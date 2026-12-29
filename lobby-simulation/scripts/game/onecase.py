# the copy for the link with the first case only: no case menu, none of the files of the second case
import re,sys,shutil,os
O=sys.argv[1]; p=O+'/index.html'; s=open(p,encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
s,n=re.subn(r'\n<a class="case" data-case="ring".*?</a>','',s,flags=re.S); assert n==1
r(",ring:'Жоғалған сақина'",""); r("c=p.get('case'),","c='checkin',"); r('<a id="back" href="./">← Басқа кейс</a>',''); r("$('back').href=url('');","")
open(p,'w',encoding='utf-8').write(s)
p=O+'/main.js'; s=open(p,encoding='utf-8').read(); r("P.get('case')||'checkin'","'checkin'"); open(p,'w',encoding='utf-8').write(s)
for x in ['data/ring','snd/ring']: shutil.rmtree(O+'/'+x)
for x in ['ring.js','stage.js','case2.webp']:
    if os.path.exists(O+'/'+x): os.remove(O+'/'+x)
bad=[os.path.relpath(os.path.join(d,f),O) for d,_,F in os.walk(O) for f in F if f.endswith(('.js','.html','.json')) and 'lib' not in d and re.search('сақина|Гүлнар|Мадина',open(os.path.join(d,f),encoding='utf-8',errors='ignore').read())]
print('first case only; words of the second case left in:',bad); sys.exit(1 if bad else 0)
