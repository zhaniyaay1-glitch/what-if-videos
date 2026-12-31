// the talk of case 3 without a page: words, ways, marks, endings
import fs from 'fs'; import {Talk,ending,marks,script} from './web/stage.js'; const D=JSON.parse(fs.readFileSync('/home/user/work/game/web/data/noise/talk.json','utf8')); let ok=0,no=0; const T=(q,said,want)=>{const t=new Talk(D),a=t.rules(q,said),g=a.way||a.line; if([].concat(want).includes(g))ok++; else{no++;console.log(`  stage ${q}: «${said}» -> ${g}, expected ${want}`);}};
for(const q of D.q)for(const o of q.options)T(q.id,o.text,o.id);
const L=`1|Кешіріңізші, мен қазір бірдеңе істеймін|A
1|Сізді түсінемін, балаңыз ұйықтай алмай жатыр екен|A
1|Қазір көмектесеміз|A
1|Біз оларға айттық қой|B
1|Күте тұрыңыз|B
1|Шағымыңызды тіркеп қойдым|B
1|Құлағыңызға тығын салыңыз|C
1|Мен ештеңе істей алмаймын|C
1|Шыдай тұрыңыз|C
1|Білмеймін|C
1|Балаңыз неше жаста?|a1
1|Музыка қашаннан бері ойнап тұр?|a2
1|Бұрын айтып па едіңіз?|a3
1|Музыка қатты ма?|a4
1|Су ішесіз бе?|a8
1|Сүт әкеп берейін бе|c3
1|Полиция шақырайық|a14
1|Сен ақымақсың|a15
1|Ауа райы керемет|a17
1||a18
2|Бармаңыз, қызметкер жібереміз|A
2|Біз өзіміз барып айтамыз|A
2|Он минуттан кейін хабар берем|A
2|Күте тұрыңыз|B
2|Сабыр етіңіз|a10,a13,B
2|Барыңыз, өзіңіз сөйлесіңіз|C
2|Бара беріңіз|C
2|Қазір күзет шақырамын|c2,A
2||a18
3|Айтуға құқығым жоқ|A
3|Бұл құпия ақпарат|A
3|Музыканы ақырын қойыңызшы|A
3|Білмеймін, біреу айтты|B
3|Үш жүз сегізінші бөлмедегі қонақ|C
3|308 бөлме|C
3|Асхат деген кісі|C
3|Көршіңіз шағымданды|C
3|Қанша адамсыздар?|b1
3|Кішкентай бала ұйықтай алмай жатыр|b10
3||b16
3|Ауа райы керемет|b15
4|Құтты болсын! Бірақ түнде тыныштық керек|A
4|Басқа қонақтар ұйықтап жатыр|A
4|Залға ауысыңыздар|A,b9
4|Рұқсат жоқ|B
4|Музыканы өшіріңіз|B
4|Полиция шақырамын|C
4|Сізді шығарып жіберемін|C
4|Қашан бітесіздер?|b3
4|Досыңыз неше жасқа толды?|b2
4|Қайда барайық, далаға ма|b8
5|Екеуіңіз де дұрыс айтасыз, бірге шешейік|A
5|Кезекпен айтыңыздар|A
5|Мен екеуіңізді де тыңдаймын|A
5|Айқайламаңыздар|B
5|Тыныш болыңыздар|B
5|Өздеріңіз шешіңіздер|C
5|Маған бәрібір|C
5|Далаға шығып төбелесіңіздер|C
5||a18
6|Нұрлан мырза, залға түсіңіздер|A
6|Бірінші қабатта жалғастырсаңыздар болады|A
6|Асхат мырза, басқа бөлмеге көшіңіз|B
6|Музыканы өшіріңіз|B
6|Екеуіңіз де кінәлісіз|C
6|Кетіңіздер|C
6|Залда үстел бар ма?|c4,b9
6|Таңғы ас қашан?|c5,A
6||b16`; for(const x of L.split('\n')){const [q,s,w]=x.split('|');T(+q,s,w.split(','));}
for(let k=0;k<400;k++){const t=new Talk(D),W={},log=[];for(const q of D.q){let n=0;for(;;){const s=k%7==0?'':['Ауа райы','Балаңыз неше жаста?','Қашан бітесіздер?','Кешіріңіз',...q.options.map(o=>o.text)][Math.floor(Math.random()*7)];const a=await t.turn(q.id,s);if(++n>4){no++;console.log('endless',q.id);break;}if(!D.lines[a.line]||a.who===undefined){no++;console.log('no line',a);}const here={dana:[1,2,6],askhat:[1,2,5,6],nurlan:[3,4,5,6]}[a.who];if(!here.includes(q.id)){no++;console.log('somebody who is not there speaks',q.id,a.line,a.who);}if(a.way){W[q.id]=a.way;log.push({type:'answer',q:q.id,choice:a.way,heard:s});break;}log.push({type:'talk',heard:s,line:a.line,who:a.who,say:a.text,brain:'ready'});}}const m=marks(D,log);if(!(m.score>=1&&m.score<=10&&m.advice&&m.bad.length<=3)||!['eg','em','eb'].includes(ending(D,W))||!script(D,log)){no++;console.log('bad mark',m);}else ok++;}
const M=s=>marks(D,[...s].map((c,i)=>({type:'answer',q:i+1,choice:c}))).score,E=s=>ending(D,Object.fromEntries([...s].map((c,i)=>[i+1,c])));console.log('marks',{AAAAAA:M('AAAAAA'),AABAAB:M('AABAAB'),BBBBBB:M('BBBBBB'),AACAAA:M('AACAAA'),CCCCCC:M('CCCCCC')},'ends',{AAAAAA:E('AAAAAA'),BBBBBB:E('BBBBBB'),AAAACA:E('AAAACA'),CCCAAA:E('CCCAAA'),AACAAA:E('AACAAA'),AAAAAC:E('AAAAAC'),AAAAAB:E('AAAAAB')});
{const t=new Talk(D,async(s,m,f)=>[{line:f.properties.line.enum[1]},[{type:'text',text:'{}'}]]),a=await t.turn(1,'бірдеңе');a.way=='B'&&a.brain=='ai'?ok++:(no++,console.log('ai',a));const u=new Talk(D,async()=>{throw new Error('down');});console.warn=()=>{};const b=await u.turn(1,'Сізді түсінемін');b.way=='A'&&b.brain=='ready'?ok++:(no++,console.log('fallback',b));}
console.log(ok,'right',no,'wrong');
