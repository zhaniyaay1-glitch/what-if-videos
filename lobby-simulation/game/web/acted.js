// a case that is played by people on one time line of named scenes: the common part of all such cases (ring.js, noise.js say who, what and where)
import * as THREE from 'three'; import {FADE} from './people.js'; import {Talk,ending,marks,script} from './stage.js';
// K: the common part of the game (sound, cards, waiting, microphone ...); C: the case
export function acted(K,C){const {G,sound,until,wait,note,label}=K,P=G.person,DIR=`data/${C.id}/`,SND=C.id+'/';let D,F,foley,first=0,stage=0,W={};
  const X={DIR,P,scenes:()=>F.scenes,marks:()=>F.marks||{},stage:()=>stage,first:()=>first};
  async function load(E){[D,F,foley]=await Promise.all(['talk','film','foley'].map(async f=>(await fetch(DIR+f+'.json')).json()));first=Math.min(...Object.values(F.loops).map(l=>l[0]))*30;G.film=F;G.D=D;
    await Promise.all(C.people.map(([n,e,o])=>K.person(n,E[e],{a2c:true,dir:DIR,...o})));if(C.things)await C.things(E,K,X);
    await sound.load(['ir','room','tick','pick','door',...(C.sounds||[]).map(n=>SND+n),...new Set(foley.map(e=>e[0])),...Object.keys(D.lines).map(k=>SND+k)]);}
  // an acted scene: movements, voices and small sounds from one clock
  function scene(name,{until:stop}={}){K.calm();const [a,b]=F.scenes[name],st=sound.now+.12,clock=()=>sound.now-st;for(const n in P)P[n].play(Math.round(a*30),Math.round(b*30),{clock,fade:name=='s0'?.01:.5});
    for(const [k,[t,who]] of Object.entries(F.lines))if(t>=a-.01&&t<b)sound.play(SND+k,{at:P[who].headPos,when:st+t-a,wet:.22});for(const [k,t,pos,g,who] of foley)if(t>=a&&t<b&&!P[who]?.off)sound.play(k,{at:new THREE.Vector3(...pos),when:st+t-a,gain:Math.min(1.5,g*4.2),wet:.18});C.scene?.(name,K,X);return until(()=>clock()>=(stop??b-a));}
  const hold=name=>{const [a,b]=F.scenes[name];for(const n in P)P[n].play(Math.round(a*30),Math.round(b*30),{loop:true,fade:.6});};
  // between the lines of the free talk everybody listens, thinks or speaks
  function pose(q,kind,who){C.hear?.(kind,K);for(const n in P){const k=C.pose(n,q,kind,who),[a,b]=F.loops[n+'_'+k]||F.loops[n+'_listen0'];P[n].play(Math.round(a*30),Math.round(b*30),{loop:true,fade:.6});}}
  async function speak(q,k){K.calm();const x=F.say[k],who=D.lines[k].who,p=P[who];pose(q,'talk',who);const st=sound.now+.15;p.speak(x.letters,()=>sound.now-st,1);sound.play(SND+k,{at:p.headPos,when:st,wet:.22});await wait(x.dur+.35);}
  const answered=(q,o,more)=>{W[q]=o.id;G.mood+=o.mood;note({type:'answer',q,choice:o.id,mood:G.mood,...more});return o;};
  async function byCard(Q,again){hold('w'+Q.id);const q=again?{...Q,options:Q.options.filter(x=>x.id!='C')}:Q,o=K.shuffle().filter(k=>k<q.options.length);note({type:'question',q:q.id,order:o.map(k=>q.options[k].id).join('')});K.place();K.aim(true);const r=await G.cards.ask(q,'Жауабыңызды таңдаңыз',o);K.aim(false);K.bubble(null);return answered(q.id,r.option,{...(again?{fixed:true}:{}),place:r.place+1,ms:r.ms,how:r.how});}
  function byVoice(talk,words){return async(q,again)=>{note({type:'question',q:q.id});for(;;){pose(q.id,'listen');const what=await words();pose(q.id,'think');const t0=performance.now(),id=G.run,a=await talk.turn(q.id,what);if(id!==G.run)throw'stopped';label(null);const ms=Math.round(performance.now()-t0);
    if(a.way){K.bubble(null);return answered(q.id,q.options.find(o=>o.id==a.way),{...(again?{fixed:true}:{}),how:a.lost?'not understood':'voice',heard:what,brain:a.brain,ms});}note({type:'talk',q:q.id,line:a.line,heard:what,who:a.who,say:a.text,brain:a.brain,ms});await speak(q.id,a.line);}};}
  async function story(how,from=1){W={};G.mood=0;for(const n in P)P[n].off=false;stage=1;C.begin?.(K,X);
    for(const q of D.q){if(q.id<from)continue;await scene(q.id==1?'s0':'p'+q.id);stage=q.id;let o=await how(q);const h=o.id=='C'&&C.help[q.id];if(!h){await scene(o.react);continue;}
      // a wrong answer: the guest reacts, Dana says what to do, and the student may try once more; where the harm is done, she only says what would have been right
      if(h.still)await speak(q.id,o.react);else await scene(o.react);await K.coach(h.line,{pose:k=>pose(q.id,k,k=='talk'?'dana':''),keep:!h.late});if(h.late)continue;o=await how(q,true);await scene(o.react);}
    stage=7;const e=ending(D,W);C.end?.(e,W,K,X);note({type:'ending',guest:1,ending:C.ends[e],mood:G.mood});await scene(e);await K.dark();C.over?.(K,X);for(const n in P)P[n].off=false;note({type:'end',fps:G.fps});K.finish(C.ends[e]);}
  function begin(mode){G.run=Symbol();G.log=[];G.t0=sound.now;G.room.material.uniforms.fade.value=FADE.value=1;note({type:'start',code:G.code||'',case:C.id,...(mode?{mode}:{})});}
  return{title:C.title,load,stop(){C.over?.(K,X);},scene,hold,speak,pose,envs:DIR,room:DIR+'room.json',walkers:C.walkers,
    async game(from){begin();await story(byCard,from||1);},
    async free(from){begin('free');const talk=new Talk(D,K.ai());G.talk=talk;await story(byVoice(talk,await K.listen()),from||1);},
    props(){C.props?.(K,X);},
    async feedback(log,ask){const r=marks(D,log);if(!r||!ask)return r;try{const a=await Promise.race([ask(script(D,log),D.ai.feedback),new Promise((_,n)=>setTimeout(()=>n(new Error('too slow')),20000))]);return K.tidy(a,log)||r;}catch(e){console.warn('feedback:',e.message);return r;}}};}
