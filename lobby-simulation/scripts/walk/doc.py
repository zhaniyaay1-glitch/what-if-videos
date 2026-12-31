import sys; sys.path.insert(0,'/home/user/work/extra'); import xlines as l; src=open('/home/user/work/case3/doc.py').read().split('\n')
exec('\n'.join(x for x in src[:21] if 'c3lines' not in x).replace('import c3lines as l;','')) if 0 else None
from docx import Document; from docx.shared import Pt,Cm,RGBColor; from docx.oxml.ns import qn; from docx.oxml import OxmlElement; import json
i0=next(i for i,x in enumerate(src) if x.startswith('d=Document()')); i1=next(i for i,x in enumerate(src) if x.startswith('def quest')); exec('\n'.join(src[i0:i1]))
COL.update({'Арман':'7a4a1e','Ерлан':'2f6b4f','Сестра':'8a2f3c','Мадина':'8a2f3c','Гүлнар':'2f6b4f','':'333333'}); W[:]=[Cm(1.1),Cm(2.1),Cm(7.4),Cm(6.8)]
def rows(L): table([dict(c=[num(k),w or 'текст',a,b+(f'  ({t})' if t else '')],col=COL[w]) for k,w,a,b,t in L])
d.add_paragraph('Новые фразы для всех трёх кейсов',style='Title'); d.add_paragraph('Подсказки Даны после неправильного ответа, слова людей, если студент их трогает или бьёт, и надписи меню.')
p=d.add_paragraph(); [setattr(p.add_run(a),'bold',b) for a,b in(('Как проверять: ',True),('у каждой строки есть номер. Напишите, например: «14: лучше сказать …». Всё, о чём вы не напишете, я оставлю как есть.',False))]
d.add_heading('1. Подсказки Даны',1); d.add_paragraph('Гость сначала реагирует на неправильный ответ, потом Дана подсказывает, и студент отвечает ещё раз. Если Дана в этот момент не у стойки, она говорит по рации.')
for k,t in((1,'Кейс 1. Тіркеудің кешігуі'),(2,'Кейс 2. Жоғалған сақина'),(3,'Кейс 3. Түнгі шу')): q=d.add_paragraph(); q.paragraph_format.keep_with_next=True; r=q.add_run(t); r.bold=True; r.font.size=Pt(12); rows(l.HINT[k])
d.add_heading('2. Если студент трогает или бьёт людей',1); d.add_paragraph('Человек отходит на шаг и говорит одну из этих фраз. Удар и лишние прикосновения снижают оценку.'); rows(l.TOUCH)
d.add_heading('3. Надписи',1); rows(l.TEXT)
d.save('/home/user/work/extra/Zhana_frazalar.docx'); json.dump(IDX,open('/home/user/work/extra/numbers.json','w'),ensure_ascii=False); print(n[0],'lines')
