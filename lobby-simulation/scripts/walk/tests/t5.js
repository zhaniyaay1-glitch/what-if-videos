(async()=>{const o={},r=v=>[v.x,v.y,v.z].map(x=>+x.toFixed(2));try{H.light();G.from=1;document.getElementById('vr').click();await H.until(()=>G.R.xr.isPresenting);await G.hands.ready;await H.frames(6);G.move.limit=99;
 const Rr=xrd.hands.right,L=xrd.hands.left,O=G.hands.s.find(x=>x.side=='right'),OL=G.hands.s.find(x=>x.side=='left');o.src=[!!O.src?.hand,!!OL.src?.hand];
 const local=()=>G.move.M.clone().invert();
 // a point of the played room -> the raw place; orientation: from the raw yaw
 const put=(h,p,pitch,yaw,roll=0)=>{const a=p.clone().applyMatrix4(local());h.position.set(a.x,a.y,a.z);const q=G.cam.quaternion.clone().setFromEuler(G.cam.rotation.clone().set(pitch,yaw+G.yaw0,roll,'YXZ'));h.quaternion.set(q.x,q.y,q.z,q.w);};
 {const e=local().elements;G.yaw0=Math.atan2(-e[8]*-1,e[0]);}
 const e0=H.eye();o.eye0=r(e0);
 // point at the floor to the right and behind the desk, pinch and hold
 for(const dy of[-1.2]){put(Rr,e0.clone().add(e0.clone().set(.25,-.3,-.15)),-.5,-1.57);await H.frames(4);const ry=O.ray.ray;o.ray=[r(ry.origin),r(ry.direction)];Rr.updatePinchValue(1);await H.s(500);await H.frames(4);o.ring=[G.move.ring.visible,r(G.move.ring.position),G.move.ok];Rr.updatePinchValue(0);await H.frames(3);await H.s(700);o.eye1=r(H.eye());}
 // a short pinch does not move
 Rr.updatePinchValue(1);await H.s(90);Rr.updatePinchValue(0);await H.s(500);o.eye2=r(H.eye());
 // the wrist: turn the left wrist to the face, touch it with the right index finger
 const e1=H.eye();for(const rl of[0,1.57,3.14,-1.57]){put(L,e1.clone().add(e1.clone().set(.35,-.25,0)),0,-1.57,rl);await H.frames(3);if(G.wrist.m.visible){o.roll=rl;break;}}
 o.wrist=G.wrist.m.visible;if(o.wrist){for(let k=0;k<3;k++){const t=G.wrist.m.position.clone(),tip=O.pose[17].p,c=Rr.position,a=t.applyMatrix4(local()),b=tip.clone().applyMatrix4(local());if(k==0)a.y+=.12;c.set(c.x+a.x-b.x,c.y+a.y-b.y,c.z+a.z-b.z);await H.frames(3);}o.pause=[G.paused,G.menu.isOpen,G.sound.ctx.state];}
 // choose with a finger: press «go»
 if(G.paused){await H.s(500);const m=G.menu,b=m.list.find(x=>x.id=='go');for(const dz of[.12,.05,.0,-.005]){const p=m.m.localToWorld(e1.clone().set((b.x+b.w/2)/1500-.5,.5-(b.y+b.h/2)/m.H,dz)).applyMatrix4(local()),t=O.pose[17].p.clone().applyMatrix4(local()),c=Rr.position;c.set(c.x+p.x-t.x,c.y+p.y-t.y,c.z+p.z-t.z);await H.frames(3);}await H.s(200);o.after=[G.paused,G.menu.isOpen,G.sound.ctx.state];}
 }catch(e){o.err=String(e.stack||e);}return o})()
