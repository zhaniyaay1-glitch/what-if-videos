// the room: a light mesh that wears the path-traced 360 picture; extra pictures fill what only shows when the head moves
import * as THREE from 'three'; import {gz} from './people.js';
export async function loadRoom(cfg){const b=await gz('data/room.bin.gz'),d=new DataView(b),nv=d.getUint32(0,true),ni=d.getUint32(4,true);let o=8;const p16=new Int16Array(b,o,nv*3),P=new Float32Array(nv*3);for(let i=0;i<P.length;i++)P[i]=p16[i]/3000;o+=nv*6+(nv%2?2:0);const di=new Int32Array(b.slice(o,o+ni*4)),I=new Uint32Array(ni);let a=0;for(let i=0;i<ni;i++)I[i]=a+=di[i];
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setIndex(new THREE.BufferAttribute(I,1));
  const pic=async u=>{const t=await new THREE.TextureLoader().loadAsync(u);t.colorSpace=THREE.NoColorSpace;t.flipY=false;t.generateMipmaps=false;t.minFilter=t.magFilter=THREE.LinearFilter;return t;};
  // depth of the pictures, prepared once: red = farthest of the 3x3 around, green = nearest within r points. Where green is much nearer, the picture shows the edge of something else
  const HF=new Uint16Array(65536);for(let i=0;i<65536;i++)HF[i]=THREE.DataUtils.toHalfFloat(i/3000);
  const dep=async(u,W,H,cols,rows,r)=>{const u16=new Uint16Array(await gz(u)),h=new Uint16Array(W*H);for(let y=0;y<H;y++){let c=0;for(let x=0;x<W;x++){c=(c+u16[y*W+x])&65535;h[y*W+x]=c;}}
    const w=W/cols,hh=H/rows,o=new Uint16Array(W*H*2),ta=new Uint16Array(w*hh),tb=new Uint16Array(w*hh),tc=new Uint16Array(w*hh),td=new Uint16Array(w*hh);for(let ty=0;ty<rows;ty++)for(let tx=0;tx<cols;tx++){const at=(x,y)=>(ty*hh+y)*W+tx*w+x;
      for(let y=0;y<hh;y++)for(let x=0;x<w;x++){let a=0,b=65535;for(let k=-r;k<=r;k++){const v=h[at((x+k+w)%w,y)];if(v<b)b=v;if(k>=-1&&k<=1&&v>a)a=v;}ta[y*w+x]=a;tb[y*w+x]=b;}
      for(let y=0;y<hh;y++)for(let x=0;x<w;x++){let a=0,b=65535;for(let k=-r;k<=r;k++){const q=Math.min(hh-1,Math.max(0,y+k))*w+x;if(tb[q]<b)b=tb[q];if(k>=-1&&k<=1&&ta[q]>a)a=ta[q];}tc[y*w+x]=a;td[y*w+x]=b;}
      for(let y=0;y<hh;y++){const y0=Math.max(0,y-1)*w,y1=y*w,y2=Math.min(hh-1,y+1)*w;for(let x=0;x<w;x++){const l=(x+w-1)%w,k=(x+1)%w,q=at(x,y)*2;o[q]=HF[tc[y1+x]];o[q+1]=HF[((td[y0+l]+td[y0+x]+td[y0+k]+td[y1+l]+td[y1+x]*2+td[y1+k]+td[y2+l]+td[y2+x]+td[y2+k])/10)|0];}}}
    const t=new THREE.DataTexture(o,W,H,THREE.RGFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t;};
  const n=cfg.extra?cfg.extra.length:0;const bk=cfg.back;const [P0,D0,P1,D1,P2,P3,D3]=await Promise.all([pic(cfg.plate),dep('data/depth0.gz',1920,960,1,1,3),n?pic(cfg.extraPic||'data/extra.webp'):null,n?dep('data/extra_d.gz',1920,960,2,2,1):null,cfg.front?pic(cfg.front.url):null,bk?pic(bk.url):null,bk?dep('data/back_d.gz',...bk.size,1,3,2):null]);
  const m=new THREE.ShaderMaterial({side:THREE.DoubleSide,toneMapped:false,uniforms:{door:{value:0},P0:{value:P0},D0:{value:D0},P1:{value:P1},D1:{value:D1},P2:{value:P2},P3:{value:P3},D3:{value:D3},B:{value:bk?new THREE.Vector4(...bk.uv):new THREE.Vector4(9,9,9,9)},C:{value:(cfg.extra||[]).map(c=>new THREE.Vector3(...c))},F:{value:cfg.front?new THREE.Vector4(...cfg.front.uv):new THREE.Vector4(9,9,9,9)},fade:{value:1}},
   vertexShader:'varying vec3 w;void main(){w=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`precision highp float;varying vec3 w;uniform sampler2D P0,D0,P1,D1,P2,P3,D3;uniform vec4 F,B;uniform float fade,door;${n?`uniform vec3 C[${n}];`:''}
   vec2 uvo(vec3 d){return vec2(atan(d.x,-d.z)*.15915494+.5,.5-asin(clamp(d.y,-1.,1.))*.31830989);}
   vec3 main0(vec2 u){if(u.x>F.x&&u.x<F.z&&u.y>F.y&&u.y<F.w)return texture2D(P2,(u-F.xy)/(F.zw-F.xy)).rgb;return texture2D(P0,u).rgb;}
   void main(){if(door>.002&&w.z<-8.40&&w.z>-8.66&&abs(w.x)<.965&&w.y<2.235&&w.y>.02)discard;vec3 v=w-vec3(0.,1.6,0.);float L=length(v);vec2 u=uvo(v/L);vec3 c;vec2 d=texture2D(D0,u).rg;
    float ok=L<d.r*1.012+.02?smoothstep(.74,.945,d.g/max(L-.03,.05)):-1.;c=main0(u);
    if(ok<.999){vec3 m=c;float best=ok>=0.?.9:3.;if(ok<0.)c*=.6;
     // the same view without the small things, then also without columns and counter, then without furniture: what is really behind them
     vec2 q0=(u-B.xy)/(B.zw-B.xy);if(q0.x>.001&&q0.x<.999&&q0.y>.001&&q0.y<.999)for(int k=0;k<3;k++){vec2 s=vec2(q0.x,(clamp(q0.y,.002,.998)+float(k))/3.),z=texture2D(D3,s).rg;float e=abs(L-z.r)<L*.02+.04?(L*.93-.03<z.g?.05:.5):4.;vec3 t=texture2D(P3,s).rgb;e+=.8-.8*smoothstep(.10,.24,max(t.r,max(t.g,t.b))); /* pitch dark: the floor under a thing that stands on it */ if(e<best){best=e;c=t;}if(best<.1)break;}
     if(best>.3){
     ${Array.from({length:n},(_,i)=>`{vec3 q=w-C[${i}];float l=length(q);vec2 t=uvo(q/l);vec2 s=clamp(t,vec2(.001),vec2(.999))*.5+vec2(${i%2?'.5':'0.'},${i>1?'.5':'0.'});vec2 z=texture2D(D1,s).rg;float e=l<z.r*1.015+.03?(l*.93-.03<z.g?.1+l*.01:1.):2.+min(.9,(l-z.r)*.3);if(e<best){best=e;c=texture2D(P1,s).rgb;}}`).join('\n')}
}
     if(ok>0.)c=mix(c,m,ok);}
    gl_FragColor=vec4(c*fade,1.);}`});
  const mesh=new THREE.Mesh(g,m);mesh.frustumCulled=false;mesh.renderOrder=1;
  // the two middle door wings slide aside; behind them the street, taken from the same picture without the door frame
  const U=m.uniforms,pic1=`uniform sampler2D P0,P2;uniform vec4 F;uniform float fade;vec3 look(vec3 q){vec3 d=normalize(q-vec3(0.,1.6,0.));vec2 u=vec2(atan(d.x,-d.z)*.15915494+.5,.5-asin(clamp(d.y,-1.,1.))*.31830989);if(u.x>F.x&&u.x<F.z&&u.y>F.y&&u.y<F.w)return texture2D(P2,(u-F.xy)/(F.zw-F.xy)).rgb;return texture2D(P0,u).rgb;}`;
  for(const s of[-1,1]){const w=new THREE.PlaneGeometry(.965,2.215);w.translate(s*.4825,1.1275,-8.50);const wm=new THREE.Mesh(w,new THREE.ShaderMaterial({side:THREE.DoubleSide,toneMapped:false,uniforms:{door:U.door,P0:U.P0,P2:U.P2,F:U.F,fade:U.fade},vertexShader:`uniform float door;varying vec3 o,p;void main(){o=position;p=position;p.x+=${s.toFixed(1)}*door*.93;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,fragmentShader:`precision highp float;varying vec3 o,p;${pic1}void main(){if(abs(p.x)>1.02)discard;gl_FragColor=vec4(look(o)*fade,1.);}`}));wm.frustumCulled=false;wm.visible=false;mesh.add(wm);}
  const st=new THREE.Mesh(new THREE.PlaneGeometry(8,6).translate(0,2,-13),new THREE.ShaderMaterial({toneMapped:false,uniforms:{P0:U.P0,P2:U.P2,F:U.F,fade:U.fade},vertexShader:'varying vec3 o;void main(){o=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`precision highp float;varying vec3 o;${pic1}void main(){vec3 d=o-vec3(0.,1.6,0.);vec3 q=vec3(0.,1.6,0.)+d*(8.56/-d.z);float x=q.x;q.x=x+(abs(x)<.24?.46:0.);q.x=clamp(q.x,-.9,.92);q.y=clamp(q.y,.14,2.18);gl_FragColor=vec4(look(q)*fade,1.);}`}));st.frustumCulled=false;st.visible=false;mesh.add(st);
  mesh.userData.open=v=>{U.door.value=v;for(const c of mesh.children)c.visible=v>.002;};return mesh;}
