// free talk of a case that is told in stages: what the student says either closes the stage (one of three ways) or gets a small answer.
// The rules decide; with an API key the real AI picks the line. No page and no sound in here, so that it can be tested alone
export const STAY=3; // so many small answers in one stage, then the story goes on
export class Talk{
  constructor(D,ai=null){this.D=D;this.ai=ai;this.used=new Set();this.messages=[];this.n={};}
  plain(t){let o='';for(const c of t.toLowerCase()){const i=this.D.plain[0].indexOf(c);o+=i<0?c:this.D.plain[1][i];}return o.replace(/[^\p{L}\p{N}_ ]/gu,' ').replace(/\s+/g,' ').trim();}
  words(t){const p=this.plain(t);return p?p.split(' '):[];}
  way(q,said){const w=this.words(said),has=p=>w.some(x=>x.startsWith(p));for(const [k,L] of this.D.ways[q])if(L.some(a=>a.every(has)))return k;return null;}
  topic(q,said){const w=this.words(said),has=p=>w.some(x=>x.startsWith(p));for(const t of this.D.topics)if(t.stages.includes(q)&&t.words.some(a=>a.every(has))){const l=t.lines.find(k=>this.D.only[q].includes(k)&&!this.used.has(k));if(l)return l;}return null;}
  // a question of the student is not yet an answer: "сақина қандай еді?"
  asks(said){return /\?\s*$/.test(said)||this.words(said).some(x=>/^(кандаи|кашан|каида|кеше|кай|канша|неше|нешеде)$/.test(x)||/^(кандаи|кашан|каида)/.test(x));}
  rules(q,said){const w=this.words(said);if(!w.length)return{line:this.D.silent[q]};const k=this.way(q,said),t=this.topic(q,said);
    if(t&&(!k||(this.asks(said)&&k!='C')||/^rude/.test(this.D.topics.find(x=>x.lines.includes(t))?.id||'')&&k!='C'))return{line:t};if(k)return{line:`r${q}${k.toLowerCase()}`,way:k};return{line:this.D.lost[q],lost:true};}
  async turn(q,said){const n=this.n[q]=(this.n[q]||0)+1,last=n>STAY,keep=this.used;let a=null,brain='ready';
    if(this.ai&&said.trim())try{const ok=[`r${q}a`,`r${q}b`,`r${q}c`,...(last?[]:this.D.only[q].filter(k=>!keep.has(k)))];let t=`Stage ${q}. ${this.D.ai.stage[q]}\nThe student says: «${said.trim().slice(0,600)}»`;if(keep.size)t+='\nLines already said: '+[...keep].join(', ');if(last)t+='\nNow pick a closing line.';
        const M=[...this.messages,{role:'user',content:t}],[r,c]=await this.ai(this.D.ai.scene,M,{type:'object',properties:{line:{type:'string',enum:ok}},required:['line'],additionalProperties:false});if(!ok.includes(r.line))throw new Error('unknown line');this.messages=[...M,{role:'assistant',content:c}];a={line:r.line};brain='ai';}catch(e){console.warn('AI:',e.message);}
    if(!a){a=this.rules(q,said);if(last&&!a.way)a={line:`r${q}b`,way:'B',lost:a.lost||!said.trim()};}
    const m=/^r\d([abc])$/.exec(a.line);if(m)a.way=m[1].toUpperCase();else this.used.add(a.line);if(a.line==this.D.silent[q]||a.line==this.D.lost[q])this.used.delete(a.line);return{...a,brain,heard:said,who:this.D.lines[a.line].who,text:this.D.lines[a.line].text};}
}
// how the case ends. bad: any of these answers; good: all of these; not more than so many bad answers ("6C" = question 6, way C)
export function ending(D,W){const n=Object.values(W).filter(x=>x=='C').length,has=k=>W[k[0]]==k[1],E=D.ending;return n>=E.many||E.bad.some(L=>L.every(has))?'eb':E.good.every(has)&&n<E.most&&!E.spoil.some(has)?'eg':'em';}
const RUDE='Дөрекі сөйледіңіз. Қиын қонақпен де сыпайы болыңыз.',SILENT='Кейде үндемей қалдыңыз. Қысқа болса да, жауап беріңіз.';
// hands on people: one touch is let pass with a warning, more cost a point, a blow spoils the whole result
export const FIXED='Дананың кеңесінен кейін қатеңізді түзеттіңіз.';
export function manners(log){const T=log.filter(l=>l.type=='touch'),hit=T.filter(l=>l.how=='hit').length,t=T.length-hit;return{hit,cap:hit>1?1:hit?3:10,minus:!hit&&t>1?1:0,bad:hit?['Адамға қол көтердіңіз. Бұған мүлде болмайды.']:t>1?['Адамдарға рұқсатсыз қол тигіздіңіз. Арақашықтық сақтаңыз.']:[],advice:hit||t>2?'Басқа адамның жеке кеңістігін сыйлаңыз.':null};}
export const said=l=>l.type=='touch'?`(The student ${l.how=='hit'?'hits':'touches'} ${l.who})`:l.type=='hint'?`Дана helps after the wrong answer: «${l.say}» The student may try once more; a corrected answer counts half.`:null;
export function marks(D,log){const W={},X={},N=D.notes;for(const l of log)if(l.type=='answer'){W[l.q]=l.choice;X[l.q]=!!l.fixed;}const ask=Object.keys(W);if(!ask.length)return null;const H=manners(log),own=log.filter(l=>l.type=='talk'&&l.heard!==undefined),extra=[...H.bad];let minus=H.minus;if(own.some(l=>D.rude.includes(l.line)&&l.brain!='ai')){extra.push(RUDE);minus+=2;}if(own.filter(l=>!l.heard).length>1){extra.push(SILENT);minus++;}
  const v={A:2,B:1};let sum=-minus;for(const q of ask)sum+=(v[W[q]]||0)*(X[q]?.5:1);let score=Math.max(1,Math.min(10,Math.round(10*sum/(2*ask.length))));if(D.low.some(q=>W[q]=='C'))score=Math.min(score,6);score=Math.min(score,H.cap);const O=D.order,C=[...O.filter(q=>W[q]=='C'),...O.filter(q=>X[q]&&W[q]!='C')],B=O.filter(q=>W[q]=='B'&&!X[q]),good=(D.best||O).filter(q=>W[q]=='A'&&!X[q]).map(q=>N[q][0]).slice(0,3);if(good.length<3&&O.some(q=>X[q]&&W[q]=='A'))good.push(FIXED);
  return{score,good,bad:[...extra,...C.map(q=>N[q][2]),...B.map(q=>N[q][1])].slice(0,3),advice:H.advice?H.advice:C.length||B.length?N[C[0]??B[0]][3]:H.bad.length?'Басқа адамның жеке кеңістігін сыйлаңыз.':extra.length?'Сабырлы әрі сыпайы сөйлеңіз.':'Осылай жалғастырыңыз!',by:'rules'};}
export function script(D,log){const o=[],n=D.names;for(const l of log){if(l.type=='talk')o.push((l.heard!==undefined?`Student: «${l.heard||'(silence)'}»\n`:'')+`${n[l.who]}: «${l.say}»`);else if(l.type=='answer'){const q=D.q.find(x=>x.id==l.q),t=q.options.find(x=>x.id==l.choice);o.push(`Question ${l.q}. Student: «${l.heard||t.text}» (way ${l.choice})\n${n[D.lines[t.react].who]}: «${t.say}»`);}else if(l.type=='ending')o.push('End: '+l.ending);else if(said(l))o.push(said(l));}return o.join('\n');}
