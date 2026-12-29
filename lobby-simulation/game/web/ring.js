// case 2, "Жоғалған сақина": a guest has lost her mother's ring and accuses the cleaner. Three people on one time line of named scenes
import * as THREE from 'three'; import {gz,toned,FADE} from './people.js'; import {Talk,ending,marks,script} from './stage.js';
export const TITLE='Жоғалған сақина';
const DIR='data/ring/',ENDS={eg:'the ring is back, the women make peace',em:'the guest leaves in a hurry',eb:'the guest will complain'};
// K: the common part of the game (sound, cards, waiting, microphone ...)
export function make(K){const {G,S,sound,until,wait,note,label}=K,P=G.person;let D,F,foley,first=0,stage=0,W={};
  async function load(E){[D,F,foley]=await Promise.all(['talk','film','foley'].map(async f=>(await fetch(DIR+f+'.json')).json()));first=Math.min(...Object.values(F.loops).map(l=>l[0]))*30;G.film=F;G.D=D;
    await Promise.all([['madina','arman',{dir:DIR}],['gulnar','queue',{dir:DIR}],['dana','dana',{dir:DIR,body:'data/'}]].map(([n,e,o])=>K.person(n,E[e],{a2c:true,...o})));
    const std=o=>toned(new THREE.MeshStandardMaterial({envMap:E.arman,...o}),'prop'),pad=new THREE.Group(),b=new THREE.Mesh(new THREE.BoxGeometry(.105,.009,.105),std({color:new THREE.Color(.035,.05,.11),roughness:.95}));b.position.y=.0005;pad.add(b);
    const ring=new THREE.Group(),gold=std({color:new THREE.Color(1,.72,.30),metalness:1,roughness:.2,envMapIntensity:1.8}),t=new THREE.Mesh(new THREE.TorusGeometry(.0125,.00165,14,56),gold);const cup=new THREE.Mesh(new THREE.CylinderGeometry(.0034,.002,.0032,16),gold);cup.position.y=.0148;const st=new THREE.Mesh(new THREE.OctahedronGeometry(.0042,1),std({color:new THREE.Color(1,1,1),roughness:.04,envMapIntensity:3.2}));st.position.y=.0176;const r=new THREE.Group();r.add(t,cup,st);r.rotation.x=-1.02;r.position.y=.0085;ring.add(r);
    for(const [n,o] of [['pad',pad],['ring',ring]]){S.add(o);o.visible=false;G.props[n]={o,D:new Float32Array(await gz(DIR+n+'.prop.gz'))};}
    await sound.load(['ir','room','tick','pick','door',...new Set(foley.map(e=>e[0])),...Object.keys(D.lines).map(k=>'ring/'+k)]);}
  // an acted scene: movements, voices and small sounds from one clock
  function scene(name,{until:stop}={}){const [a,b]=F.scenes[name],st=sound.now+.12,clock=()=>sound.now-st;for(const n in P)P[n].play(Math.round(a*30),Math.round(b*30),{clock,fade:name=='s0'?.01:.5});
    for(const [k,[t,who]] of Object.entries(F.lines))if(t>=a-.01&&t<b)sound.play('ring/'+k,{at:P[who].headPos,when:st+t-a,wet:.22});for(const [k,t,pos,g,who] of foley)if(t>=a&&t<b&&!P[who]?.off)sound.play(k,{at:new THREE.Vector3(...pos),when:st+t-a,gain:Math.min(1.5,g*4.2),wet:.18});return until(()=>clock()>=(stop??b-a));}
  const hold=name=>{const [a,b]=F.scenes[name];for(const n in P)P[n].play(Math.round(a*30),Math.round(b*30),{loop:true,fade:.6});};
  // between the lines of the free talk everybody listens, thinks or speaks
  const here={dana:q=>q<3||q>4,gulnar:q=>q>2,madina:()=>true};
  function pose(q,kind,who){for(const n in P){let k;if(!here[n](q))k=n=='gulnar'?'work':'off';else if(kind=='talk'&&n==who)k=n=='madina'&&(q==2||q==4)?'talk1':'talk0';else if(kind=='think'&&n==((q==3||q==6)?'gulnar':'madina'))k='think';else k=n=='dana'?(kind=='talk'?'listen0':'idle'):n=='madina'&&q>1&&q<5?'listen1':'listen0';const [a,b]=F.loops[n+'_'+k]||F.loops[n+'_listen0'];P[n].play(Math.round(a*30),Math.round(b*30),{loop:true,fade:.6});}}
  async function speak(q,k){const x=F.say[k],who=D.lines[k].who,p=P[who];pose(q,'talk',who);const st=sound.now+.15;p.speak(x.letters,()=>sound.now-st,1);sound.play('ring/'+k,{at:p.headPos,when:st,wet:.22});await wait(x.dur+.35);}
  const answered=(q,o,more)=>{W[q]=o.id;G.mood+=o.mood;note({type:'answer',q,choice:o.id,mood:G.mood,...more});return o;};
  async function byCard(q){hold('w'+q.id);const o=K.shuffle();note({type:'question',q:q.id,order:o.map(k=>q.options[k].id).join('')});K.aim(true);const r=await G.cards.ask(q,'Жауабыңызды таңдаңыз',o);K.aim(false);return answered(q.id,r.option,{place:r.place+1,ms:r.ms,how:r.how});}
  function byVoice(talk,words){return async q=>{note({type:'question',q:q.id});for(;;){pose(q.id,'listen');const what=await words();pose(q.id,'think');const t0=performance.now(),id=G.run,a=await talk.turn(q.id,what);if(id!==G.run)throw'stopped';label(null);const ms=Math.round(performance.now()-t0);
    if(a.way)return answered(q.id,q.options.find(o=>o.id==a.way),{how:a.lost?'not understood':'voice',heard:what,brain:a.brain,ms});note({type:'talk',q:q.id,line:a.line,heard:what,who:a.who,say:a.text,brain:a.brain,ms});await speak(q.id,a.line);}};}
  async function story(how,from=1){W={};G.mood=0;for(const n in P)P[n].off=false;stage=1;
    for(const q of D.q){if(q.id<from)continue;await scene(q.id==1?'s0':'p'+q.id);stage=q.id;const o=await how(q);await scene(o.react);}
    stage=7;const e=ending(W);if(W[6]=='C')P.gulnar.off=true;note({type:'ending',guest:1,ending:ENDS[e],mood:G.mood});await scene(e);await K.dark();for(const n in P)P[n].off=false;note({type:'end',fps:G.fps});K.finish(ENDS[e]);}
  function begin(mode){G.run=Symbol();G.log=[];G.t0=sound.now;G.room.material.uniforms.fade.value=FADE.value=1;note({type:'start',code:G.code||'',case:'ring',...(mode?{mode}:{})});}
  return{title:TITLE,load,scene,hold,speak,pose,envs:DIR,room:DIR+'room.json',walkers:['madina'],
    async game(from){begin();await story(byCard,from||1);},
    async free(from){begin('free');const talk=new Talk(D,K.ai());G.talk=talk;await story(byVoice(talk,await K.listen()),from||1);},
    // the pad and the ring follow the acted time line; in the free talk they lie on the counter
    props(){const f=P.madina?.f??0,seg=P.madina?.seg;for(const n of['pad','ring']){const{o,D:A}=G.props[n],N=A.length/8-1,loop=f>=first-.5;let i=Math.min(N,Math.max(0,f));if(loop)i=Math.floor(F.scenes.w5[0]*30)+2;const a=Math.floor(i),x=i-a,j=a*8,k=Math.min(N,a+1)*8;o.visible=!!seg&&(loop?(n=='pad'?stage>=5:stage==5):A[j+7]>.5);if(o.visible){o.position.set(A[j]+(A[k]-A[j])*x,A[j+1]+(A[k+1]-A[j+1])*x,A[j+2]+(A[k+2]-A[j+2])*x);o.quaternion.set(A[j+3],A[j+4],A[j+5],A[j+6]);}}},
    async feedback(log,ask){const r=marks(D,log);if(!r||!ask)return r;try{const a=await Promise.race([ask(script(D,log),D.ai.feedback),new Promise((_,n)=>setTimeout(()=>n(new Error('too slow')),20000))]);return K.tidy(a)||r;}catch(e){console.warn('feedback:',e.message);return r;}}};}
