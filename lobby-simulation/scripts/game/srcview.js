(async()=>{G.manual=1;document.getElementById('m').hidden=true;for(const n in G.person)G.person[n].root.visible=false;
const M=G.room.material,s0=M.fragmentShader;let s=s0;
const rep=(a,b)=>{if(!s.includes(a))throw 'no '+a.slice(0,40);s=s.split(a).join(b);};
rep('if(e<best){best=e;c=t;cl=hc;}if(best<.1)break;}','if(e<best){best=e;c=t;cl=hc;S=k==0?vec3(0.,.7,0.):k==1?vec3(0.,1.,.5):vec3(.5,1.,0.);}if(best<.1)break;}');
rep('cl=1.;}else if','cl=1.;S=vec3(0.,.3,1.);}else if');
rep('c=n>0.?mix(a/n,c,cl):best<.6?c:own;}','c=n>0.?mix(a/n,c,cl):best<.6?c:own;S=n>0.?mix(vec3(1.,1.,0.),S,cl):best<.6?S*.5:vec3(1.,0.,0.);}');
rep('vec3 c;vec2 d=','vec3 c,S=vec3(.5);vec2 d=');rep('c=mix(c,m,ok);}','{c=mix(c,m,ok);S=mix(S,vec3(.5),ok);}}');
const dbg=s.replace('gl_FragColor=vec4(c*fade,1.)','gl_FragColor=vec4(mix(c,S,.75),1.)');
const W=640,H=480,L=window.AT,C=4,c=document.createElement('canvas');c.width=W*C;c.height=H*Math.ceil(L.length*2/C);const g=c.getContext('2d');G.R.setPixelRatio(1);G.R.setSize(W,H,false);G.cam.aspect=W/H;
for(let k=0;k<2;k++){M.fragmentShader=k?dbg:s0;M.needsUpdate=true;L.forEach(([p,ya,pi,f],i)=>{G.cam.fov=f||16;G.cam.updateProjectionMatrix();G.cam.position.set(...p);G.cam.rotation.set(pi/57.296,-ya/57.296,0,'YXZ');G.R.render(G.S,G.cam);const n=i*2+k,x=(n%C)*W,y=Math.floor(n/C)*H;g.drawImage(G.R.domElement,x,y);g.fillStyle='#f0f';g.font='bold 16px sans-serif';g.fillText(`${p.join(' ')} dir ${ya},${pi}`,x+6,y+18);});}
document.body.innerHTML='';document.body.append(c);c.style.cssText=`position:static;width:${c.width}px;height:${c.height}px`;return L.length})()
