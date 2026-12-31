// the menu inside the room: pause, start again, another case, leave the game. Works with a finger, a ray and the mouse
import * as THREE from 'three';
const PX=1500,F='"Segoe UI",Roboto,"Noto Sans",sans-serif',W=.66;
export const CASES=[['checkin','Тіркеудің кешігуі','case1.webp'],['ring','Жоғалған сақина','case2.webp'],['noise','Түнгі шу','case3.webp']];
export class Menu{
  constructor(scene){this.g=new THREE.Group();this.g.visible=false;scene.add(this.g);this.c=document.createElement('canvas');this.c.width=PX;this.c.height=PX;this.x=this.c.getContext('2d');this.t=new THREE.CanvasTexture(this.c);this.t.colorSpace=THREE.NoColorSpace;this.t.anisotropy=8;this.t.generateMipmaps=true;this.t.minFilter=THREE.LinearMipmapLinearFilter;
    // written into the depth picture without asking what stands there: walls and people never hide it, the student's hands stay in front of it
    this.m=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:this.t,transparent:true,toneMapped:false,depthFunc:THREE.AlwaysDepth,alphaTest:.5}));this.m.renderOrder=30;this.g.add(this.m);
    this.dot=new THREE.Mesh(new THREE.CircleGeometry(.006,20),new THREE.MeshBasicMaterial({color:0xffd58a,toneMapped:false,transparent:true,depthTest:false}));this.dot.renderOrder=32;this.g.add(this.dot);this.pic={};this.tips=new Map();this.list=[];this.hot=null;}
  async load(){await Promise.all(CASES.map(async([k,,u])=>{const i=new Image();i.src=u;try{await i.decode();this.pic[k]=i;}catch(_){}}));}
  // place: {x,z,yaw,side}: where the student stands and looks; end: the story is over, there is nothing to go on with
  open(place,now,{end=false}={}){this.now=now;this.end=end;this.isOpen=true;this.at=0;const h=end?1010:1270;this.H=h;this.m.scale.set(W,W*h/PX,1);const L=[],X=90,w=PX-2*X;let y=end?90:210;const row=(id,text,hh=130)=>{L.push({id,text,x:X,y,w,h:hh});y+=hh+26;};if(!end)row('go','Жалғастыру');row('again','Басынан бастау');y+=74;this.capY=y-26;const n=CASES.length,cw=(w-2*36)/3;CASES.forEach(([k,t],i)=>L.push({id:'case:'+k,text:t,x:X+i*(cw+36),y,w:cw,h:330,pic:k}));y+=330+44;row('exit','Ойыннан шығу');this.list=L;this.hot=null;this.draw();
    this.g.position.set(place.x,0,place.z);this.g.rotation.set(0,place.yaw,0);const s=place.side||0;this.m.position.set(Math.sin(s)*.60,1.36,-Math.cos(s)*.60);this.m.rotation.set(-.24,-s,0,'YXZ');if(place.view){/* on the screen: right in the middle of the picture */const v=place.view;this.g.position.copy(v.position);this.g.quaternion.copy(v.quaternion);const k=Math.max(.62,W/(2*Math.tan(v.fov*Math.PI/360)*v.aspect)*1.06,W*h/PX/(2*Math.tan(v.fov*Math.PI/360))*1.06);this.m.position.set(0,0,-k);this.m.rotation.set(0,0,0);}this.g.visible=true;this.dot.visible=false;this.tips.clear();this.g.updateMatrixWorld(true);}
  close(){this.isOpen=false;this.g.visible=false;}
  draw(){const g=this.x,h=this.H;g.clearRect(0,0,PX,PX);g.save();g.beginPath();g.roundRect(6,6,PX-12,h-12,60);g.fillStyle='#1d1510';g.fill();g.lineWidth=6;g.strokeStyle='#a58654';g.stroke();g.textAlign='center';g.textBaseline='middle';if(!this.end){g.fillStyle='#fff6e4';g.font=`600 76px ${F}`;g.fillText('Үзіліс',PX/2,120);}g.fillStyle='#d9b77a';g.font=`600 50px ${F}`;g.fillText('Басқа кейс',PX/2,this.capY-22);
    for(const b of this.list){const on=this.hot===b,now=b.pic&&b.pic===this.now;g.beginPath();g.roundRect(b.x,b.y,b.w,b.h,34);g.fillStyle=b.pic?'#2b1f16':on?'#f0c46c':b.id=='exit'?'#3a2a1d':b.id=='go'?'#d9a441':'#4a3726';g.fill();
      if(b.pic){const i=this.pic[b.pic],ph=b.w*9/16;g.save();g.beginPath();g.roundRect(b.x,b.y,b.w,b.h,34);g.clip();if(i)g.drawImage(i,b.x,b.y,b.w,ph);g.restore();g.fillStyle=now?'#ffd58a':'#fff6e4';let s=44;do{g.font=`600 ${s}px ${F}`;s-=2;}while(g.measureText(b.text).width>b.w-30&&s>26);g.fillText(b.text,b.x+b.w/2,b.y+ph+(b.h-ph)/2);}
      else{g.fillStyle=on||b.id=='go'?'#1c1209':'#fff6e4';g.font=`600 58px ${F}`;g.fillText(b.text,b.x+b.w/2,b.y+b.h/2+3);}
      g.lineWidth=on?12:now?7:3;g.strokeStyle=on?'#ffe2a8':now?'#d9a441':'#6d543c';g.beginPath();g.roundRect(b.x,b.y,b.w,b.h,34);g.stroke();}g.restore();
    // the texture is square: only the upper part is used
    const uv=this.m.geometry.attributes.uv,v0=1-h/PX;uv.setXY(0,0,1);uv.setXY(1,1,1);uv.setXY(2,0,v0);uv.setXY(3,1,v0);uv.needsUpdate=true;this.t.needsUpdate=true;}
  // where on the panel is this place? [x, y] in points of the picture
  pt(l){return[(l.x+.5)*PX,(.5-l.y)*this.H];}
  find(x,y,m=0){return this.list.find(b=>x>b.x-m&&x<b.x+b.w+m&&y>b.y-m&&y<b.y+b.h+m)||null;}
  // rays, tips as for the cards; gives the id of the chosen button when a finger goes through it
  update(dt,rays,tips){if(!this.isOpen)return null;this.at+=dt;let hot=null,got=null,dot=null;this.g.updateMatrixWorld(true);for(const r of rays){const h=r.intersectObject(this.m,false)[0];if(h){const l=this.m.worldToLocal(h.point.clone()),b=this.find(...this.pt(l));dot=h.point;if(b)hot=b;}}
    for(const [id,p] of tips){const l=this.m.worldToLocal(p.clone()),z=l.z/* the depth has no scale */;if(Math.abs(l.x)>.56||Math.abs(l.y)>.56||z>.12||z<-.06){this.tips.delete(id);continue;}const b=this.find(...this.pt(l)),was=this.tips.get(id);if(b)hot=b;dot=null;if(b&&was!==undefined&&was>.006&&z<=.006&&this.at>.5)got=b;this.tips.set(id,z);}
    if(dot){this.dot.visible=true;this.dot.position.copy(this.g.worldToLocal(dot.clone())).add(new THREE.Vector3(0,.001,.003));this.dot.rotation.copy(this.m.rotation);}else this.dot.visible=false;
    if(hot!==this.hot){this.hot=hot;this.draw();}return got?.id||null;}
  pick(){return this.isOpen&&this.at>.3&&this.hot?this.hot.id:null;}
}
// a small button on the back of the left wrist for bare hands: turn the wrist up like looking at a watch and touch it
export class Wrist{
  constructor(scene){const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d');g.beginPath();g.arc(64,64,60,0,7);g.fillStyle='#d9a441';g.fill();g.strokeStyle='#1c1209';g.lineWidth=11;g.lineCap='round';for(const y of[42,64,86]){g.beginPath();g.moveTo(36,y);g.lineTo(92,y);g.stroke();}const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.NoColorSpace;this.m=new THREE.Mesh(new THREE.CircleGeometry(.019,32),new THREE.MeshBasicMaterial({map:t,transparent:true,toneMapped:false,side:THREE.DoubleSide}));this.m.renderOrder=9;this.m.visible=false;scene.add(this.m);this.was=1;}
  update(eye,hands){this.m.visible=false;const L=hands.s.find(o=>o.side=='left'&&o.src?.hand),R=hands.s.find(o=>o.side=='right'&&o.src?.hand);if(!L||!L.ok)return false;const p=L.pose[0].p,q=L.pose[0].q,up=new THREE.Vector3(0,1,0).applyQuaternion(q),back=new THREE.Vector3(0,0,1).applyQuaternion(q),at=p.clone().addScaledVector(up,.034).addScaledVector(back,.035),to=eye.clone().sub(at).normalize();if(up.dot(to)<.55||at.distanceTo(eye)>.75)return false;
    this.m.visible=true;this.m.position.copy(at);this.m.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1),up);if(!R||!R.ok)return false;const d=R.pose[17].p.distanceTo(at),hit=this.was>.03&&d<=.026;this.was=d;return hit;}
}
