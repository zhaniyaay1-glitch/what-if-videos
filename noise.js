// case 3, "Түнгі шу": past midnight a tired father complains about the party next door
import * as THREE from 'three'; import {acted} from './acted.js';
const here={dana:q=>q<3||q>5,askhat:q=>q<3||q>4,nurlan:q=>q>2};let party=null; // the far beat of the party upstairs
const loud=(K,v,s=1.5)=>party?.g?.gain.setTargetAtTime(v,K.sound.now,s/3);
const NOISE={id:'noise',title:'Түнгі шу',ends:{eg:'the neighbours shake hands, the party goes to the hall',em:'the family leaves the hotel',eb:'a quarrel, security is called'},walkers:['askhat','nurlan'],
  people:[['askhat','arman'],['nurlan','queue'],['dana','dana',{body:'data/'}]],sounds:['party'],
  help:{1:{line:'h31'},2:{line:'h32'},3:{line:'h33',late:true},4:{line:'h34'},5:{line:'h35'},6:{line:'h36'}},
  pose(n,q,kind,who){if(!here[n](q))return'off';if(kind=='talk'&&n==who)return n!='dana'&&(q==2||q==4||q==5)?'talk1':'talk0';if(kind=='think'&&n==((q==3||q==4||q==6)?'nurlan':'askhat'))return'think';return n=='dana'?(kind=='talk'?'listen0':'idle'):n=='askhat'&&q>1||n=='nurlan'&&q>3?'listen1':'listen0';},
  // the lift opens for Нұрлан; the time line says when
  props({G},{P,first,marks}){const f=(P.nurlan?.f??0)/30,M=marks(),ss=x=>(x=Math.max(0,Math.min(1,x)),x*x*(3-2*x)),v=P.nurlan?.seg&&P.nurlan.f<first()?ss((f-M.lift_open)/1.3)*(1-ss((f-M.lift_close)/1.6)):0;G.room.userData.lift(v);},
  // while the student speaks, the music steps back: the microphone should hear the student
  hear(kind,K){loud(K,kind=='listen'?.12:.5,.5);},
  begin(K){NOISE.over(K);party=K.sound.play('noise/party',{at:new THREE.Vector3(-3.2,4.6,-6.5),loop:true,gain:0,wet:.5});loud(K,.5,.6);},
  end(e,W,K){loud(K,e=='eg'?0:.3,e=='eg'?3:2);},
  over(K){if(!party)return;const p=party;party=null;try{p.s.stop();}catch(_){}K.sound.live.delete(p);}};
export const TITLE=NOISE.title,make=K=>acted(K,NOISE);
