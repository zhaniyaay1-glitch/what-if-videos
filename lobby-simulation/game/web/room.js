// the room: a light mesh that wears the path-traced 360 picture; extra pictures fill what only shows when the head moves
import * as THREE from 'three'; import {gz} from './people.js';
export async function loadRoom(cfg){const b=await gz('data/room2.bin.gz'),d=new DataView(b),nv=d.getUint32(0,true),ni=d.getUint32(4,true);let o=8;const p16=new Int16Array(b,o,nv*3),P=new Float32Array(nv*3);for(let i=0;i<P.length;i++)P[i]=p16[i]/3000;o+=nv*6+(nv%2?2:0);const di=new Int32Array(b.slice(o,o+ni*4)),I=new Uint32Array(ni);let a=0;for(let i=0;i<ni;i++)I[i]=a+=di[i];
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));
  // near things first: what stands behind them is then not calculated for nothing
  {const n=ni/3,key=new Float32Array(n),ord=new Uint32Array(n);for(let t=0;t<n;t++){let m=1e9;for(let k=0;k<3;k++){const j=I[t*3+k]*3,x=P[j],y=P[j+1]-1.6,z=P[j+2],q=x*x+y*y+z*z;if(q<m)m=q;}key[t]=m;ord[t]=t;}ord.sort((a,b)=>key[a]-key[b]);const J=new Uint32Array(ni);for(let t=0;t<n;t++){const o=ord[t]*3;J[t*3]=I[o];J[t*3+1]=I[o+1];J[t*3+2]=I[o+2];}g.setIndex(new THREE.BufferAttribute(J,1));}
  // every point's own colour, for places that no picture shows
  {const t=new Uint8Array(await gz(cfg.tint||'data/room_c.gz')),n=nv,c=new Uint8Array(n*3);for(let k=0;k<3;k++){let a=0;for(let i=0;i<n;i++)c[i*3+k]=a=(a+t[k*n+i])&255;}g.setAttribute('tint',new THREE.BufferAttribute(c,3,true));}
  const pic=async u=>{const t=await new THREE.TextureLoader().loadAsync(u);t.colorSpace=THREE.NoColorSpace;t.flipY=false;t.generateMipmaps=false;t.minFilter=t.magFilter=THREE.LinearFilter;return t;};
  // depth of the pictures, prepared once: red = farthest of the 3x3 around, green = nearest within r points. Where green is much nearer, the picture shows the edge of something else
  const HF=new Uint16Array(65536);for(let i=0;i<65536;i++)HF[i]=THREE.DataUtils.toHalfFloat(i/3000);
  const dep=async(u,W,H,cols,rows,r)=>{const u16=new Uint16Array(await gz(u)),h=new Uint16Array(W*H);for(let y=0;y<H;y++){let c=0;for(let x=0;x<W;x++){c=(c+u16[y*W+x])&65535;h[y*W+x]=c;}}
    const w=W/cols,hh=H/rows,o=new Uint16Array(W*H*2),ta=new Uint16Array(w*hh),tb=new Uint16Array(w*hh),tc=new Uint16Array(w*hh),td=new Uint16Array(w*hh);for(let ty=0;ty<rows;ty++)for(let tx=0;tx<cols;tx++){const at=(x,y)=>(ty*hh+y)*W+tx*w+x;
      for(let y=0;y<hh;y++)for(let x=0;x<w;x++){let a=0,b=65535;for(let k=-r;k<=r;k++){const v=h[at((x+k+w)%w,y)];if(v<b)b=v;if(k>=-1&&k<=1&&v>a)a=v;}ta[y*w+x]=a;tb[y*w+x]=b;}
      for(let y=0;y<hh;y++)for(let x=0;x<w;x++){let a=0,b=65535;for(let k=-r;k<=r;k++){const q=Math.min(hh-1,Math.max(0,y+k))*w+x;if(tb[q]<b)b=tb[q];if(k>=-1&&k<=1&&ta[q]>a)a=ta[q];}tc[y*w+x]=a;td[y*w+x]=b;}
      for(let y=0;y<hh;y++){const y0=Math.max(0,y-1)*w,y1=y*w,y2=Math.min(hh-1,y+1)*w;for(let x=0;x<w;x++){const l=(x+w-1)%w,k=(x+1)%w,q=at(x,y)*2;o[q]=HF[tc[y1+x]];o[q+1]=HF[((td[y0+l]+td[y0+x]+td[y0+k]+td[y1+l]+td[y1+x]*2+td[y1+k]+td[y2+l]+td[y2+x]+td[y2+k])/10)|0];}}}
    const t=new THREE.DataTexture(o,W,H,THREE.RGFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t;};
  const n=cfg.extra?cfg.extra.length:0;const bk=cfg.back;const [P0,D0,P1,D1,P2,P3,D3]=await Promise.all([pic(cfg.plate),dep('data/depth0.gz',1920,960,1,1,3),n?pic(cfg.extraPic||'data/extra.webp'):null,n?dep('data/extra_d.gz',1920,960,2,2,1):null,cfg.front?pic(cfg.front.url):null,bk?pic(bk.url):null,bk?dep('data/back_d.gz',...bk.size,1,3,1):null]);
  const m=new THREE.ShaderMaterial({side:THREE.DoubleSide,toneMapped:false,uniforms:{door:{value:0},lift:{value:0},mixv:{value:0},P0:{value:P0},D0:{value:D0},P1:{value:P1},D1:{value:D1},P2:{value:P2},P3:{value:P3},D3:{value:D3},B:{value:bk?new THREE.Vector4(...bk.uv):new THREE.Vector4(9,9,9,9)},C:{value:(cfg.extra||[]).map(c=>new THREE.Vector3(...c))},F:{value:cfg.front?new THREE.Vector4(...cfg.front.uv):new THREE.Vector4(9,9,9,9)},fade:{value:1}},
   vertexShader:'attribute vec3 tint;varying vec3 w,own;void main(){w=position;own=tint;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`precision highp float;varying vec3 w,own;uniform sampler2D P0,D0,P1,D1,P2,P3,D3;uniform vec4 F,B;uniform float fade,door,lift,mixv;${n?`uniform vec3 C[${n}];`:''}
   vec2 uvo(vec3 d){return vec2(atan(d.x,-d.z)*.15915494+.5,.5-asin(clamp(d.y,-1.,1.))*.31830989);}
   vec3 dirOf(vec2 u){float p=(u.x-.5)*6.2831853,t=(.5-u.y)*3.14159265;return vec3(sin(p)*cos(t),sin(t),-cos(p)*cos(t));}
   vec3 main0(vec2 u){if(u.x>F.x&&u.x<F.z&&u.y>F.y&&u.y<F.w)return texture2D(P2,(u-F.xy)/(F.zw-F.xy)).rgb;return texture2D(P0,u).rgb;}
   // how near the same flat surface may come within a few points of a picture; anything nearer is another thing in front of it
   vec3 nn;float same(vec3 d,float l){float c=abs(dot(nn,d));return l/(1.+.0105*min(sqrt(max(0.,1.-c*c))/max(c,.02),14.))-.015;}
   // pitch dark: the place under a thing that stands there, together with its soft rim
   float mx(vec2 s){vec3 t=texture2D(P3,s).rgb;return max(t.r,max(t.g,t.b));}
   float pit(vec2 s,vec3 t){float m=max(t.r,max(t.g,t.b));if(m>.55)return 0.;const vec2 o=vec2(.0016,.0012);m=min(m,min(min(mx(s+vec2(o.x,0.)),mx(s-vec2(o.x,0.))),min(mx(s+vec2(0.,o.y)),mx(s-vec2(0.,o.y)))));return 1.-smoothstep(.02,.055,m);}
   void main(){nn=normalize(cross(dFdx(w),dFdy(w)));
#ifdef OPEN
 if(mixv>0.&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))<mixv)discard; /* walking away from the desk: the pictures from other places take over */
#endif
#ifdef LIFT
 if(lift>.002&&w.x>7.035&&w.x<7.25&&w.z<-3.02&&w.z>-4.38&&w.y<2.2&&w.y>.012)discard;
#endif
#ifdef OPEN
 if(door>.002&&w.z<-8.0&&w.z>-9.2&&abs(w.x)<.965&&w.y<2.235&&w.y>.02)discard;
#endif
 vec3 v=w-vec3(0.,1.6,0.);float L=length(v);vec2 u=uvo(v/L);vec3 c;vec2 d=texture2D(D0,u).rg;
    float ok=L<d.r*1.012+.02?smoothstep(.90,.97,d.g/max(same(v/L,L),.05)):-1.;float sL=same(v/L,L)*.97;c=main0(u);
    // while the head is almost where the picture was taken, the picture itself is right: nothing has moved apart yet
    vec3 sh=cameraPosition-vec3(0.,1.6,0.);float gap=length(sh-v/L*dot(sh,v/L))*max(0.,1./max(d.g,.1)-1./L);ok=max(ok,1.-smoothstep(.0012,.005,gap));
    if(ok<.999){vec3 m=c;float best=ok>=0.?.9:3.,cl=0.; /* cl: how clean the chosen place is */ if(ok<0.)c*=.6;
     // the same view without the small things, then also without columns and counter, then without furniture: what is really behind them
     vec2 q0=(u-B.xy)/(B.zw-B.xy);if(q0.x>.001&&q0.x<.999&&q0.y>.001&&q0.y<.999)for(int k=0;k<3;k++){vec2 s=vec2(q0.x,(clamp(q0.y,.002,.998)+float(k))/3.),z=texture2D(D3,s).rg;float hc=smoothstep(.93,.985,z.g/max(sL,.05)*.97),e=abs(L-z.r)<L*.02+.04?.05+.45*(1.-hc):4.;vec3 t=texture2D(P3,s).rgb;if(e<best)e+=.8*pit(s,t); /* pitch dark: the floor under a thing that stands on it */ if(e<best){best=e;c=t;cl=hc;}if(best<.1)break;}
     // the four side cameras: the ones that look at the place most like the player does count most (shiny stone looks different from every side)
     if(best>.3){vec3 a=vec3(0.),h=c,vd=normalize(w-cameraPosition);float g=0.,hb=9.;
     ${Array.from({length:n},(_,i)=>`{vec3 q=w-C[${i}];float l=length(q);q/=l;vec2 s=clamp(uvo(q),vec2(.001),vec2(.999))*.5+vec2(${i%2?'.5':'0.'},${i>1?'.5':'0.'});vec2 z=texture2D(D1,s).rg;vec3 t=texture2D(P1,s).rgb;float k=1.-dot(q,vd);if(l<z.r*1.015+.03){float e=smoothstep(.93,.99,z.g/max(same(q,l),.05))/((k+.012)*(k+.012));a+=t*e;g+=e;if(1.+k<hb){hb=1.+k;h=t;}}else{float e=2.+min(.9,(l-z.r)*.3);if(e<hb){hb=e;h=t;}}}`).join('\n')}
      if(g>.5){best=.1;c=a/g;cl=1.;}else if(hb<best){best=hb;c=h;cl=0.;}}
     // nobody saw this place cleanly: the colour of the nearest clean place on the same flat surface, else the point's own colour
     if(cl<.99){vec3 a=vec3(0.);float n=0.;float pl=abs(dot(v,nn));for(int g=0;g<3;g++){float R=g==0?.0022:g==1?.0045:.009;for(int j=0;j<8;j++){float an=float(j)*.7854+float(g)*.39;vec2 t=u+vec2(cos(an),2.*sin(an))*R;vec3 e=dirOf(t);float l=pl/max(abs(dot(e,nn)),.02);if(l>L*1.6||l<L*.6)continue;float w1=same(e,l)*.97;
       vec2 z=texture2D(D0,t).rg;if(abs(l-z.r)<l*.015+.02&&w1<z.g){a+=main0(t);n+=1.;continue;}
       vec2 q=(t-B.xy)/(B.zw-B.xy);if(q.x>.001&&q.x<.999&&q.y>.001&&q.y<.999)for(int k=0;k<3;k++){vec2 y=vec2(q.x,(clamp(q.y,.002,.998)+float(k))/3.);z=texture2D(D3,y).rg;if(abs(l-z.r)<l*.015+.02&&w1<z.g){vec3 x=texture2D(P3,y).rgb;if(pit(y,x)<.5){a+=x;n+=1.;break;}}}}
      if(n>1.5)break;}
      c=n>0.?mix(a/n,c,cl):best<.6?c:own;}
     if(ok>0.)c=mix(c,m,ok);}
    gl_FragColor=vec4(c*fade,1.);}`});
  const m2=m.clone();m2.uniforms=m.uniforms;m2.defines=cfg.lift?{OPEN:1,LIFT:1}:{OPEN:1}; /* only while the door is open */ const mesh=new THREE.Mesh(g,m);mesh.userData.other=m2;mesh.frustumCulled=false;mesh.renderOrder=1;
  // the two middle door wings slide aside; behind them the street, taken from the same picture without the door frame
  const U=m.uniforms,pic1=`uniform sampler2D P0,P2;uniform vec4 F;uniform float fade,mixv;bool gone(){return mixv>0.&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))<mixv;}vec3 look(vec3 q){vec3 d=normalize(q-vec3(0.,1.6,0.));vec2 u=vec2(atan(d.x,-d.z)*.15915494+.5,.5-asin(clamp(d.y,-1.,1.))*.31830989);if(u.x>F.x&&u.x<F.z&&u.y>F.y&&u.y<F.w)return texture2D(P2,(u-F.xy)/(F.zw-F.xy)).rgb;return texture2D(P0,u).rgb;}`;
  for(const s of[-1,1]){const w=new THREE.PlaneGeometry(.965,2.215);w.translate(s*.4825,1.1275,-8.50);const wm=new THREE.Mesh(w,new THREE.ShaderMaterial({side:THREE.DoubleSide,toneMapped:false,uniforms:{door:U.door,mixv:U.mixv,P0:U.P0,P2:U.P2,F:U.F,fade:U.fade},vertexShader:`uniform float door;varying vec3 o,p;void main(){o=position;p=position;p.x+=${s.toFixed(1)}*door*.93;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,fragmentShader:`precision highp float;varying vec3 o,p;${pic1}void main(){if(abs(p.x)>1.02||gone())discard;gl_FragColor=vec4(look(o)*fade,1.);}`}));wm.frustumCulled=false;wm.visible=false;mesh.add(wm);}
  const st=new THREE.Mesh(new THREE.PlaneGeometry(8,6).translate(0,2,-13),new THREE.ShaderMaterial({toneMapped:false,uniforms:{mixv:U.mixv,P0:U.P0,P2:U.P2,F:U.F,fade:U.fade},vertexShader:'varying vec3 o;void main(){o=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`precision highp float;varying vec3 o;${pic1}void main(){if(gone())discard;vec3 d=o-vec3(0.,1.6,0.);vec3 q=vec3(0.,1.6,0.)+d*(8.56/-d.z);float x=clamp(q.x,-.9,.9);q.y=clamp(q.y,.14,2.18);/* the frame and the handles in the middle are covered softly with the street beside them */vec3 l=look(vec3(x-.5,q.yz)),r=look(vec3(x+.5,q.yz)),c=look(vec3(x,q.yz));c=mix(c,mix(l,r,smoothstep(-.22,.22,x)),1.-smoothstep(.24,.38,abs(x)));gl_FragColor=vec4(c*fade,1.);}`}));st.frustumCulled=false;st.visible=false;mesh.add(st);
  // the lift: its two leaves slide aside, behind them the cabin with a picture of its own
  const gate=[...mesh.children],cab=[];if(cfg.lift){const PL=await pic(cfg.lift.url),LF=new THREE.Vector4(...cfg.lift.uv),q=(a,b,c,d)=>[a,b,c,a,c,d].flatMap(([x,y,z])=>[x,z,-y]),geo=a=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(a),3));return g;};
    const X0=7.06,X1=7.2,X2=8.738,A=3.02,B1=4.38,C1=4.45,Y0=2.95,Z=2.32,T=2.2,walls=[q([X0,A,.013],[X1,A,.013],[X1,B1,.013],[X0,B1,.013]),q([X1,Y0,.013],[X2,Y0,.013],[X2,C1,.013],[X1,C1,.013]),q([X2,Y0,0],[X2,C1,0],[X2,C1,Z],[X2,Y0,Z]),q([X1,C1,0],[X2,C1,0],[X2,C1,Z],[X1,C1,Z]),q([X1,Y0,Z],[X2,Y0,Z],[X2,C1,Z],[X1,C1,Z]),q([X0,B1,0],[X1,B1,0],[X1,B1,T],[X0,B1,T]),q([X0,A,T],[X1,A,T],[X1,B1,T],[X0,B1,T]),q([X0,A,0],[X1,A,0],[X1,A,T],[X0,A,T]),q([X1,Y0,0],[X2,Y0,0],[X2,Y0,Z],[X1,Y0,Z])].flat();
    cab.push(new THREE.Mesh(geo(walls),new THREE.ShaderMaterial({side:THREE.DoubleSide,toneMapped:false,uniforms:{PL:{value:PL},L:{value:LF},fade:U.fade},vertexShader:'varying vec3 o;void main(){o=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'precision highp float;varying vec3 o;uniform sampler2D PL;uniform vec4 L;uniform float fade;void main(){vec3 q=o;float k=o.x/7.04;if(q.z>-3.05*k)q.z=min(-7.4-q.z,-3.07*k);q.y=min(q.y,1.6+.57*k);vec3 d=normalize(q-vec3(0.,1.6,0.));vec2 u=vec2(atan(d.x,-d.z)*.15915494+.5,.5-asin(clamp(d.y,-1.,1.))*.31830989);gl_FragColor=vec4(texture2D(PL,clamp((u-L.xy)/(L.zw-L.xy),.004,.996)).rgb*fade,1.);}'})));
    for(const [a,b,s] of[[A,3.7,1],[3.7,B1,-1]])cab.push(new THREE.Mesh(geo(q([X0,a,.012],[X0,b,.012],[X0,b,T],[X0,a,T])),new THREE.ShaderMaterial({side:THREE.DoubleSide,toneMapped:false,uniforms:{lift:U.lift,mixv:U.mixv,P0:U.P0,P2:U.P2,F:U.F,fade:U.fade},vertexShader:`uniform float lift;varying vec3 o,p;void main(){o=position;p=position;p.z+=${s.toFixed(1)}*lift*.655;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,fragmentShader:`precision highp float;varying vec3 o,p;${pic1}void main(){if(p.z>-3.02||p.z<-4.38)discard;gl_FragColor=vec4(look(o)*fade,1.);}`})));
    for(const c of cab){c.frustumCulled=false;c.visible=false;mesh.add(c);}}
  const wear=()=>{mesh.material=U.door.value>.002||U.lift.value>.002||U.mixv.value>0?m2:m;},all=g.index.count;mesh.userData.wear=wear;mesh.userData.hide=x=>g.setDrawRange(0,x?0:all);
  mesh.userData.open=v=>{U.door.value=v;wear();for(const c of gate)c.visible=v>.002;};mesh.userData.lift=v=>{if(!cab.length)return;U.lift.value=v;wear();for(const c of cab)c.visible=v>.002;};return mesh;}
