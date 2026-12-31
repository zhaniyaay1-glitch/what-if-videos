import fs from 'fs'; import {Talk,ending,marks,script} from './web/stage.js'; const D=JSON.parse(fs.readFileSync('/home/user/work/game/web/data/ring/talk.json','utf8')); let ok=0,no=0; const T=(q,said,want)=>{const t=new Talk(D),a=t.rules(q,said),g=a.way||a.line; if([].concat(want).includes(g))ok++; else{no++;console.log(`  stage ${q}: «${said}» -> ${g}, expected ${want}`);}};
// the card texts themselves must be understood as their own way
for(const q of D.q)for(const o of q.options)T(q.id,o.text,o.id);
const L=`1|Сізді түсінемін, қазір көмектесеміз|A
1|Мазаланбаңыз, міндетті түрде табамыз|A
1|Кешіріңіз, қазір анықтаймыз|A
1|Бөлмеңізді жақсылап қарадыңыз ба|B
1|Мүмкін ұмытып кеткен шығарсыз|B
1|Бұл біздің кінәміз емес|C
1|Мен ештеңе істей алмаймын|C
1|Сейфке салу керек еді|C
1|Білмеймін|C
1|Сақина қандай еді?|a2
1|Соңғы рет қайда қойдыңыз?|a4
1|Сейфке салдыңыз ба?|a4
1|Сөмкеңізді қарадыңыз ба?|a5
1|Күзетке хабарлаймын|c3
1|Камераны сұратамыз|c1
1|Отырыңызшы, су ішесіз бе|c4
1|Ауа райы керемет|a17
1||a18
2|Біз дәлелсіз ешкімді кінәламаймыз|A
2|Алдымен бәрін анықтап алайық|A
2|Ол сақинаны ұрлаған жоқ шығар|A
2|Жарайды, қазір келеді|B
2|Қазір шақырамын|B
2|Иә, ол ұрлаған болуы мүмкін|C
2|Дұрыс айтасыз, сол алған|C
2|Гүлнар апай ұзақ істей ме?|c5
2|Полиция шақырайын ба|B,a16
3|Иә, мен сізге сенемін|A
3|Уайымдамаңыз, айтып беріңіз|A
3|Ешкім сізді кінәлап жатқан жоқ|A
3|Білмеймін, көреміз|B
3|Кейін анықтаймыз|B
3|Шындықты айтыңыз|C
3|Сақинаны қайтарып беріңіз|C
3|Бөлмеге сағат нешеде кірдіңіз?|b1,A
3|Үстелде не жатты?|b2
3||b12
4|Камераны тексереміз|A
4|Полиция шақырамыз|A
4|Күзетті шақырып, жазып аламыз|A
4|Сабыр етіңіздер|B
4|Қазір бірдеңе ойланамыз|B
4|Сөмкеңізді көрсетіңіз|C
4|Қалтаңызды тексерейік|C
5|Анаңыздың сақинасы табылғанына қуаныштымын|A
5|Міне, сақинаңыз|B
5|Мінекей, енді ұқыпты болыңыз|B
5|Өзіңіз ұмытып кетіпсіз ғой|C
5|Бекер айыптадыңыз|C
6|Кешіріңіз, Гүлнар апай|A
6|Ренжімеңізші, кешіріңізші бізді|A
6|Сіз адал адамсыз|A
6|Жұмысыңызды жалғастырыңыз|B
6|Бара беріңіз|B
6|Ренжімеңіз|C
6|Ештеңе етпейді ғой, ұмытыңыз|C
6|Мен жұмыстан шығарылмайсыз деп айтамын|b9,B`; for(const x of L.split('\n')){const [q,s,w]=x.split('|');T(+q,s,w.split(','));}
// the whole talk always comes to an end, whatever is said
for(let k=0;k<400;k++){const t=new Talk(D),W={},log=[];for(const q of D.q){let n=0;for(;;){const s=k%7==0?'':['Ауа райы','Сақина қандай еді?','Қашан шықтыңыз?','Камера бар ма?',...q.options.map(o=>o.text)][Math.floor(Math.random()*7)];const a=await t.turn(q.id,s);if(++n>4){no++;console.log('endless',q.id);break;}if(!D.lines[a.line]||a.who===undefined){no++;console.log('no line',a);}if(a.way){W[q.id]=a.way;log.push({type:'answer',q:q.id,choice:a.way,heard:s});break;}log.push({type:'talk',heard:s,line:a.line,who:a.who,say:a.text,brain:'ready'});}}const m=marks(D,log);if(!(m.score>=1&&m.score<=10&&m.advice&&m.bad.length<=3)||!['eg','em','eb'].includes(ending(D,W))||!script(D,log)){no++;console.log('bad mark',m);}else ok++;}
const M=s=>marks(D,[...s].map((c,i)=>({type:'answer',q:i+1,choice:c}))).score,E=s=>ending(D,Object.fromEntries([...s].map((c,i)=>[i+1,c])));console.log('marks',{AAAAAA:M('AAAAAA'),AABAAB:M('AABAAB'),BBBBBB:M('BBBBBB'),AACAAA:M('AACAAA'),CCCCCC:M('CCCCCC')},'ends',{AAAAAA:E('AAAAAA'),BBBBBB:E('BBBBBB'),AAAACA:E('AAAACA'),CCCAAA:E('CCCAAA'),ACAAAA:E('ACAAAA')});
// the AI's answers are taken only from the allowed lines; a broken AI leaves the rules in charge
{const t=new Talk(D,async(s,m,f)=>[{line:f.properties.line.enum[1]},[{type:'text',text:'{}'}]]),a=await t.turn(1,'бірдеңе');a.way=='B'&&a.brain=='ai'?ok++:(no++,console.log('ai',a));const u=new Talk(D,async()=>{throw new Error('down');});console.warn=()=>{};const b=await u.turn(1,'Сізді түсінемін');b.way=='A'&&b.brain=='ready'?ok++:(no++,console.log('fallback',b));const v=new Talk(D,async()=>[{line:'zz'},[]]),c=await v.turn(2,'Қазір шақырамын');c.way=='B'?ok++:(no++,console.log('unknown',c));}
console.log(ok,'right',no,'wrong');
