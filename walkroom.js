// the same room for a student who walks around: path-traced pictures from eleven places, and two small low ones for what is hidden under the desk. The two nearest ones are shown sharp and melt into each other, the others fill what these two cannot see
import * as THREE from 'three'; import {gz} from './people.js';
const V3=THREE.Vector3;
export async function loadWalk(R,home,cfg,room){ // home: the room seen from the desk (its uniforms are shared), room: the file of the case
  const J=await(await fetch('data/walk/walk.json')).json(),D='data/walk/',K=cfg.dir,places=[[0,1.6,0],...J.places],N=places.length,pics=[room.plate,...J.places.map((_,i)=>`${D}${K}/w${i}.webp`)],deps=['data/depth0.gz',...J.places.map((_,i)=>`${D}d${i}.gz`)],soft=[D+'sh.webp',...J.places.map((_,i)=>`${D}s${i}.webp`)],file=i=>Object.fromEntries([['pic',pics],['dep',deps],['soft',soft]].map(([k,l])=>[k,new URL(l[i],document.baseURI).href]));
  const wk=new Worker(new URL('./walk.worker.js?2',import.meta.url)),ask={};let id=0,dead=false;wk.onmessage=({data:m})=>{const a=ask[m.id];if(!a||dead)return;if(m.error){delete ask[m.id];a.no(new Error(m.error));}else a.got(m);};
  const job=(m,part)=>new Promise((yes,no)=>{const k=++id;ask[k]={no,got:x=>{if(part&&!part(x))return;delete ask[k];yes(x);}};wk.postMessage({...m,id:k});});
  const gl=R.getContext(),P=R.properties,made=[];
  // textures are filled piece by piece, a little in every frame
  const raw=(target,fmt,w,h,n)=>{const t=gl.createTexture();R.state.activeTexture(gl.TEXTURE0);R.state.bindTexture(target,t);if(n)gl.texStorage3D(target,1,fmt,w,h,n);else gl.texStorage2D(target,1,fmt,w,h);for(const [k,v] of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(target,k,v);const T=n?new THREE.DataArrayTexture(null,w,h,n):new THREE.DataTexture(null,w,h);const p=P.get(T);p.__webglTexture=t;p.__webglInit=true;made.push(t);T.userData={t,target};return T;};
  const queue=[];const put=(T,x,y,z,w,h,fmt,type,buf)=>new Promise(r=>queue.push(()=>{const{t,target}=T.userData;R.state.activeTexture(gl.TEXTURE0);R.state.bindTexture(target,t);for(const f of[gl.UNPACK_FLIP_Y_WEBGL,gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL])gl.pixelStorei(f,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);z===null?gl.texSubImage2D(target,0,x,y,w,h,fmt,type,buf):gl.texSubImage3D(target,0,x,y,z,w,h,1,fmt,type,buf);r();}));
  const low=raw(gl.TEXTURE_2D_ARRAY,gl.RGBA8,1920,960,N),lowD=raw(gl.TEXTURE_2D_ARRAY,gl.RG16F,960,480,N),slot=[0,1].map(()=>({c:raw(gl.TEXTURE_2D,gl.RGBA8,3840,1920),d:raw(gl.TEXTURE_2D,gl.RG16F,1920,960),of:-1,s:0,ready:false,job:0}));
  // the model
  const [{buf:b},tint]=await Promise.all([job({do:'mesh',url:new URL(D+'mesh.gz',document.baseURI).href}),gz(`${D}${K}/c.gz`).catch(()=>null)]),h=new DataView(b),nv=h.getUint32(0,true),ni=h.getUint32(4,true),nc=h.getUint32(8,true),tab=new Float32Array(b,12,nc*6);let o=12+nc*24;const q=new Int16Array(b,o,nv*3),pos=new Float32Array(nv*3);for(let k=0;k<3;k++){let a=0;for(let i=0;i<nv;i++){a=(a+q[k*nv+i])<<16>>16;pos[i*3+k]=a/3000;}}o+=nv*6+(nv%2?2:0);const di=new Int32Array(b,o,ni),I=new Uint32Array(ni);{let a=0;for(let i=0;i<ni;i++)I[i]=a+=di[i];}
  const own=new Uint8Array(nv*3).fill(90);if(tint){const t=new Uint8Array(tint);for(let k=0;k<3;k++){let a=0;for(let i=0;i<nv;i++)own[i*3+k]=a=(a+t[k*nv+i])&255;}}
  const out=await new THREE.TextureLoader().loadAsync(`${D}${K}/street.webp`);out.colorSpace=THREE.NoColorSpace;out.generateMipmaps=false;out.minFilter=out.magFilter=THREE.LinearFilter;out.flipY=false;R.initTexture(out);
  const U=home.material.uniforms,u={door:U.door,lift:U.lift,mixv:U.mixv,fade:U.fade,P0:U.P0,P2:U.P2,F:U.F,low:{value:low},lowD:{value:lowD},HA:{value:slot[0].c},DA:{value:slot[0].d},HB:{value:slot[1].c},DB:{value:slot[1].d},ia:{value:0},ib:{value:0},sa:{value:0},sb:{value:0},wb:{value:0},street:{value:out},C:{value:places.map(p=>new V3(...p))}};
  const see=(X)=>`vec4 see${X}(vec3 w){vec3 v=w-C[i${X.toLowerCase()}];float L=length(v);v/=L;vec2 u=uvo(v);vec2 d;vec4 c;ivec2 e=ivec2(u*vec2(1919.99,959.99));if(s${X.toLowerCase()}<.999){d=texture(lowD,vec3(u,float(i${X.toLowerCase()}))).rg;c=texture(low,vec3(u,float(i${X.toLowerCase()})));}if(s${X.toLowerCase()}>.001){d=texture2D(D${X},u).rg;vec4 k=texture2D(H${X},u);if(i${X.toLowerCase()}==0&&u.x>F.x&&u.x<F.z&&u.y>F.y&&u.y<F.w)k.rgb=texture2D(P2,(u-F.xy)/(F.zw-F.xy)).rgb;c=mix(c,k,s${X.toLowerCase()});}return vec4(c.rgb,sure(v,L,d,.012)*open_(v)*beside(texelFetch(low,ivec3(e,i${X.toLowerCase()}),0).a,C[i${X.toLowerCase()}]));}`;
  const FAR='vec3 far(vec3 d){return texture2D(street,vec2(atan(d.x,-d.z)*.31830989+.5,.5-asin(clamp(d.y,-1.,1.))*.31830989)).rgb;}';
  const m=new THREE.ShaderMaterial({side:THREE.DoubleSide,toneMapped:false,uniforms:u,defines:{N},vertexShader:`attribute vec3 tint;varying vec3 w,own;uniform float door;void main(){w=position;own=tint;vec3 p=position;
#ifdef WING
 p.x+=WING*door*.93;
#endif
 gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
   fragmentShader:`precision highp float;precision highp int;precision highp sampler2DArray;varying vec3 w,own;uniform sampler2DArray low,lowD;uniform sampler2D HA,DA,HB,DB,P2;uniform vec4 F;uniform int ia,ib;uniform float sa,sb,wb,fade,door,lift,mixv;uniform vec3 C[N];uniform sampler2D street;vec3 nn;float cv,leaf,level;
   vec2 uvo(vec3 d){return vec2(atan(d.x,-d.z)*.15915494+.5,.5-asin(clamp(d.y,-1.,1.))*.31830989);}
   // how near the same flat surface may come within a few points of a picture; anything nearer is another thing in front of it
   float same(vec3 d,float l){float c=abs(dot(nn,d));return l/(1.+.0085*min(sqrt(max(0.,1.-c*c))/max(c,.02),14.))-.015;}
   // may this place be taken from this picture? 1: it is seen there cleanly
   float sure(vec3 v,float L,vec2 d,float t){return L<d.r*(1.+t)+.02?smoothstep(.90,.97,d.g/max(same(v,L),.05)):0.;}
   // a picture taken almost along a surface shows it smeared: 0 when the student looks at it much more directly
   // ... and 0 from behind: a thin board has another side. Leaves look alike from both sides
   float open_(vec3 v){float c=dot(nn,v);return c<0.&&leaf<.5?0.:1.-smoothstep(2.5,6.,cv/max(abs(c),.001));}
   // the glass of the entrance: the street is far away, the same picture for every place; the lobby is reflected in the glass, more when seen from the side
   vec3 light(vec3 y){y=pow(y,vec3(2.2));vec3 a=2.51-2.43*y,b=.03-.59*y;return (sqrt(b*b+.56*a*y)-b)/(2.*a);}
   ${FAR}
   vec3 glass(vec3 w,vec3 vd){vec3 s=light(far(vd)),r=vec3(vd.xy,abs(vd.z));
     float c=max(cv,.02),g=sqrt(1.3104+c*c),a=(g-c)/(g+c),b=(c*(g+c)-1.)/(c*(g-c)+1.),f=.5*a*a*(1.+b*b);
     vec3 t=(vec3(r.x>0.?7.:-7.,r.y>0.?3.4:0.,1.7)-w)/(r+vec3(r.x>0.?1e-4:-1e-4,r.y>0.?1e-4:-1e-4,1e-4));vec3 v=normalize(w+r*min(min(t.x,t.y),t.z)-C[2]);
     vec3 x=s*(1.-f)+light(texture(low,vec3(uvo(v),2.)).rgb)*f;return pow(clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.),vec3(1./2.2));}
   // beside the edge of something nearer a picture fades out, the more the farther the student is from its place: no outlines of leaves and posts on shiny surfaces
   // the same number tells level surfaces from the others: the foot of a post does not belong on the floor behind it
   float side(float a){float q=floor(a*255.+.5);return level>0.&&q<83.?0.:mod(q,84.)*.0125+.05;}
   float beside(float a,vec3 c){return mix(1.,side(a),smoothstep(.02,.25,distance(cameraPosition,c)));}
   ${see('A')}${see('B')}
   void main(){
#ifdef OPEN
 if(mixv<1.&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>=mixv)discard;
#endif
#ifdef LIFT
 if(lift>.002&&w.x>7.035&&w.x<7.25&&w.z<-3.02&&w.z>-4.38&&w.y<2.2&&w.y>.012)discard;
#endif
    vec3 at=w;
#ifdef WING /* one of the two middle wings of the door: the same things, moved aside */
 at.x+=WING*door*.93;if(w.z>-8.0||w.z<-9.2||abs(w.x)>.965||w.y>2.235||w.y<.02||w.x*WING<0.||abs(at.x)>.966)discard;
#elif defined(OPEN)
 if(door>.002){if(w.z<-8.0&&w.z>-9.2&&abs(w.x)<.965&&w.y<2.235&&w.y>.02)discard;if(w.z<-8.66&&w.y<.1){gl_FragColor=vec4(far(normalize(w-cameraPosition))*fade,1.);return;}}
#endif
    nn=normalize(cross(dFdx(w),dFdy(w)));vec3 vd=normalize(at-cameraPosition);cv=dot(nn,vd);if(cv<0.){cv=-cv;nn=-nn;}
    if(abs(w.z+8.56)<.012&&abs(nn.z)>.9&&abs(w.x)<2.&&w.y>.05&&w.y<2.8){gl_FragColor=vec4(glass(at,vd)*fade,1.);return;}
    leaf=step(own.r*1.04,own.g);level=abs(nn.y)>.99?1.:-1.;vec4 a=seeA(w),b=vec4(0.);if(wb>.001||a.a<.996)b=seeB(w);
    float p=(1.-wb)*a.a+wb*(1.-b.a)*a.a,q=wb*b.a+(1.-wb)*(1.-a.a)*b.a;vec3 c=a.rgb*p+b.rgb*q;
    float z=p+q,few=1.-smoothstep(.05,.3,z);if(few<.996)c/=max(z,.004);if(few>.004){vec3 s=vec3(0.),t=own;float g=0.,best=9.;for(int i=0;i<N;i++){vec3 v=w-C[i];float L=length(v);v/=L;vec2 u=uvo(v),d=texture(lowD,vec3(u,float(i))).rg;float k=sure(v,L,d,.015),f=1.-dot(v,vd)+.02*L;vec3 x=texture(low,vec3(u,float(i))).rgb;float xa=side(texelFetch(low,ivec3(ivec2(u*vec2(1919.99,959.99)),i),0).a);if(k>.01){k*=(open_(v)*xa+.00002)/((f+.03)*(f+.03));s+=x*k;g+=k;}else if(xa>.01&&L<d.r*1.03+.05&&d.g>L*.8&&dot(nn,v)>0.){float e=1.-d.g/L;if(e<best){best=e;t=x;}}}
      c=mix(few<.996?c:vec3(0.),g>1e-7?s/g:mix(t,own,smoothstep(.0,.2,best)),few);}
    gl_FragColor=vec4(c*fade,1.);}`});
  const m2=m.clone();m2.uniforms=m.uniforms;m2.defines={N,OPEN:1,...(room.lift?{LIFT:1}:{})};
  const A=new THREE.BufferAttribute(pos,3),T=new THREE.BufferAttribute(own,3,true),X=new THREE.BufferAttribute(I,1),group=new THREE.Group(),parts=[];for(let i=0;i<nc;i++){const [s,n,x,y,z,r]=tab.subarray(i*6,i*6+6),g=new THREE.BufferGeometry();g.setAttribute('position',A);g.setAttribute('tint',T);g.setIndex(X);g.setDrawRange(s,n);g.boundingSphere=new THREE.Sphere(new V3(x,y,z),r);const e=new THREE.Mesh(g,m);e.position.set(0,0,0);e.renderOrder=1;e.userData={mid:new V3(x,y,z),r};parts.push(e);group.add(e);}
  group.visible=false;
  // while the door is open: its two wings and, far behind them, the street
  const gate=new THREE.Group();gate.visible=false;group.add(gate);{const t=[],t0=performance.now();for(let i=0;i<ni;i+=3){const a=I[i]*3,z=pos[a+2];if(z>-8.40||z<-8.70)continue;const b=I[i+1]*3,c=I[i+2]*3;if(Math.min(pos[a],pos[b],pos[c])<.965&&Math.max(pos[a],pos[b],pos[c])>-.965&&Math.min(pos[a+1],pos[b+1],pos[c+1])<2.235&&Math.max(pos[a+1],pos[b+1],pos[c+1])>.02)t.push(I[i],I[i+1],I[i+2]);}gate.userData={n:t.length/3,ms:performance.now()-t0};
   for(const s of[-1,1]){const g=new THREE.BufferGeometry();g.setAttribute('position',A);g.setAttribute('tint',T);g.setIndex(t);const x=m.clone();x.uniforms=u;x.defines={N,OPEN:1,WING:s.toFixed(1)};const e=new THREE.Mesh(g,x);e.frustumCulled=false;e.renderOrder=1;gate.add(e);}
   const sky=new THREE.Mesh(new THREE.SphereGeometry(40,24,16),new THREE.ShaderMaterial({side:THREE.BackSide,toneMapped:false,depthWrite:false,uniforms:{street:u.street,fade:u.fade},vertexShader:'varying vec3 w;void main(){w=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`precision highp float;varying vec3 w;uniform sampler2D street;uniform float fade;${FAR}void main(){if(w.z>-8.7)discard;gl_FragColor=vec4(far(normalize(w-cameraPosition))*fade,1.);}`}));sky.frustumCulled=false;sky.renderOrder=2;gate.add(sky);}
  // small pictures first: with them one can already walk
  const lost=new Set(),near=places.map((p,i)=>[Math.hypot(p[0],p[2]),i]).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);
  const small=(async()=>{for(const i of near){let x=null;for(let k=0;k<2&&!x&&!dead;k++)x=await job({do:'low',...file(i)}).catch(()=>null);if(dead)return;if(!x){lost.add(i);if(N-lost.size<(globalThis.walkLeast||9))throw new Error('pictures are missing');continue;}const c=new Uint8Array(x.pic),H=240;for(let y=0;y<960;y+=H)await put(low,0,y,i,1920,H,gl.RGBA,gl.UNSIGNED_BYTE,c.subarray(y*7680,(y+H)*7680));await put(lowD,0,0,i,960,480,gl.RG,gl.HALF_FLOAT,new Uint16Array(x.dep));W.got++;}
    await R.compileAsync(group,new THREE.PerspectiveCamera()).catch(()=>{});W.ready=true;})();
  async function sharp(s,i){s.of=i;s.s=0;s.ready=false;const n=++s.job;try{let chain=Promise.resolve();await job({do:'high',...file(i)},x=>{if(s.job!==n||dead)return!!x.last;chain=x.dep?put(s.d,0,0,null,1920,960,gl.RG,gl.HALF_FLOAT,new Uint16Array(x.dep)):put(s.c,0,x.y,null,3840,x.h,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(x.pic));return!!x.last;});await chain;if(s.job===n)s.ready=true;}catch(e){console.warn('walk:',e.message);if(s.job===n)s.of=-1;}}
  const W={group,warm:0,mats:[m,m2],pump(){queue.shift()?.();},wear(mix){const M=mix||U.door.value>.002||U.lift.value>.002?m2:m;for(const e of parts)e.material=M;gate.visible=U.door.value>.002;},
    // both looks are prepared once in small, long before the first step
    warming(on){if(on){group.visible=gate.visible=true;for(const e of parts)e.visible=false;for(const[i,M]of[[0,m],[1,m2]]){const e=parts[i];e.visible=true;e.material=M;e.frustumCulled=false;e.userData.full??=e.geometry.drawRange.count;e.geometry.setDrawRange(e.geometry.drawRange.start,3);}}else{gate.visible=false;for(const e of parts){e.visible=true;e.frustumCulled=true;if(e.userData.full)e.geometry.setDrawRange(e.geometry.drawRange.start,e.userData.full);}}},
    got:0,ready:false,small,slot,places,lost,
    // eye: where the student's head is. on: the student is away from the desk
    update(eye,dt,on,all){for(let k=0;k<(all?1e4:1)&&queue.length;k++)queue.shift()();if(!W.ready)return;if(!on&&!W.near)return;
      const d=places.map((p,i)=>[lost.has(i)||i>=N-(J.fill||0)?1e9:Math.hypot(eye.x-p[0],eye.y-p[1],eye.z-p[2]),i]),byd=[...d].sort((a,b)=>a[0]-b[0]);
      // which two are kept sharp: a change needs a clear difference, so that nothing flickers between two places
      const now=slot.map(s=>s.of),far=k=>k<0?1e9:d[k][0];for(const[x,i]of byd.slice(0,2)){if(now.includes(i))continue;const j=far(now[0])>=far(now[1])?0:1;if(x<far(now[j])-.18){now[j]=i;sharp(slot[j],i);}}
      const [a,c]=slot,da=Math.max(.01,far(a.of)),db=Math.max(.01,far(c.of)),third=byd.find(([,i])=>i!==a.of&&i!==c.of)[0],wa=Math.max(0,1/da-1/third),wb=Math.max(0,1/db-1/third);let t=wa+wb>0?wb/(wa+wb):da<=db?0:1;const f=x=>{x=Math.min(1,Math.max(0,(x-.2)/.6));return x*x*(3-2*x);};t=f(t);
      u.ia.value=Math.max(0,a.of);u.ib.value=Math.max(0,c.of);u.wb.value+=(t-u.wb.value)*(all?1:Math.min(1,dt*6));for(const s of slot)if(s.ready)s.s=all?1:Math.min(1,s.s+dt*2.5);u.sa.value=a.s;u.sb.value=c.s;
      this.wear(false);
      // near cells first
      for(const e of parts)e.renderOrder=1+Math.max(0,e.userData.mid.distanceTo(eye)-e.userData.r)*.001;},
    end(){dead=true;wk.terminate();for(const t of made)gl.deleteTexture(t);out.dispose();for(const e of parts)e.geometry.dispose();m.dispose();for(const e of gate.children){e.geometry.dispose();e.material.dispose();}m2.dispose();}};
  return W;}
