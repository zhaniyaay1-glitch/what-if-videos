import sys; sys.path.insert(0,'/home/user/work/case3'); import c3lines as l; from docx import Document; from docx.shared import Pt,Cm,RGBColor; from docx.oxml.ns import qn; from docx.oxml import OxmlElement; from docx.enum.text import WD_ALIGN_PARAGRAPH
d=Document(); s=d.sections[0]; s.page_width,s.page_height=Cm(21),Cm(29.7); s.left_margin=s.right_margin=Cm(1.8); s.top_margin=s.bottom_margin=Cm(1.6); st=d.styles['Normal']; st.font.name='Calibri'; st.element.rPr.rFonts.set(qn('w:eastAsia'),'Calibri'); st.font.size=Pt(11); st.paragraph_format.space_after=Pt(4)
for k,z in(('Title',24),('Heading 1',15)): h=d.styles[k]; h.font.name='Calibri'; h.font.size=Pt(z); h.font.color.rgb=RGBColor(0x5a,0x3d,0x1e); h.element.rPr.rFonts.set(qn('w:asciiTheme'),'') if 0 else None
COL={'Асхат':'8a2f3c','Нұрлан':'2f6b4f','Дана':'2f4f8a'}; W=[Cm(1.1),Cm(2.4),Cm(7.6),Cm(6.3)]; n=[0]; IDX={}
def shade(c,f): p=c._tc.get_or_add_tcPr(); e=OxmlElement('w:shd'); e.set(qn('w:val'),'clear'); e.set(qn('w:color'),'auto'); e.set(qn('w:fill'),f); p.append(e)
def cell(c,t,b=False,col=None,i=False,z=None):
    p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(2); p.paragraph_format.space_before=Pt(2); r=p.add_run(t); r.bold=b; r.italic=i
    if col: r.font.color.rgb=RGBColor.from_string(col)
    if z: r.font.size=Pt(z)
def table(rows,head=False):
    t=d.add_table(rows=0,cols=4); t.style='Table Grid'; t.autofit=False
    for r in rows:
        c=t.add_row().cells; tr=t.rows[-1]._tr.get_or_add_trPr(); e=OxmlElement('w:cantSplit'); tr.append(e)
        for x,w in zip(c,W): x.width=w
        for k,x in enumerate(r['c']): cell(x and c[k],x,b=(k==1 or r.get('b') and k==2),col=r.get('col') if k==1 else ('777777' if k==0 else '555555' if k==3 else None),z=10 if k in(0,3) else None)
        if r.get('fill'): [shade(x,r['fill']) for x in c]
    for g,w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')),W): g.set(qn('w:w'),str(int(w/635)))
    d.add_paragraph().paragraph_format.space_after=Pt(0)
def num(key): n[0]+=1; IDX[n[0]]=key; return str(n[0])
def say(L): table([dict(c=[num(x[0]),x[1],x[2],x[3]],col=COL[x[1]]) for x in L])
def quest(i,q):
    p=d.add_paragraph(); p.paragraph_format.keep_with_next=True; r=p.add_run(f'Вопрос {i}. {q[0]}'); r.bold=True; r.font.size=Pt(12); R=[]
    for k,kk,ru,key,w,a,b in q[1]: R+= [dict(c=[num('card '+key),{'A':'Хорошо','B':'Средне','C':'Плохо'}[k],kk,ru],b=True,fill={'A':'E6F2E4','B':'FBF3DC','C':'F8E3E0'}[k],col='333333'),dict(c=[num(key),'→ '+w,a,b],col=COL[w])]
    table(R)
d.add_paragraph('Кейс 3. Түнгі шу',style='Title'); d.add_paragraph('Ночной шум. Половина первого ночи, свет в лобби приглушён. Студент работает за стойкой и учится мирить двух людей и не выдавать гостей друг другу.')
p=d.add_paragraph(); [setattr(p.add_run(a),'bold',b) for a,b in(('Как проверять: ',True),('у каждой строки есть номер. Напишите, например: «14: лучше сказать …». Всё, о чём вы не напишете, я оставлю как есть.',False))]
p=d.add_paragraph(); [setattr(p.add_run(a),'bold',b) for a,b in(('Герои: ',True),('Асхат Серіков, номер 308, уставший отец, около 35 лет, в шесть утра ему в дорогу. Нұрлан, номер 309, весёлый гость с праздника, около 30 лет. Дана, старший администратор.',False))]
H=['1. Асхат жалуется в третий раз','2. «Сам пойду!»','3. Приходит Нұрлан','4. «Мы тоже заплатили»','5. Оба у стойки','6. Решение для двоих']
for i,(h,P,Q) in enumerate(zip(H,(l.PART1,l.PART2,l.PART3,l.PART4,l.PART5,l.PART6),(l.Q1,l.Q2,l.Q3,l.Q4,l.Q5,l.Q6)),1): d.add_heading(h,1); say(P); quest(i,Q)
d.add_heading('7. Три финала',1); d.add_paragraph('Хороший: соседи пожимают друг другу руки. Средний: Асхат уезжает в другой отель. Плохой: начинается ссора, и Дана зовёт охрану (драки нет, экран темнеет).'); table([dict(c=[num(k),w,a,b+f'  ({t})'],col=COL[w]) for k,w,a,b,t in l.END])
d.add_heading('8. Дополнительные фразы для «Еркін сөйлесу»',1); d.add_paragraph('Из них и из реплик выше AI выбирает самый подходящий ответ на слова студента.'); say(l.FREE)
d.save('/home/user/work/case3/Case3_Tungi_shu.docx'); import json; json.dump(IDX,open('/home/user/work/case3/numbers.json','w'),ensure_ascii=False); print(n[0],'numbered lines')
