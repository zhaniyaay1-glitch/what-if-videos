// free talk without a computer: the browser itself hears Kazakh (Vosk), understands the answer and plays recorded lines.
// The rules are the same as in ready_talk.py; with an API key a real AI (Claude) picks the line instead
let D=null,key=null,client=null,pause=0,why='',model=null,loading=null; const guests={},talks={};
export const data=async()=>D??=await (await fetch('data/talk.json')).json();
try{key=localStorage.getItem('lobby-key');}catch(_){}
export const state=()=>({ai:true,key:!!key,paid:!!key&&Date.now()>pause,why:Date.now()<pause?why:'',voice:'ready',live:false,here:true,local:true});
export function setKey(k){k=k.trim();if(k&&!/^sk-ant-[\w-]{20,300}$/.test(k))return{error:'Бұл API кілтіне ұқсамайды'};key=k||null;client=null;pause=0;why='';try{k?localStorage.setItem('lobby-key',k):localStorage.removeItem('lobby-key');}catch(_){}return state();}
// ---- the rules
export function plain(t){let o='';for(const c of t.toLowerCase()){const i=D.plain[0].indexOf(c);o+=i<0?c:D.plain[1][i];}return o.replace(/[^\p{L}\p{N}_ ]/gu,' ').replace(/\s+/g,' ').trim();}
const split=t=>{const p=plain(t);return p?p.split(' '):[];},finder=w=>p=>w.some(x=>x.startsWith(p));
export function meanings(said){const w=split(said);if(!w.length)return['silence'];const has=finder(w),good=k=>D.good.includes(k);let m=D.order.filter(k=>D.words[k].some(a=>a.every(has)));
  if(m.includes('ours'))m=m.filter(k=>k!='blame'&&k!='rude');if(m.includes('blame')||m.includes('calmdown'))m=m.filter(k=>k!='rude'&&k!='solve');const g=m.filter(good).length;if(g)m=m.filter(k=>k!='wait'&&k!='greet'&&!(k=='refuse'&&g>1));return m.length?m:['other'];}
export class Guest{constructor(luck=[]){this.luck=luck;this.mood=1.2;this.turns=0;this.used=new Set();this.bad=0;}
  answer(said){this.turns++;const m=meanings(said),S=D.say,u=this.used;let step=0;for(const k of m)if(D.good.includes(k))step+=S[k][0];step=Math.max(-1.5,step);for(const k of m)if(!D.good.includes(k))step+=S[k][0];this.mood=Math.max(-2.5,Math.min(3.4,this.mood+step));this.bad=step>.3?this.bad+1:0;
    const out=(who,line,finished=false)=>({who,line,mood:this.mood<-.3?'calm':this.mood>1.6?'angry':'tense',finished,meaning:m.join('+')});
    if(split(said).some(x=>x.startsWith('дана'))&&!u.has('dana'+m[0])&&D.dana[m[0]]){u.add('dana'+m[0]);const d=D.dana[m[0]];return out('dana',d[(this.luck[D.all.indexOf(m[0])]||0)%d.length]);}
    if(this.mood<=-1.3&&this.turns>=3)return out('arman','e_calm',true);if((this.mood>=3&&this.turns>=3)||this.bad>=4)return out('arman','e_angry',true);if(this.turns>=12)return out('arman',this.mood<1?'f23':'e_angry',true);
    if(m.includes('otherroom')&&!u.has('dana')){u.add('dana');return out('dana','g1');}
    for(const k of[...m,'other']){const l=S[k][1];for(const [who,line] of this.luck[D.all.indexOf(k)]&&l.length>2?[l[1],l[0],...l.slice(2)]:l)if(!u.has(line)){u.add(line);return out(who,line);}}
    for(const k of['f20','f21','f18','f22','f13'])u.delete(k);return out('arman',this.mood>.5?'f21':'f19');}}
export function choose(q,said){const t=plain(said),w=split(said);if(!w.length)return'silence';if(q==6&&/(^|[^\p{L}\p{N}_])\d{2,4}(?![\p{L}\p{N}_])/u.test(t))return'C';const has=finder(w);let f=Object.keys(D.choice[q]).filter(k=>D.choice[q][k].some(a=>a.every(has)));
  if(q==4&&f.includes('C')&&(f.includes('A')||has('емес')||has('жок')))return'A';if(q==6&&f.includes('C')&&f.includes('B'))f=f.filter(k=>k!='C');if(q==7&&f.includes('A')&&f.includes('C')&&(has('емес')||has('билме'))&&w.length<7)return'C';if(f.length)return f[0];if(w[0]=='жок')return{4:'A',5:'A',6:'B',7:'B'}[q];return'again';}
// ---- the real AI, straight from this browser with the owner's key
export async function ask(system,messages,schema){const A=(await import('./lib/anthropic.js')).default;client??=new A({apiKey:key,dangerouslyAllowBrowser:true,timeout:20000,maxRetries:1});let r;
  try{r=await client.beta.messages.create({model:D.ai.model,max_tokens:4000,system:[{type:'text',text:system,cache_control:{type:'ephemeral'}}],messages,output_config:{effort:D.ai.effort,format:{type:'json_schema',schema}},betas:['server-side-fallback-2026-07-01'],fallbacks:'default'});}
  catch(e){const t=String(e?.message||e);pause=Date.now()+20000;if(e instanceof A.AuthenticationError){pause=Date.now()+6e5;why='API кілті қабылданбады';}else if(/credit balance/.test(t)){pause=Date.now()+6e5;why='Anthropic шотында қаражат жоқ: platform.claude.com/buy_credits';}else why='AI жауап бермеді';throw e;}
  if(r.stop_reason!=='end_turn')throw new Error('no usable answer: '+r.stop_reason);return[JSON.parse(r.content.filter(b=>b.type=='text').map(b=>b.text).join('')),r.content];}
const form=(p)=>({type:'object',properties:p,required:Object.keys(p),additionalProperties:false});
async function aiLine(sid,said){const s=talks[sid]??={messages:[],said:[],turns:0},last=s.turns+1>=D.ai.turns;let t=(s.messages.length?'':D.ai.opening+'\n\n')+`The student says: «${said.trim().slice(0,600)||'(silence)'}»`;if(s.said.length)t+='\nLines already said: '+s.said.join(', ');if(last)t+='\nThis is the last answer: the talk ends now.';
  const M=[...s.messages,{role:'user',content:t}],[a,c]=await ask(D.ai.scene,M,form({line:{type:'string',enum:Object.keys(D.lines)},mood:{type:'string',enum:['calm','tense','angry']}}));if(!D.lines[a.line])throw new Error('unknown line');s.messages=[...M,{role:'assistant',content:c}];s.turns++;s.said.push(a.line);const e=D.ai.ends[a.line];s.mood=e||a.mood;return{who:'gil'.includes(a.line[0])?'dana':'arman',line:a.line,mood:s.mood,finished:!!e||last,meaning:a.line,brain:'ai'};}
export async function turn(sid,said,q){await data();const on=smart();if(q){let choice,brain='ready';if(on&&said.trim())try{choice=(await ask(D.ai.ways+D.ai.way[q],[{role:'user',content:`The student says: «${said.trim().slice(0,600)}»`}],form({way:{type:'string',enum:['A','B','C','again']}})))[0].way;brain='ai';}catch(e){console.warn('AI:',e.message);}return{heard:said,choice:choice??choose(q,said),brain};}
  let a;if(on)try{a=await aiLine(sid,said);}catch(e){console.warn('AI:',e.message);}if(!a){let g=guests[sid];if(!g){g=guests[sid]=new Guest(D.all.map(()=>Math.random()<.5?1:0));const m=talks[sid]?.mood;if(m){g.mood={calm:-.5,tense:1.2,angry:2}[m];g.turns=2;}}a={...g.answer(said),brain:'ready'};}return{...a,heard:said,text:D.lines[a.line].text,audio:'ready-'+a.line};}
export const review=async(talk,how)=>(await ask(how||D.ai.feedback,[{role:'user',content:'The talk:\n'+talk.slice(0,12000)}],form({score:{type:'integer'},good:{type:'array',items:{type:'string'}},bad:{type:'array',items:{type:'string'}},advice:{type:'string'}})))[0];
export const smart=()=>!!key&&Date.now()>pause&&navigator.onLine!==false;
export async function voice(id,ctx){const k=id.slice(6),x=(await data()).lines[k],b=await (await fetch('talk/'+k+'.ogg')).arrayBuffer();return{buffer:await ctx.decodeAudioData(b),letters:x.letters,seconds:x.seconds};}
// ---- ears: the small Kazakh model, about 60 MB, kept by the browser after the first time
export const heard=()=>!!model;
export function loadEars(say=()=>{}){return loading??=(async()=>{await data();if(!window.Vosk)await new Promise((r,j)=>{const s=document.createElement('script');s.src='lib/vosk.js';s.onload=r;s.onerror=()=>j(new Error('vosk'));document.head.append(s);});
  const m=new Vosk.Model(new URL('data/kz.tar.gz',document.baseURI).href,-2);m.on('progress',e=>say(e.percent));await new Promise((ok,no)=>{m.on('load',e=>e.result?ok():no(new Error('model')));m.on('error',e=>no(new Error(e.error||'model')));});model=m;return m;})().catch(e=>{loading=null;throw e;});}
// words come out while the student is still speaking, so the answer is ready right after the last word
export class Stream{constructor(sr){this.k=Math.max(1,Math.round(sr/16000));this.sr=sr/this.k;this.rest=[];this.texts=[];this.sent=this.back=0;this.need=1e9;this.r=new model.KaldiRecognizer(this.sr);this.end=new Promise(f=>this.done=f);const on=t=>{this.back++;if(t)this.texts.push(t);if(this.back>=this.need)this.done();};this.r.on('result',e=>on(e.result.text));this.r.on('partialresult',()=>on(''));this.r.on('error',()=>on(''));this.buf=new Float32Array(3200);this.n=0;this.acc=0;this.c=0;}
  feed(x){for(let i=0;i<x.length;i++){this.acc+=x[i];if(++this.c==this.k){this.buf[this.n++]=this.acc/this.k;this.acc=this.c=0;if(this.n==3200)this.flush();}}}
  flush(){if(!this.n)return;this.r.acceptWaveformFloat(this.buf.slice(0,this.n),this.sr);this.sent++;this.n=0;}
  async finish(){this.feed(new Float32Array(Math.round(this.sr*this.k*.3)));this.flush();this.need=this.sent+1;this.r.retrieveFinalResult();await Promise.race([this.end,new Promise(r=>setTimeout(r,12000))]);this.r.remove();return this.texts.join(' ').trim();}}
