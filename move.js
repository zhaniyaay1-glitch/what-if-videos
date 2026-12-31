// the student walks: left stick or W A S D, turns with the right stick, points at the floor with a bare hand. Furniture, walls and people are in the way as in a real room
import * as THREE from 'three'; import {gz} from './people.js';
const V=()=>new THREE.Vector3(),UP=new THREE.Vector3(0,1,0),BODY=.21;
export class Move{
  constructor(G,R,cam,S){this.G=G;this.R=R;this.cam=cam;this.M=new THREE.Matrix4();/* where the played room lies for the student's own floor */this.keys=new Set();this.v=V();this.turned=0;this.limit=.55;this.aim={};
    const g=new THREE.Group(),m=new THREE.MeshBasicMaterial({color:0xffd58a,transparent:true,opacity:.85,toneMapped:false,depthWrite:false,side:THREE.DoubleSide});const r=new THREE.Mesh(new THREE.RingGeometry(.17,.21,40).rotateX(-Math.PI/2),m),d=new THREE.Mesh(new THREE.CircleGeometry(.05,24).rotateX(-Math.PI/2),m);g.add(r,d);g.visible=false;g.renderOrder=12;r.renderOrder=d.renderOrder=12;S.add(g);this.ring=g;}
  async load(){const b=new DataView(await gz('data/walk/floor.gz'));this.w=b.getUint32(0,true);this.h=b.getUint32(4,true);this.x0=b.getFloat32(8,true);this.y0=b.getFloat32(12,true);this.k=b.getFloat32(16,true);this.f=new Uint8Array(b.buffer,20);}
  // distance to the nearest thing on the floor (negative inside of it), three.js axes
  room(x,z){if(!this.f)return 1;const u=Math.max(0,Math.min(this.w-1.001,(x-this.x0)*this.k-.5)),v=Math.max(0,Math.min(this.h-1.001,(-z-this.y0)*this.k-.5)),i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,F=this.f,W=this.w,o=j*W+i;return((F[o]*(1-a)+F[o+1]*a)*(1-b)+(F[o+W]*(1-a)+F[o+W+1]*a)*b-60)/100-BODY;}
  // the same with the people who stand there
  clear(x,z){let c=this.room(x,z);for(const n in this.G.person){const p=this.G.person[n],b=p.body;if(!b||!p.vis||p.off)continue;const d=Math.hypot(x-b.pel.x-b.off.x,z-b.pel.z-b.off.z)-.47;if(d<c)c=d;}return c;}
  // a step that ends beside things, not inside them
  step(x,z,dx,dz){const c0=this.clear(x,z);/* somebody stands in the way: after a moment the person makes room */{const l=Math.hypot(dx,dz);let w=null;for(const n in this.G.person){const p=this.G.person[n],b=p.body;if(!b||!p.vis||p.off)continue;const ax=b.pel.x+b.off.x-x,az=b.pel.z+b.off.z-z,d=Math.hypot(ax,az);if(d<.56&&(ax*dx+az*dz)/(d*l)>.55)w=b;}this.ask=w?(this.ask||0)+l:0;if(w&&this.ask>.22)w.yield(dx*.8,dz*.8,(a,b)=>this.room(a,b));}const C=(a,b)=>this.clear(a,b),good=(a,b)=>{const c=C(a,b);return c>=0||c>c0+1e-4;};if(good(x+dx,z+dz))return[dx,dz];const e=.03,gx=C(x+e,z)-C(x-e,z),gz=C(x,z+e)-C(x,z-e),l=Math.hypot(gx,gz);if(l>1e-4){const n=(dx*gx+dz*gz)/l,ax=dx-Math.min(0,n)*gx/l,az=dz-Math.min(0,n)*gz/l;for(const k of[1,.5])if(good(x+ax*k,z+az*k))return[ax*k,az*k];const ox=ax+gx/l*.006,oz=az+gz/l*.006;if(good(x+ox,z+oz))return[ox,oz];}return[0,0];}
  // moves the room under the student. In the headset the floor of the room gets a new place, on the screen the camera moves
  by(dx,dz,yaw,eye){if(this.R.xr.isPresenting){const T=new THREE.Matrix4().makeTranslation(eye.x+dx,0,eye.z+dz).multiply(new THREE.Matrix4().makeRotationY(yaw)).multiply(new THREE.Matrix4().makeTranslation(-eye.x,0,-eye.z));this.M.premultiply(T);this.apply();}else{this.cam.position.x+=dx;this.cam.position.z+=dz;this.cam.rotation.y+=yaw;}eye.x+=dx;eye.z+=dz;}
  // M: from the student's own floor (base space) to the played room
  apply(){const b=this.G.base;if(!b)return;const p=V(),q=new THREE.Quaternion(),s=V();this.M.clone().invert().decompose(p,q,s);this.R.xr.setReferenceSpace(b.getOffsetReferenceSpace(new XRRigidTransform({x:p.x,y:p.y,z:p.z},{x:q.x,y:q.y,z:q.z,w:q.w})));}
  home(){this.v.set(0,0,0);if(!this.R.xr.isPresenting){this.cam.position.set(0,1.6,0);this.cam.rotation.set(-.12,0,0,'YXZ');}}
  // the direction in which the student looks, flat
  static yaw(cam){const q=cam.getWorldQuaternion(new THREE.Quaternion()),f=new THREE.Vector3(0,0,-1).applyQuaternion(q);if(Math.hypot(f.x,f.z)<.25){f.set(0,Math.sign(-f.y)||1,0).applyQuaternion(q);}return Math.atan2(-f.x,-f.z);}
  update(dt,eye,hands,free){const xr=this.R.xr.isPresenting,G=this.G;let sx=0,sz=0,tr=0;this.moving=false;
    if(free&&xr)for(const o of hands?.s||[]){const g=o.src?.gamepad;if(!g||o.src.hand)continue;const a=g.axes,x=a[2]??a[0]??0,y=a[3]??a[1]??0;if(o.side=='left'){if(Math.hypot(x,y)>.18){sx=x;sz=y;}}else tr=x;}
    if(free&&!xr){const k=this.keys,h=c=>k.has(c)?1:0;sx=h('KeyD')+h('ArrowRight')-h('KeyA')-h('ArrowLeft');sz=h('KeyS')+h('ArrowDown')-h('KeyW')-h('ArrowUp');const l=Math.hypot(sx,sz);if(l>1){sx/=l;sz/=l;}}
    // turning in steps of 30 degrees is easier on the stomach than a slow turn
    if(Math.abs(tr)>.65){if(!this.turned){this.turned=1;this.by(0,0,-Math.sign(tr)*Math.PI/6,eye);}}else if(Math.abs(tr)<.35)this.turned=0;
    const y=Move.yaw(xr?this.R.xr.getCamera():this.cam),c=Math.cos(y),s=Math.sin(y),want=new THREE.Vector3(sx*c+sz*s,0,-sx*s+sz*c).multiplyScalar(1.5);this.v.lerp(want,Math.min(1,dt*(sx||sz?9:14)));
    if(this.v.length()>.02){let dx=this.v.x*dt,dz=this.v.z*dt;const r=Math.hypot(eye.x+dx,eye.z+dz);if(r>this.limit&&r>Math.hypot(eye.x,eye.z)){this.wait=1;dx=dz=0;}if(dx||dz){[dx,dz]=this.step(eye.x,eye.z,dx,dz);if(dx||dz){this.by(dx,dz,0,eye);this.moving=true;}}}else this.wait=0;}
  // bare hands: hold thumb and finger together while pointing at the floor, a ring shows the place; open them to go there
  point(o,on,busy,eye){const a=this.aim;if(on&&!busy){a.o=o;a.t=performance.now();}else if(!on&&a.o===o){const g=this.ring.visible&&this.ok;this.ring.visible=false;a.o=null;if(g){const p=this.ring.position.clone();this.jump?.(()=>this.by(p.x-eye.x,p.z-eye.z,0,eye));}}}
  show(eye,cancel){const a=this.aim;if(!a.o)return;if(cancel||!a.o.src){a.o=null;this.ring.visible=false;return;}if(performance.now()-a.t<330)return;const r=a.o.ray.ray,d=r.direction,t=d.y<-.08?-r.origin.y/d.y:9;if(t>4.5||t<.3){this.ring.visible=false;this.ok=false;return;}const p=new THREE.Vector3().copy(r.origin).addScaledVector(d,t);
    // the nearest free place
    let best=null;for(let k=0;k<=8&&!best;k++)for(let j=0;j<(k?12:1);j++){const x=p.x+Math.cos(j*.5236)*k*.09,z=p.z+Math.sin(j*.5236)*k*.09;if(this.clear(x,z)>.02&&Math.hypot(x,z)<=Math.max(this.limit,Math.hypot(eye.x,eye.z))){best=[x,z];break;}}this.ok=!!best;this.ring.visible=!!best;if(best)this.ring.position.set(best[0],.016,best[1]);}
}
