// the room: a light mesh that wears the path-traced 360 picture; extra pictures fill what only shows when the head moves
import * as THREE from 'three'; import {gz} from './people.js';
export async function loadRoom(cfg){const b=await gz('data/room.bin.gz'),d=new DataView(b),nv=d.getUint32(0,true),ni=d.getUint32(4,true);let o=8;const p16=new Int16Array(b,o,nv*3),P=new Float32Array(nv*3);for(let i=0;i<P.length;i++)P[i]=p16[i]/3000;o+=nv*6+(nv%2?2:0);const di=new Int32Array(b.slice(o,o+ni*4)),I=new Uint32Array(ni);let a=0;for(let i=0;i<ni;i++)I[i]=a+=di[i];
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setIndex(new THREE.BufferAttribute(I,1));
  const pic=async u=>{const t=await new THREE.TextureLoader().loadAsync(u);t.colorSpace=THREE.NoColorSpace;t.flipY=false;t.generateMipmaps=false;t.minFilter=t.magFilter=THREE.LinearFilter;return t;};
  const dep=async(u,W,H)=>{const u16=new Uint16Array(await gz(u)),h=new Uint16Array(W*H);for(let y=0;y<H;y++){let c=0;for(let x=0;x<W;x++){c=(c+u16[y*W+x])&65535;h[y*W+x]=THREE.DataUtils.toHalfFloat(c/3000);}}const t=new THREE.DataTexture(h,W,H,THREE.RedFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;return t;};
  const n=cfg.extra?cfg.extra.length:0;const [P0,D0,P1,D1,P2]=await Promise.all([pic(cfg.plate),dep('data/depth0.gz',1920,960),n?pic('data/extra.webp'):null,n?dep('data/extra_d.gz',1920,960):null,cfg.front?pic(cfg.front.url):null]);
  const m=new THREE.ShaderMaterial({side:THREE.DoubleSide,toneMapped:false,uniforms:{P0:{value:P0},D0:{value:D0},P1:{value:P1},D1:{value:D1},P2:{value:P2},C:{value:(cfg.extra||[]).map(c=>new THREE.Vector3(...c))},F:{value:cfg.front?new THREE.Vector4(...cfg.front.uv):new THREE.Vector4(9,9,9,9)},fade:{value:1}},
   vertexShader:'varying vec3 w;void main(){w=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`precision highp float;varying vec3 w;uniform sampler2D P0,D0,P1,D1,P2;uniform vec4 F;uniform float fade;${n?`uniform vec3 C[${n}];`:''}
   vec2 uvo(vec3 d){return vec2(atan(d.x,-d.z)*.15915494+.5,.5-asin(clamp(d.y,-1.,1.))*.31830989);}
   float dmax(sampler2D D,vec2 u,vec2 e){return max(max(texture2D(D,u+e*vec2(.5,.5)).r,texture2D(D,u+e*vec2(-.5,.5)).r),max(texture2D(D,u+e*vec2(.5,-.5)).r,texture2D(D,u+e*vec2(-.5,-.5)).r));}
   void main(){vec3 v=w-vec3(0.,1.6,0.);float L=length(v);vec2 u=uvo(v/L);vec3 c;float d=dmax(D0,u,vec2(1./1920.,1./960.));
    if(L<d*1.012+.02){ if(u.x>F.x&&u.x<F.z&&u.y>F.y&&u.y<F.w)c=texture2D(P2,(u-F.xy)/(F.zw-F.xy)).rgb;else c=texture2D(P0,u).rgb; }
    else{ float best=1e9;c=texture2D(P0,u).rgb*.6;
     ${Array.from({length:n},(_,i)=>`{vec3 q=w-C[${i}];float l=length(q);vec2 t=uvo(q/l);vec2 s=clamp(t,vec2(.001),vec2(.999))*.5+vec2(${i%2?'.5':'0.'},${i>1?'.5':'0.'});float e=l-dmax(D1,s,vec2(1./1920.,1./960.));if(e<best){best=e;if(e<.03+l*.012||true)c=texture2D(P1,s).rgb;}}`).join('\n')} }
    gl_FragColor=vec4(c*fade,1.);}`});
  const mesh=new THREE.Mesh(g,m);mesh.frustumCulled=false;mesh.renderOrder=1;return mesh;}
