# the copy for the link without the cases that still wait for the user's yes: no card in the menu, none of their files. Arguments: folder, case names
import re,sys,shutil,os
O=sys.argv[1]; WORDS=dict(ring='сақина|Гүлнар|Мадина',noise='Түнгі шу|Асхат|Нұрлан')
for c in sys.argv[2:]:
    p=O+'/index.html'; s=open(p,encoding='utf-8').read(); s,n=re.subn(r'\n<a class="case" data-case="%s".*?</a>'%c,'',s,flags=re.S); assert n==1; s,n=re.subn(r",%s:'[^']*'"%c,'',s); assert n==1; open(p,'w',encoding='utf-8').write(s)
    p=O+'/main.js'; s=open(p,encoding='utf-8').read(); s,n=re.subn(r",?%s:\(\)=>import\('\./%s\.js'\)"%(c,c),'',s); assert n==1; s=s.replace("STORY={,","STORY={"); open(p,'w',encoding='utf-8').write(s)
    for x in(f'data/{c}',f'snd/{c}'): shutil.rmtree(O+'/'+x)
    for x in(f'{c}.js',{'ring':'case2.webp','noise':'case3.webp'}[c]):
        if os.path.exists(O+'/'+x): os.remove(O+'/'+x)
    bad=[os.path.relpath(os.path.join(d,f),O) for d,_,F in os.walk(O) for f in F if f.endswith(('.js','.html','.json')) and 'lib' not in d and re.search(WORDS[c],open(os.path.join(d,f),encoding='utf-8',errors='ignore').read())]
    print('held back:',c,'| its words left in:',bad)
    if bad: sys.exit(1)
