// the student's hands meet the people: a hand stops at the body and never goes through it; people feel it, step back and say so
import * as THREE from 'three'; import {Body} from './body.js';
const V=()=>new THREE.Vector3(),PALM=[0,1,4,7,10,13],R=[.024,.013,.011,.009,.012,.009,.008,.012,.009,.008,.012,.009,.008,.011,.008,.007,.008,.007,.007,.007,.007];
const out={n:V(),d:0,part:''},_a=V(),_b=V(),_n=V();
export const HIT=1.5,LIMIT=.45; // metres per second that count as a blow; how far the seen hand may stay behind the real one
export class Touch{
  // on(person name, {hit, force, part, times}): the game says and marks something
  constructor(G,on){this.G=G;this.on=on;this.h={};this.tick=0;this.room=null;}
  add(p){new Body(p);}
  frame(){this.tick++;}
  // people near this place
  near(q,r=1.15){const L=[];for(const n in this.G.person){const p=this.G.person[n];if(!p.vis||p.off||!p.body)continue;const b=p.body;if(Math.hypot(q.x-b.pel.x-b.off.x,q.z-b.pel.z-b.off.z)<r&&q.y<2.1)L.push(p);}return L;}
  // o.pose: 16 joints and 5 finger tips in the room. They are moved out of the bodies; the real hand keeps its own place
  hand(o,dt){const s=this.h[o.side]??={off:V(),vel:V(),prev:V(),on:null,free:9,max:0};const w=o.pose[7].p;if(s.seen===this.tick-1&&dt>0){_a.copy(w).sub(s.prev).multiplyScalar(1/dt);if(_a.length()<12)s.vel.lerp(_a,Math.min(1,dt*28));}else{s.vel.set(0,0,0);s.off.set(0,0,0);s.on=null;s.shown=null;}s.prev.copy(w);s.seen=this.tick;
    // the seen hand starts where it was seen last and goes towards the real one in small steps; the surface stops it, so it stays on the side it came from
    const P=o.pose,want=V(),L=this.near(w);let who=null,at=null,nn=null,part='',deep=0;
    if(L.length){s.shown?want.copy(s.shown).sub(w):want.set(0,0,0);if(want.length()>LIMIT+.15)want.set(0,0,0);const mid=_a.copy(w).add(want),r=.30+Math.min(.2,want.length()),B=L.filter(p=>{p.body.skin(this.tick);return p.body.gather(mid,r);});
      if(!B.length)want.set(0,0,0);else for(let k=0;k<7;k++){const l=want.length(),st=k?Math.min(l,Math.max(.02,l/4)):0;if(l>1e-5)want.multiplyScalar(1-st/l);let any=false;
        for(const p of B)for(let it=0;it<3;it++){let D=.0005,n=null;for(let i=0;i<21;i++){_b.copy(P[i].p).add(want);if(p.body.depth(_b,R[i],out)&&out.d>D&&out.d<.16){D=out.d;n=(n||_n).copy(out.n);who=p;at=(at||V()).copy(_b);part=out.part;}}if(!n)break;any=true;nn=(nn||V()).copy(n);want.addScaledVector(n,D);}
        const m=want.length();if(m<1e-4||(any&&k&&m>l-.0015))break;}
      deep=want.length();}
    const lost=deep>LIMIT;if(lost)want.set(0,0,0);/* the real hand is far behind the person: let it go */
    if(who&&!lost)s.off.copy(want);else s.off.lerp(_b.set(0,0,0),lost?1:Math.min(1,dt*14));s.shown=(s.shown||V()).copy(w).add(s.off);
    if(who&&!lost&&deep>.0006){_a.set(who.body.pel.x+who.body.off.x-w.x,0,who.body.pel.z+who.body.off.z-w.z).normalize();const speed=s.vel.length(),into=Math.max(-s.vel.dot(nn),s.vel.dot(_a)*.9);s.max=Math.max(s.max*.86,into);const b=who.body;
      if(s.on!==who||s.free>.22){s.on=who;s.t=0;s.said=false;const hit=into>HIT&&speed>HIT,f=hit?Math.min(1,.45+(into-HIT)/3.2):Math.min(.3,.10+into*.14);this.touch(who,{hit,force:f,part,at,dir:s.vel.clone().multiplyScalar(speed>.05?1/speed:0).addScaledVector(nn,-.7).normalize()},o);}
      else{s.t+=dt;/* a hand that keeps pressing pushes the person away */if(!b.sits&&deep>.012){_a.copy(nn).negate();_a.y=0;if(_a.length()>.3){_a.normalize().multiplyScalar(Math.min(1.1*dt,deep*dt*7));b.push(_a,this.room);b.to.add(_a);b.off.add(_a.multiplyScalar(.5));b.hold=1.6;}}b.look=Math.max(b.look,1.2);if(s.t>1.6){s.t=0;this.touch(who,{hit:false,force:.12,part,at,dir:nn.clone().negate()},o);}}
      s.free=0;}
    else{s.free+=dt;if(s.free>.5)s.on=null;}
    if(s.off.length()>.0004)for(let i=0;i<21;i++)P[i].p.add(s.off);return s;}
  touch(p,e,o){const G=this.G,b=p.body;b.give(e.at,e.dir,e.part,e.force,this.room);b.angry=e.hit?2.2:Math.max(b.angry,.35+.3*b.count);if(o?.src?.gamepad){const h=o.src.gamepad.hapticActuators?.[0];try{h?.pulse?.(e.hit?.9:.35,e.hit?110:35);}catch(_){}}
    G.sound?.play(e.hit?'thud':'pat',{at:e.at.clone(),gain:e.hit?.5+.5*e.force:.22,wet:.12});
    // one report for one touch, not for every finger
    const now=G.sound?.now??0;if(now-(b.told??-9)<(e.hit?.7:1.3)&&!(e.hit&&!b.toldHit))return;b.told=now;b.toldHit=e.hit;b.count++;this.on?.(p.name,{hit:e.hit,force:+e.force.toFixed(2),times:b.count});}
  // on the screen: a click on a person
  click(ray){let best=null;for(const n in this.G.person){const p=this.G.person[n];if(!p.vis||p.off||!p.body)continue;const b=p.body;b.skin(this.tick);for(let i=0;i<b.n;i++){const a=i*6;_a.set(b.pt[a],b.pt[a+1],b.pt[a+2]);const t=_b.copy(_a).sub(ray.ray.origin).dot(ray.ray.direction);if(t<.1||t>1.9)continue;if(ray.ray.distanceSqToPoint(_a)<.0012&&_b.set(b.pt[a+3],b.pt[a+4],b.pt[a+5]).dot(ray.ray.direction)<0&&(!best||t<best.t))best={t,p,at:_a.clone(),part:b.src[i].part};}}
    if(!best)return false;this.touch(best.p,{hit:false,force:.2,part:best.part,at:best.at,dir:ray.ray.direction.clone()},null);return true;}
}
// two small sounds made here: a pat on cloth and a dull blow
export function noises(S){const c=S.ctx,mk=(len,f0,f1,tone,k)=>{const n=Math.round(c.sampleRate*len),b=c.createBuffer(1,n,c.sampleRate),d=b.getChannelData(0);let y=0,z=0,ph=0;for(let i=0;i<n;i++){const t=i/n,f=f0+(f1-f0)*t,a=1-Math.exp(-2*Math.PI*f/c.sampleRate);y+=((Math.random()*2-1)-y)*a;z+=(y-z)*a;ph+=2*Math.PI*(tone*(1-.45*t))/c.sampleRate;d[i]=(z*k+Math.sin(ph)*(tone?.55:0))*Math.exp(-t*7)*Math.min(1,i/40);}return b;};S.buf.pat=mk(.09,900,260,0,3.2);S.buf.thud=mk(.2,700,120,86,2.6);}
