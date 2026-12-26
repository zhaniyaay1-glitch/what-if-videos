// 2D cartoon kit: thick outlines, ball-headed characters, blurred backgrounds. Runs inside the browser page.
window.kit=function(){
const cv=document.getElementById("c");let x=cv.getContext("2d");const W=1080,H=1920,INK="#120d1f",SK="#1d1633",TAU=Math.PI*2;
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),lerp=(a,b,t)=>a+(b-a)*t,ss=t=>{t=cl(t);return t*t*(3-2*t)},seg=(t,a,b)=>cl((t-a)/(b-a));
const back=t=>{t=cl(t);const c=1.9;return 1+(c+1)*(t-1)**3+c*(t-1)**2},out=t=>1-(1-cl(t))**3;
const K=(t,...k)=>{if(t<=k[0])return k[1];for(let i=2;i<k.length;i+=2)if(t<=k[i])return lerp(k[i-1],k[i+1],ss((t-k[i-2])/(k[i]-k[i-2])));return k[k.length-1]};
const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const lg=(x0,y0,x1,y1,...s)=>{const g=x.createLinearGradient(x0,y0,x1,y1);s.forEach((c,i)=>g.addColorStop(i/(s.length-1),c));return g},rg=(a,b,r,...s)=>{const g=x.createRadialGradient(a,b,0,a,b,r);s.forEach((c,i)=>g.addColorStop(i/(s.length-1),c));return g};
const P=(f,p,w=9,s=INK)=>{x.beginPath();p();if(f){x.fillStyle=f;x.fill()}if(w){x.lineWidth=w;x.strokeStyle=s;x.stroke()}};
const el=(a,b,rx,ry,r=0)=>x.ellipse(a,b,Math.max(rx,.01),Math.max(ry,.01),r,0,TAU),poly=(...p)=>{x.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)x.lineTo(p[i],p[i+1]);x.closePath()},rr=(a,b,w,h,r)=>x.roundRect(a,b,w,h,r);
const at=(X,Y,s,r,f)=>{x.save();x.translate(X,Y);x.rotate(r||0);typeof s=="number"?x.scale(s,s):x.scale(s[0],s[1]);f();x.restore()};
const tube=(pts,w,c,o=9)=>{for(const[lw,co]of[[w+o*2,INK],[w,c]]){x.lineWidth=lw;x.strokeStyle=co;x.beginPath();x.moveTo(pts[0],pts[1]);pts.length==6?x.quadraticCurveTo(pts[2],pts[3],pts[4],pts[5]):x.lineTo(pts[2],pts[3]);x.stroke()}};
const C={};const cached=(n,f,bl=0,w=W)=>{if(!C[n]){const a=document.createElement("canvas");a.width=w;a.height=H;const o=x;x=a.getContext("2d");x.lineJoin=x.lineCap="round";f();x=o;const b=document.createElement("canvas");b.width=w;b.height=H;const g=b.getContext("2d");g.drawImage(a,0,0);if(bl){g.filter=`blur(${bl}px)`;g.drawImage(a,0,0);g.filter="none"}C[n]=b}return C[n]};
const bg=(n,f,bl=7)=>x.drawImage(cached(n,f,bl),-40,-70,W+80,H+140);
const burst=(X,Y,a,b,r)=>{x.fillStyle=a;x.fillRect(-60,-80,W+120,H+160);x.fillStyle=b;for(let i=0;i<14;i++){x.beginPath();x.moveTo(X,Y);x.arc(X,Y,2300,r+i*TAU/14,r+(i+.5)*TAU/14);x.fill()}};

// ---- head. f: lx,ly pupils | fx,fy face shift | open eyelids | brow lift, bt brow tilt | m mouth | big eye size
const head=(X,Y,s,f={},hair,rot=0)=>at(X,Y,s,rot,()=>{const R=98,{lx=0,ly=0,fx=0,fy=0,open=1,brow=0,bt=0,m="smile",big=1,mo=1}=f;
 if(hair&&hair.back)hair.back();
 P(rg(-30,-45,150,"#4b3d7d","#2a2049",SK),()=>el(0,0,R,R),10);
 x.lineWidth=7;x.strokeStyle="rgba(150,128,255,.75)";x.beginPath();x.arc(0,0,R-10,.15,1.25);x.stroke();
 x.fillStyle="rgba(255,255,255,.55)";x.beginPath();el(-46,-62,24,11,-.65);x.fill();x.beginPath();el(-72,-34,7,9,.3);x.fill();
 x.save();x.beginPath();x.arc(0,0,R-4,0,TAU);x.clip();x.translate(fx,fy);
 for(const e of[-1,1]){x.fillStyle="rgba(255,95,140,.55)";x.beginPath();el(e*60,30,17,10);x.fill();
  const ex=e*37,rx=27*big,ry=33*big*Math.max(open,.0);if(open<.12){x.lineWidth=8;x.strokeStyle="#fff";x.beginPath();x.arc(ex,-14,20,.25,Math.PI-.25);x.stroke()}
  else{P("#fff",()=>el(ex,-6,rx,ry),6);x.save();x.beginPath();el(ex,-6,rx-3,ry-3);x.clip();x.fillStyle="#17102b";x.beginPath();el(ex+lx*13,-4+ly*15,14,17);x.fill();x.fillStyle="#fff";x.beginPath();el(ex+lx*13-5,-11+ly*15,5,6);x.fill();x.beginPath();el(ex+lx*13+5,3+ly*15,2.6,3);x.fill();x.restore()}
  x.lineWidth=9;x.strokeStyle="#fff4d9";x.beginPath();x.moveTo(ex-20,-52-brow*14+e*bt*9);x.quadraticCurveTo(ex,-60-brow*16,ex+20,-52-brow*14-e*bt*9);x.stroke()}
 x.lineWidth=7;x.strokeStyle="#fff4d9";x.beginPath();
 if(m=="smile"){x.arc(0,30,19,.35,Math.PI-.35);x.stroke()}else if(m=="flat"){x.moveTo(-15,46);x.lineTo(15,46);x.stroke()}else if(m=="sad"){x.arc(0,60,17,Math.PI+.4,-.4);x.stroke()}
 else if(m=="wavy"){x.moveTo(-24,48);x.quadraticCurveTo(-12,36,0,48);x.quadraticCurveTo(12,60,24,48);x.stroke()}
 else if(m=="smirk"){x.moveTo(-14,48);x.quadraticCurveTo(8,54,22,38);x.stroke()}
 else if(m=="o"){P("#6d1230",()=>el(0,48,13*mo,17*mo),5,"#fff4d9")}
 else if(m=="grin"){P("#6d1230",()=>{x.moveTo(-31,34);x.quadraticCurveTo(0,42,31,34);x.quadraticCurveTo(26,74,0,75);x.quadraticCurveTo(-26,74,-31,34)},5,"#fff4d9");x.fillStyle="#ff7d98";x.beginPath();el(0,67,15,7);x.fill();x.fillStyle="#fff";x.beginPath();x.moveTo(-26,38);x.quadraticCurveTo(0,45,26,38);x.lineTo(23,46);x.quadraticCurveTo(0,52,-23,46);x.fill()}
 else if(m=="pant"){P("#6d1230",()=>el(0,46,20,15),5,"#fff4d9");P("#ff7d98",()=>{x.moveTo(-9,50);x.lineTo(-9,70);x.quadraticCurveTo(0,82,9,70);x.lineTo(9,50)},4)}
 x.restore();if(hair)hair.front&&hair.front()});
const HAIR={curl:{front(){for(const[w,c]of[[25,INK],[10,"#fff4d9"]]){x.lineWidth=w;x.strokeStyle=c;x.beginPath();x.moveTo(-4,-94);x.bezierCurveTo(-18,-150,52,-166,48,-126);x.bezierCurveTo(44,-104,12,-112,24,-130);x.stroke()}}},
 spike:{front(){P("#ff7a3d",()=>poly(-88,-44,-104,-92,-62,-84,-54,-132,-16,-102,12,-142,34,-100,76,-122,72,-78,104,-76,88,-40,40,-66,-30,-70),9)}},
 bun:{front(){P("#8a4bd6",()=>el(0,-122,34,30),9);P("#8a4bd6",()=>{x.arc(0,0,100,Math.PI*1.06,-.06*Math.PI);x.quadraticCurveTo(30,-58,-20,-62);x.quadraticCurveTo(-70,-58,-97,-18)},9)}},
 cap:{front(){P("#2fb56a",()=>{x.arc(0,-18,99,Math.PI,0);x.closePath()},9);P("#1f8f50",()=>rr(40,-34,100,24,12),9)}}};
// ---- body. origin between the feet. hl,hr hands | fl,fr feet | m muscle 0..1
const hero=(X,Y,s,o={})=>{const{hip=-92,lean=0,hx=0,sq=1,m=0,col="#ffc928",cd="#e89a12",pants="#3d6bff",shoe="#fff",hair=HAIR.curl,f={},hd=[0,0],hr0=0,rot=0,dir=0,bare=0,front="",back0,goggles}=o,hl=o.hl||[-92,-105],hr=o.hr||[92,-105],fl=o.fl||[-34,0],fr=o.fr||[34,0];
 at(X,Y,[s*(2-sq),s*sq],rot,()=>{const sx=hx+lean*125,sy=hip-122,ws=62+40*m,wb=56+8*m;
 for(const[F,e]of[[fl,-1],[fr,1]]){const a=hx+e*25,b=hip+4,mx=(a+F[0])/2,my=(b+F[1]-14)/2,d=Math.hypot(F[0]-a,F[1]-14-b),k=Math.sqrt(Math.max(0,55*55-d*d/4))*1.3;tube([a,b,mx+(dir||e)*k,my,F[0],F[1]-20],36,pants);
  P(shoe,()=>{const q=dir||e;x.moveTo(F[0]-q*22,F[1]);x.lineTo(F[0]-q*24,F[1]-26);x.quadraticCurveTo(F[0],F[1]-40,F[0]+q*18,F[1]-28);x.quadraticCurveTo(F[0]+q*46,F[1]-22,F[0]+q*44,F[1]);x.closePath()},8);x.lineWidth=6;x.strokeStyle="#ff4f64";x.beginPath();x.moveTo(F[0]-(dir||e)*16,F[1]-8);x.lineTo(F[0]+(dir||e)*36,F[1]-8);x.stroke()}
 const arm=(h,e)=>{const a=sx+e*(ws-14),b=sy+26,dx=h[0]-a,dy=h[1]-b,d=Math.hypot(dx,dy)||1,L=172+20*m,k=Math.sqrt(Math.max(0,L*L/4-d*d/4)),bend=(o["b"+(e<0?"l":"r")]??1)*e,cx=(a+h[0])/2+dy/d*k*bend*1.35*-1*-1,cy=(b+h[1])/2-dx/d*k*bend*1.35*-1*-1,w=34+14*m,c=bare?"#2a2049":col;
  if(m>.05){const ux=lerp(a,cx,.62),uy=lerp(b,cy,.62);P(c,()=>el(ux,uy,20+26*m,18+20*m,Math.atan2(cy-b,cx-a)),9)}
  tube([a,b,cx,cy,h[0],h[1]],w,c);if(m>.05){const ux=lerp(a,cx,.55),uy=lerp(b,cy,.55);x.fillStyle=c;x.beginPath();el(ux,uy,17+25*m,15+18*m,Math.atan2(cy-b,cx-a));x.fill();x.lineWidth=6;x.strokeStyle="rgba(255,255,255,.45)";x.beginPath();x.arc(ux,uy,12+16*m,3.6,5);x.stroke()}
  if(bare)P(col,()=>poly(a-e*20,b-26,a+e*26,b-20,a+e*38,b+4,a+e*22,b+6,a+e*20,b+26,a+e*2,b+14,a-e*18,b+30),8);
  P(SK,()=>el(h[0],h[1],24+4*m,23+4*m),8);P(SK,()=>el(h[0]-e*13,h[1]-17,9,13,-e*.5),6);x.fillStyle=SK;x.beginPath();el(h[0],h[1],20+4*m,19+4*m);x.fill();x.lineWidth=5;x.strokeStyle="rgba(170,150,255,.8)";x.beginPath();x.arc(h[0],h[1],13,3.5,4.9);x.stroke()};
 if(!front.includes("l"))arm(hl,-1);if(!front.includes("r"))arm(hr,1);
 P(lg(sx-ws,0,sx+ws,0,col,col,cd),()=>{x.moveTo(sx-ws+16,sy+2);x.quadraticCurveTo(sx-ws-6,sy+8,sx-ws,sy+50);x.quadraticCurveTo(hx-wb+2,hip-40,hx-wb,hip+6);x.quadraticCurveTo(hx,hip+26,hx+wb,hip+6);x.quadraticCurveTo(hx+wb-2,hip-40,sx+ws,sy+50);x.quadraticCurveTo(sx+ws+6,sy+8,sx+ws-16,sy+2);x.closePath()},9);
 P(cd,()=>{x.moveTo(hx-32,hip-4);x.lineTo(hx-24,hip-40);x.lineTo(hx+24,hip-40);x.lineTo(hx+32,hip-4);x.closePath()},6);P(cd,()=>el(sx,sy+8,50,20),8);x.lineWidth=6;x.strokeStyle="#fff";for(const e of[-1,1]){x.beginPath();x.moveTo(sx+e*16,sy+26);x.lineTo(sx+e*18,sy+56);x.stroke()}
 if(m>.6){x.lineWidth=6;x.strokeStyle=INK;x.beginPath();x.moveTo(sx-50,sy+62);x.quadraticCurveTo(sx-26,sy+80,sx-2,sy+64);x.quadraticCurveTo(sx+26,sy+80,sx+50,sy+62);x.stroke()}
 head(sx+hd[0],sy-78+hd[1],1,f,hair,hr0);if(goggles)at(sx+hd[0],sy-78+hd[1],1,hr0,()=>{x.lineWidth=12;x.strokeStyle="#ff4f64";x.beginPath();x.moveTo(-96,-22);x.lineTo(-72,-10);x.moveTo(96,-22);x.lineTo(72,-10);x.stroke();for(const e of[-1,1])P("rgba(120,225,255,.35)",()=>el(e*37+(f.fx||0),-6+(f.fy||0),36,40),9,"#ff4f64")});
 if(front.includes("l"))arm(hl,-1);if(front.includes("r"))arm(hr,1);o.over&&o.over()})};
const shadow=(X,Y,w,a=.35)=>{x.fillStyle=`rgba(10,5,30,${a})`;x.beginPath();el(X,Y,w,w*.17);x.fill()};
const icon=(k,X,Y,s,r=0)=>at(X,Y,s,r,()=>{
 if(k=="bone")at(0,0,1,-.7,()=>{for(const[w,c]of[[9,INK],[0,"#fff8e6"]]){x.lineCap="butt";x.lineWidth=30+w*2;x.strokeStyle=x.fillStyle=c;x.beginPath();x.moveTo(-46,0);x.lineTo(46,0);x.stroke();x.lineCap="round";for(const e of[-1,1])for(const q of[-1,1]){x.beginPath();el(e*52,q*17,21+w,21+w);x.fill()}}x.fillStyle="#e3d3b4";x.beginPath();x.roundRect(-34,3,68,9,5);x.fill()});
 if(k=="arm"){P("#ff9f5a",()=>{x.moveTo(70,54);x.lineTo(-26,58);x.quadraticCurveTo(-64,56,-60,14);x.lineTo(-52,-34);x.lineTo(-16,-34);x.lineTo(-18,4);x.quadraticCurveTo(4,-38,38,-26);x.quadraticCurveTo(58,-18,70,2);x.closePath()},9);P("#ff9f5a",()=>rr(-66,-78,60,48,17),9);x.lineWidth=6;x.strokeStyle=INK;for(const e of[-48,-34,-20]){x.beginPath();x.moveTo(e,-74);x.lineTo(e,-54);x.stroke()}x.beginPath();x.moveTo(2,6);x.quadraticCurveTo(20,-10,36,4);x.stroke()}
 if(k=="moon"){P("#ffd94a",()=>{x.arc(0,0,60,.9,5.1);x.arc(26,-14,50,4.6,1.35,true);x.closePath()},9);x.fillStyle="#fff";for(const[a,b,q]of[[44,-34,9],[60,8,6]]){x.beginPath();el(a,b,q,q);x.fill()}}
 if(k=="drop"){P("#ff4f64",()=>{x.moveTo(0,-68);x.bezierCurveTo(26,-26,52,-6,50,24);x.bezierCurveTo(46,74,-46,74,-50,24);x.bezierCurveTo(-52,-6,-26,-26,0,-68)},9);x.fillStyle="rgba(255,255,255,.75)";x.beginPath();el(-22,18,9,17,.4);x.fill();x.font="900 46px Inter";x.textAlign="center";x.fillStyle="#fff";x.fillText("O₂",8,42)}
 if(k=="dna"){for(let i=-4;i<=4;i++){const y=i*15,a=Math.sin(i*.75)*34;x.lineWidth=7;x.strokeStyle=["#ffd94a","#5be08a","#ff7d98"][(i+6)%3];x.beginPath();x.moveTo(-a,y);x.lineTo(a,y);x.stroke()}for(const e of[-1,1])for(const[w,c]of[[20,INK],[9,e<0?"#4fd3ff":"#b67bff"]]){x.lineWidth=w;x.strokeStyle=c;x.beginPath();for(let i=-40;i<=40;i++){const y=i*1.75,a=Math.sin(y/20)*34*e;i==-40?x.moveTo(a,y):x.lineTo(a,y)}x.stroke()}}
 if(k=="fish"){P("#57b7ff",()=>{x.moveTo(-58,0);x.quadraticCurveTo(-10,-48,34,0);x.lineTo(62,-28);x.lineTo(62,28);x.lineTo(34,0);x.quadraticCurveTo(-10,48,-58,0)},9);x.fillStyle=INK;x.beginPath();el(-30,-6,6,7);x.fill()}
 if(k=="q"){x.font="900 120px Inter";x.textAlign="center";x.lineWidth=18;x.strokeStyle=INK;x.strokeText("?",0,42);x.fillStyle="#b9b3d6";x.fillText("?",0,42)}});
const text=(s,X,Y,size,fill="#fff",max=940,o=24)=>{x.font=`900 ${size}px Inter`;const w=x.measureText(s).width;if(w>max){size*=max/w;x.font=`900 ${size}px Inter`}x.textAlign="center";x.textBaseline="alphabetic";x.lineJoin="round";x.strokeStyle=INK;if(o){x.lineWidth=o;x.strokeText(s,X,Y+7);x.strokeText(s,X,Y)}x.fillStyle=fill;x.fillText(s,X,Y)};
const cap=(t,chip,a,b,t0=.1)=>{if(chip){const q=back((t-t0+.05)/.3);if(q>0)at(540,196,q,0,()=>{x.font="900 40px Inter";const w=x.measureText(chip).width+64;P("#ff4f64",()=>rr(-w/2,-36,w,72,36),8);x.textAlign="center";x.fillStyle="#fff";x.fillText(chip,0,15)})}
 const q=back((t-t0)/.3),r=back((t-t0-.14)/.32);if(t>t0&&a)at(540,316,q,0,()=>text(a,0,0,82));if(t>t0+.14&&b)at(540,432,r,-.015,()=>text(b,0,0,112,"#ffe02e",960,28))};
const vig=()=>{x.drawImage(cached("vig",()=>{x.fillStyle=(()=>{const g=x.createRadialGradient(540,960,620,540,960,1200);g.addColorStop(0,"rgba(8,3,30,0)");g.addColorStop(1,"rgba(8,3,30,.55)");return g})();x.fillRect(0,0,W,H)}),0,0)};
const dust=(t,c="rgba(255,255,255,.55)")=>{x.fillStyle=c;for(let i=0;i<26;i++){const q=1.5+rnd(i)*3.5;x.beginPath();el((rnd(i+50)*W+t*(8+rnd(i+9)*22))%W,(rnd(i+90)*H-t*(10+rnd(i+3)*26)+H*9)%H,q,q);x.fill()}};
const star=(X,Y,r,c,q=0)=>P(c,()=>{for(let i=0;i<10;i++){const a=q+i*Math.PI/5,k=i%2?r*.45:r;x.lineTo(X+Math.sin(a)*k,Y-Math.cos(a)*k)}x.closePath()},6);
return{get x(){return x},W,H,INK,SK,TAU,cl,lerp,ss,seg,back,out,K,rnd,lg,rg,P,el,poly,rr,at,tube,cached,bg,burst,head,HAIR,hero,shadow,icon,text,cap,vig,dust,star}};
