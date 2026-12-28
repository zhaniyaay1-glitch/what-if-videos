// sounds that come from people and things in the room
import * as THREE from 'three';
export class Sound{
  constructor(){this.ctx=new (window.AudioContext||window.webkitAudioContext)({latencyHint:'interactive'});const c=this.ctx;this.out=c.createDynamicsCompressor();this.out.threshold.value=-6;this.out.ratio.value=8;this.out.connect(c.destination);this.rev=c.createConvolver();const g=c.createGain();g.gain.value=.55;this.rev.connect(g).connect(this.out);this.buf={};this.live=new Set();}
  async load(names){await Promise.all(names.map(async n=>{if(this.buf[n])return;const r=await fetch('snd/'+n+'.ogg');if(!r.ok){console.log('no sound '+n);return;}this.buf[n]=await this.ctx.decodeAudioData(await r.arrayBuffer());}));if(this.buf.ir)this.rev.buffer=this.buf.ir;}
  get now(){return this.ctx.currentTime;}
  // at: a Vector3 that may move; without it the sound has no place
  play(b,{at=null,when=0,offset=0,dur,gain=1,loop=false,wet=.25}={}){const c=this.ctx,B=typeof b=='string'?this.buf[b]:b;if(!B)return null;const s=c.createBufferSource();s.buffer=B;s.loop=loop;const g=c.createGain();g.gain.value=gain;s.connect(g);const e={s,g,at,p:null};if(at){const p=c.createPanner();p.panningModel='HRTF';p.distanceModel='inverse';p.refDistance=1.2;p.rolloffFactor=.8;p.maxDistance=30;this.put(p,at);g.connect(p).connect(this.out);e.p=p;const w=c.createGain();w.gain.value=wet;g.connect(w).connect(this.rev);}else g.connect(this.out);s.start(Math.max(when,c.currentTime),offset,loop?undefined:(dur??B.duration));this.live.add(e);s.onended=()=>this.live.delete(e);return e;}
  put(p,v){if(p.positionX){p.positionX.value=v.x;p.positionY.value=v.y;p.positionZ.value=v.z;}else p.setPosition(v.x,v.y,v.z);}
  stop(){for(const e of this.live)if(!e.s.loop)try{e.s.stop();}catch(_){}}
  update(cam){const l=this.ctx.listener,p=new THREE.Vector3(),q=new THREE.Quaternion();cam.getWorldPosition(p);cam.getWorldQuaternion(q);const f=new THREE.Vector3(0,0,-1).applyQuaternion(q),u=new THREE.Vector3(0,1,0).applyQuaternion(q);if(l.positionX){l.positionX.value=p.x;l.positionY.value=p.y;l.positionZ.value=p.z;l.forwardX.value=f.x;l.forwardY.value=f.y;l.forwardZ.value=f.z;l.upX.value=u.x;l.upY.value=u.y;l.upZ.value=u.z;}else{l.setPosition(p.x,p.y,p.z);l.setOrientation(f.x,f.y,f.z,u.x,u.y,u.z);}for(const e of this.live)if(e.p&&e.at)this.put(e.p,e.at);}
}
