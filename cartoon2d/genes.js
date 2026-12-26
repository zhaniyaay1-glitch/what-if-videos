// "Best mutations" short: 7 scenes, 30 s. window.frame(t) draws one frame.
window.setup=function(){with(window.kit()){
const CUT=[0,3,7.6,12,16.4,20.6,26,30],Y0=1420;window.CUT=CUT;
const cam=(z,cx,cy,sh,f)=>{x.save();x.translate(540+(sh?Math.sin(sh*91)*sh*1:0),960+(sh?Math.cos(sh*77)*sh*1:0));x.scale(z,z);x.translate(-cx,-cy);f();x.restore()};
const blink=t=>{for(const b of[.7,2.3,3.9])if(Math.abs(t-b)<.07)return 0;return 1};
const walk=(p,a=46,h=34)=>({fl:[Math.sin(p)*a,-Math.max(0,Math.cos(p))*h],fr:[-Math.sin(p)*a,-Math.max(0,-Math.cos(p))*h],hip:-92-Math.abs(Math.cos(p))*5});
const bub=(X,Y,r)=>{P("rgba(215,245,255,.55)",()=>el(X,Y,r,r),Math.max(3,r*.18),"#fff")};
const zz=(X,Y,t)=>{for(let i=0;i<3;i++){const q=((t*.55+i/3)%1);x.globalAlpha=cl(Math.min(q*5,(1-q)*3));at(X+q*70+Math.sin(q*6)*10,Y-q*150,.5+q*.7,.15,()=>text("Z",0,0,62,"#bfe3ff",200,16));x.globalAlpha=1}};
const lines=(X,Y,r0,r1,n,c,w=10)=>{x.strokeStyle=c;x.lineWidth=w;for(let i=0;i<n;i++){const a=i*TAU/n+.2;x.beginPath();x.moveTo(X+Math.cos(a)*r0,Y+Math.sin(a)*r0);x.lineTo(X+Math.cos(a)*r1,Y+Math.sin(a)*r1);x.stroke()}};
const house=(X,Y,w,h,c,d,win)=>{P(c,()=>rr(X,Y,w,h,10),9);P(d,()=>poly(X-22,Y+4,X+w/2,Y-90,X+w+22,Y+4),9);for(let j=0;j<Math.floor(h/150);j++)for(let i=0;i<Math.floor(w/100);i++)P(win,()=>rr(X+28+i*100,Y+46+j*150,56,76,8),7)};
const tree=(X,Y,s,c="#38b86a",d="#249152")=>at(X,Y,s,0,()=>{P("#9a5a34",()=>rr(-17,-130,34,132,8),9);P(d,()=>el(0,-200,96,92),9);P(c,()=>el(-14,-214,72,66),0)});

// 1. gene lottery ----------------------------------------------------------
const S1=t=>{burst(540,860,"#6a35d9","#7d4bea",t*.35);const win=t>1.95,sh=win?Math.max(0,1-(t-1.95)*3)*9:0;
 cam(1.0+.05*ss(t/3)+(win?.05*back((t-1.95)/.3):0),540,960,sh,()=>{shadow(500,1428,440,.3);
 P("#c9243c",()=>rr(130,1240,560,180,30),11);P(lg(90,0,730,0,"#ff6a6a","#ff4058","#cf2443"),()=>rr(90,560,640,700,60),12);P("#ffd23d",()=>rr(130,600,560,110,30),10);
 at(410,676,win?1+.06*Math.sin(t*22):1,0,()=>text(win?"ДЖЕКПОТ!":"ЛОТЕРЕЯ ГЕНОВ",0,0,win?74:50,win?"#ff2f55":"#5b2bd0",520,win?0:0));
 for(let i=0;i<12;i++){const on=(Math.floor(t*(win?14:6))+i)%2;P(on?"#fff6b8":"#ffb52e",()=>el(i<6?110:710,770+(i%6)*86,11,11),6)}
 const sy=["bone","fish","q","drop","moon","arm"];
 for(let r=0;r<3;r++){const X=152+r*176,st=1.35+r*.3;x.save();P("#fffaf0",()=>rr(X,770,152,250,22),10);x.beginPath();rr(X+5,775,142,240,18);x.clip();
  const off=t<.45?0:t<st?(t-.45)*7.5+r*.4:null;if(off===null){const b=back((t-st)/.28);icon("dna",X+76,895-(1-b)*110,1.25)}else{const i=Math.floor(off),q=off-i;for(let k=-1;k<2;k++)icon(sy[(i-k+r*2+12)%6],X+76,895+(k+q)*200,1)}
  x.fillStyle=lg(0,770,0,1020,"rgba(30,10,60,.45)","rgba(30,10,60,0)","rgba(30,10,60,0)","rgba(30,10,60,.45)");x.fillRect(X,770,152,250);x.restore();P(null,()=>rr(X,770,152,250,22),10)}
 P("#8f1730",()=>rr(230,1110,360,70,20),9);const pull=K(t,.2,0,.42,1,.62,1,.95,0),ky=lerp(790,985,pull);
 x.lineWidth=34;x.strokeStyle=INK;x.beginPath();x.moveTo(765,985);x.lineTo(790,ky);x.stroke();x.lineWidth=17;x.strokeStyle="#cfd3ea";x.stroke();P("#ffd23d",()=>el(790,ky,34,34),10);
 const j=win?Math.abs(Math.sin((t-1.95)*8))*60:0,hx=888,s=1.2,hY=Y0-j;shadow(hx,Y0+4,110-j*.5);
 hero(hx,hY,s,{hl:win?[-112,-318]:[lerp((790-hx)/s,-112,K(t,.6,0,.85,1)),lerp((ky-hY)/s+6,-150,K(t,.6,0,.85,1))],hr:win?[98,-326]:[88,-110],sq:win&&j<8?.93:1-pull*.04,lean:win?0:-.12*pull,f:win?{m:"grin",big:1.12,brow:1}:{m:t>1.2?"o":"smile",mo:.8,lx:-1,ly:-.2,fx:-16,brow:t>1.2?.8:.2,open:blink(t)}});
 if(win)for(let i=0;i<34;i++){const q=t-1.95-rnd(i)*.25;if(q>0){const vx=(rnd(i+20)-.5)*1150,vy=-650-rnd(i+40)*800,X=410+vx*q,Y=1100+vy*q+1500*q*q;P(i%3?"#ffd23d":"#5be08a",()=>el(X,Y,20*Math.abs(Math.cos(q*9+i))+4,20),7)}}});dust(t);vig();cap(t,null,"Что, если тебе выпали","ЛУЧШИЕ ГЕНЫ?",-.6)};

// 2. unbreakable bones ------------------------------------------------------
const street=()=>{x.fillStyle=lg(0,0,0,1300,"#3fa9f5","#a8e4ff","#ffeec2");x.fillRect(0,0,W,H);x.fillStyle="#fff";for(const[a,b,q]of[[190,560,1],[860,480,1.2],[600,690,.7]])for(const[c,d,r]of[[0,0,62],[70,14,46],[-70,14,46]]){x.beginPath();el(a+c*q,b+d*q,r*q,r*q*.8);x.fill()}
 house(-60,800,300,560,"#ff8e6e","#c94f4f","#ffe9a0");house(260,900,250,460,"#ffd06b","#d9783d","#9fe1ff");house(560,770,280,590,"#8fd4c1","#3f8f8a","#ffe9a0");house(850,880,320,480,"#c79bf0","#7a4fc0","#9fe1ff");
 x.fillStyle="#7bd163";x.fillRect(0,1290,W,80);P("#cfc4da",()=>x.rect(-20,1350,W+40,600),9);x.lineWidth=6;x.strokeStyle="#a99dbb";for(let i=0;i<8;i++){x.beginPath();x.moveTo(i*170,1350);x.lineTo(i*230-200,1920);x.stroke()}};
const piano=(X,Y,r)=>at(X,Y,1,r,()=>{P(lg(-210,0,210,0,"#a8602f","#7c3f1c"),()=>rr(-210,-170,420,340,22),12);P("#5c2c12",()=>rr(-180,-140,360,120,14),8);P("#fff",()=>rr(-222,20,444,56,10),10);x.fillStyle=INK;for(let i=0;i<13;i++)if(i%7!=2&&i%7!=6)x.fillRect(-200+i*32,22,16,32);P("#8f4c22",()=>rr(-222,72,444,30,8),9)});
const S2=t=>{const I=1.75,hit=t>I,sh=hit?Math.max(0,1-(t-I)*2.2)*22:0;cam(K(t,0,1.04,1.6,1.1,1.8,1.16,2.6,1.12,4.6,1.2),540,K(t,0,990,2.4,1010,4.6,1050),sh,()=>{bg("street",street);
 const X=K(t,0,170,1.0,540),w=t<1?walk(t*13):{},sq=hit?1-.34*Math.exp(-(t-I)*7)*Math.cos((t-I)*26):1;shadow(540,Y0+6,K(t,1,90,I,250),K(t,1,.3,I,.55));
 const up=t>1.15&&!hit,shr=t>3.3?ss((t-3.3)/.2)*(1-ss((t-4.15)/.2)):0;
 hero(X,Y0,1.32,{...w,sq,dir:t<1?1:0,hl:up?[-96,-280]:[-92-34*shr,-105-88*shr],hr:up?[96,-280]:[92+34*shr,-105-88*shr],hr0:shr*.12,
  f:!hit?{lx:t<1?.7:0,ly:up?-1:0,fy:up?-16:0,fx:t<1?14:0,m:up?"o":"smile",big:up?1.18:1,brow:up?1:.1}:{open:t<2.15?.0:[2.75,2.95].some(b=>Math.abs(t-b)<.06)?0:1,m:t<3.3?"flat":"smirk",brow:shr*.8,lx:t>3.3?.5:0}});
 if(!hit){if(t>1.2){const q=(t-1.2)/(I-1.2);piano(540,lerp(-500,Y0-640,q*q),.06*Math.sin(t*9))}}
 else{const q=t-I;for(let i=0;i<16;i++){const vx=(rnd(i)-.5)*1500+(i%2?230:-230),vy=-500-rnd(i+7)*760,G=2300,T=(-vy+Math.sqrt(vy*vy+2*G*(560+rnd(i+3)*90)))/G,k=Math.min(q,T),X=540+vx*k*.62,Y=Y0-560+vy*k+G/2*k*k,r=(rnd(i+5)-.5)*14*k;at(X,Y,1,r,()=>i%4==0?P("#fff",()=>rr(-16,-46,32,92,6),8):P(i%3?"#a8602f":"#7c3f1c",()=>poly(-60-rnd(i)*30,-22,30+rnd(i+1)*40,-34,60,20,-40,34),9))}
  for(let i=0;i<14;i++){const a=i*TAU/14,R=140+out(q/.7)*330;x.globalAlpha=.9*cl(1-q/.75);x.fillStyle="#fff3dc";x.beginPath();el(540+Math.cos(a)*R,Y0-120+Math.sin(a)*R*.34,(90-60*cl(q))*1,70-40*cl(q));x.fill()}x.globalAlpha=1;
  if(q<.22)lines(540,Y0-420,150,150+q*2600,12,"#fff",16);
  if(q>.95){const k=cl((q-.95)/.22),b=q>1.17?Math.min((q-1.17)/.5,1):0;at(lerp(560,700,b),lerp(300,Y0-560,k*k)-Math.sin(b*3.14)*120+b*b*560,1,b*8+.4,()=>P("#fff",()=>rr(-16,-46,32,92,6),8))}}});dust(t);vig();cap(t,"МУТАЦИЯ LRP5","Кости почти","НЕ ЛОМАЮТСЯ")};

// 3. muscles from the sofa ---------------------------------------------------
const room=()=>{x.fillStyle=lg(0,0,0,1300,"#ff9d5c","#ffc27a");x.fillRect(0,0,W,H);x.fillStyle="rgba(255,255,255,.13)";for(let i=0;i<9;i++)x.fillRect(i*130,0,62,1350);P("#8fdcff",()=>rr(90,620,270,320,16),12);P("#fff",()=>el(180,740,44,28),0);x.lineWidth=11;x.strokeStyle=INK;x.beginPath();x.moveTo(225,620);x.lineTo(225,940);x.moveTo(90,780);x.lineTo(360,780);x.stroke();P("#fff",()=>rr(770,600,220,260,10),11);icon("arm",880,740,1.1);P("#a5633a",()=>x.rect(-20,1330,W+40,700),10);x.lineWidth=5;x.strokeStyle="#7d4523";for(let i=1;i<6;i++){x.beginPath();x.moveTo(0,1330+i*95);x.lineTo(W,1330+i*95);x.stroke()}
 P("#ffe08a",()=>poly(925,850,1035,850,1070,960,890,960),10);P("#6b3f22",()=>rr(970,960,20,380,6),8)};
const S3=t=>{const pops=[1.05,1.85,2.65],m=pops.reduce((a,p,i)=>a+back((t-p)/.3)*(t>p?1/3:0),0),fl=ss((t-3.0)/.28),near=pops.some(p=>t>p&&t<p+.12);cam(K(t,0,1.03,2.6,1.1,3.2,1.17,4.4,1.22),540,K(t,0,1000,4.4,1010),near?7:0,()=>{bg("room",room);
 shadow(540,1500,430,.35);P(lg(0,900,0,1400,"#38bfa7","#1f8d80"),()=>rr(140,900,800,470,70),12);P("#2aa593",()=>rr(180,1180,720,190,40),11);
 const ch=(t*2.1)%1,bite=t<2.9?K(ch,0,0,.35,1,.6,1,1,0):0,ly=1250;
 hero(540,ly,1.38,{hip:-62,fl:[-62,118],fr:[62,118],m:cl(m,0,1.1),bare:m>.97,sq:near?.93:1,front:"lr",hl:[lerp(-70,-176,fl)-95*Math.sin(fl*3.1416),lerp(-92,-300,fl)],hr:[lerp(lerp(84,46,bite),176,fl)+95*Math.sin(fl*3.1416),lerp(lerp(-82,-222,bite),-300,fl)],hr0:fl*.05*Math.sin(t*6),
  f:t<.95?{m:bite>.7?"o":"smile",mo:.7,lx:.5,open:.75}:fl>.5?{m:"smirk",brow:.6,bt:1,open:.72,lx:Math.sin(t*3)*.7}:{m:bite>.7?"o":"flat",mo:.7,lx:near?0:.9*Math.sin(t*5),ly:.6,brow:near?1:.4,big:near?1.2:1.05}});
 if(fl<.6)at(540-70*1.38,ly-88*1.38,1,-.12,()=>{P("#ff4f64",()=>poly(-62,-84,-44,-74,-22,-86,0,-74,22,-86,44,-74,62,-84,56,66,-56,66),10);x.font="900 34px Inter";x.textAlign="center";x.fillStyle="#fff";x.fillText("ЧИПС",0,8)});
 else at(230,1470,1,1.35,()=>P("#ff4f64",()=>poly(-62,-84,-44,-74,-22,-86,0,-74,22,-86,44,-74,62,-84,56,66,-56,66),10));
 P("#38bfa7",()=>rr(90,1060,140,330,60),12);P("#38bfa7",()=>rr(850,1060,140,330,60),12);
 pops.forEach((p,i)=>{const q=t-p;if(q>0&&q<.3)for(const e of[-1,1])lines(540+e*170,1040,60+q*260,110+q*420,7,"#fff",11)});if(fl>.5)for(let i=0;i<6;i++){const q=(t*1.4+i/6)%1;star(540+(i%2?1:-1)*(270+rnd(i)*130),1060-i*62-q*30,22*Math.sin(q*3.14)+2,"#fff6b8",t)}});dust(t);vig();cap(t,"МУТАЦИЯ MSTN","Мышцы растут","ПОЧТИ САМИ")};

// 4. short sleeper -------------------------------------------------------------
const S4=t=>{const d=ss((t-.25)/1.35),up=t>1.95,j=cl((t-1.95)/.6);cam(K(t,0,1.03,1.9,1.09,2.6,1.05,4.4,1.12),540,1000,0,()=>{
 const mixc=(a,b)=>`rgb(${a.map((v,i)=>Math.round(lerp(v,b[i],d))).join()})`;x.fillStyle=mixc([44,38,104],[126,104,200]);x.fillRect(-60,-80,1200,2100);x.fillStyle="rgba(255,255,255,.05)";for(let i=0;i<9;i++)for(let k=0;k<11;k++){x.beginPath();el(i*140+(k%2)*70,k*130,14,14);x.fill()}
 P(mixc([22,20,70],[255,176,120]),()=>rr(110,560,400,430,20),14);x.save();x.beginPath();rr(117,567,386,416,14);x.clip();for(let i=0;i<14;i++){x.fillStyle=`rgba(255,255,255,${(1-d)*.9})`;x.beginPath();el(120+rnd(i)*380,570+rnd(i+30)*260,4,4);x.fill()}P("#fff3b0",()=>el(lerp(200,480,d),lerp(680,1060,d),42,42),7);P("#ffd23d",()=>el(310,lerp(1100,860,d),70,70),7);x.fillStyle="#231c55";for(let i=0;i<6;i++)x.fillRect(110+i*70,900-rnd(i+4)*70,62,200);x.restore();x.lineWidth=14;x.strokeStyle="#fff";x.beginPath();x.moveTo(310,567);x.lineTo(310,983);x.moveTo(117,775);x.lineTo(503,775);x.stroke();P(null,()=>rr(110,560,400,430,20),12);
 const hrs=lerp(23,29,d);at(800,735,up?1+.05*Math.exp(-(t-1.95)*4)*Math.sin(t*40):1,0,()=>{P("#fff",()=>el(0,0,150,150),14);x.fillStyle=INK;for(let i=0;i<12;i++){const a=i*TAU/12;x.beginPath();el(Math.sin(a)*122,-Math.cos(a)*122,i%3?6:10,i%3?6:10);x.fill()}for(const[a,l,w]of[[hrs/12*TAU,70,17],[hrs*TAU,104,11]]){x.lineWidth=w;x.strokeStyle=INK;x.beginPath();x.moveTo(0,0);x.lineTo(Math.sin(a)*l,-Math.cos(a)*l);x.stroke()}P("#ff4f64",()=>el(0,0,13,13),5)});
 P("#4c2f78",()=>x.rect(-60,1330,1200,700),11);P("#7d4fd0",()=>el(560,1600,470,120),9);
 P("#9a5a34",()=>rr(60,1010,60,400,16),12);P("#b36c40",()=>rr(80,1230,900,130,20),12);P("#fff",()=>rr(100,1160,820,100,34),11);P("#fff",()=>rr(120,1100,230,90,40),10);
 if(!up){head(262,1066+Math.sin(t*3)*4,1.12,{open:0,m:"o",mo:.55+.25*Math.sin(t*3)},HAIR.curl,-.5);zz(350,960,t)}
 P(lg(0,1060,0,1300,"#ff7d98","#e24d78"),()=>{const h=up?30:0;x.moveTo(330,1290);x.quadraticCurveTo(330,1090+h*2+Math.sin(t*3)*6,480,1100+h*2);x.quadraticCurveTo(700,1070+h*2,860,1130+h);x.quadraticCurveTo(960,1160,960,1290);x.closePath()},11);x.fillStyle="rgba(255,255,255,.35)";for(let i=0;i<6;i++){x.beginPath();el(420+i*92,1200+(i%2)*44,15,15);x.fill()}
 at(800,1128,1,0,()=>{const b=Math.sin(t*2.6)*4;P("#ffb04d",()=>el(0,-34-b,98,56+b),10);P("#ffb04d",()=>el(-92,-46,46,40),9);P("#ffb04d",()=>poly(-126,-70,-124,-108,-98,-84),8);P("#ffb04d",()=>poly(-88,-86,-66,-110,-60,-72),8);x.lineWidth=6;x.strokeStyle=INK;for(const e of[-108,-78]){x.beginPath();x.arc(e,-50,8,.2,2.9);x.stroke()}x.strokeStyle="#e07f1f";for(const q of[-20,14,48]){x.beginPath();x.moveTo(q,-84-b);x.lineTo(q+4,-58-b);x.stroke()}});if(up)zz(720,1010,t);
 if(up){const X=lerp(280,540,out(j)),Y=lerp(1230,1500,j)-Math.sin(j*3.1416)*215,ld=t-2.55,sq=ld>0?1-.24*Math.exp(-ld*8)*Math.cos(ld*24):1.08,b=ld>.5?Math.abs(Math.sin((ld-.5)*7))*34:0;if(j>.3)shadow(X,1508,130*j);
  if(ld>0){x.globalAlpha=.9;lines(X,1190,330,400+20*Math.sin(t*14),14,"#ffe98a",13);x.globalAlpha=1}
  hero(X,Y-b,1.34,{sq,hl:[-118-6*Math.sin(t*14),-318],hr:[118+6*Math.sin(t*14),-318],fl:j<1?[-50,-24]:[-38,0],fr:j<1?[56,-34]:[38,0],col:"#57c8ff",cd:"#2f97d6",pants:"#57c8ff",f:{m:"grin",big:1.2,brow:1,open:Math.abs(t-3.6)<.07?0:1}})}});dust(t,"rgba(255,240,200,.5)");vig();cap(t,"МУТАЦИЯ DEC2","Выспался","ЗА 6 ЧАСОВ")};

// 5. endless stamina -----------------------------------------------------------
const park=()=>{for(const o of[-1080,0,1080]){for(const[a,b,s]of[[120,1290,1.5],[430,1300,1.15],[700,1285,1.7],[960,1300,1.2]])tree(o+a,b,s,a%4?"#46c46f":"#7ed957",a%4?"#2b9b57":"#4fb04a")}};
const S5=t=>{const v=760,S=t*v;cam(1.05+.05*ss(t/4),540,985,0,()=>{x.fillStyle=lg(0,0,0,1300,"#36b3ff","#bdf0ff");x.fillRect(-60,-80,1200,2100);P("#fff2a8",()=>el(850,640,80,80),9);x.fillStyle="#7fd96b";x.beginPath();x.moveTo(-60,1300);for(let i=0;i<=24;i++)x.lineTo(-60+i*50,1040+Math.sin(i*.55+S*.0006)*70);x.lineTo(1140,1300);x.fill();
 const pk=cached("park",park,5),o=(S*.55)%W;x.drawImage(pk,-o,0);x.drawImage(pk,W-o,0);P("#6bcb5a",()=>x.rect(-60,1270,1200,90),9);P("#e8674f",()=>x.rect(-60,1350,1200,700),10);x.lineWidth=12;x.strokeStyle="#fff";for(const y of[1460,1600]){x.setLineDash([130,80]);x.lineDashOffset=S;x.beginPath();x.moveTo(-60,y);x.lineTo(1140,y);x.stroke()}x.setLineDash([]);
 const sg=1500-(t-1.0)*v*.95+400;if(sg>-300&&sg<1500)at(sg,1350,1,0,()=>{P("#b9bfd6",()=>rr(-14,-380,28,380,6),9);P("#2f6bff",()=>rr(-150,-560,300,190,22),12);x.font="900 92px Inter";x.textAlign="center";x.fillStyle="#fff";x.fillText("42 км",0,-432)});
 const run=(X,Y,s,hair,col,cd,ph)=>{const p=t*13+ph,w=walk(p,62,46);shadow(X,Y+4,110*s);hero(X,Y,s,{...w,dir:1,lean:.32,hd:[22,10+Math.sin(p*2)*6],col,cd,hair,hl:[-30-60*Math.sin(p),-140],hr:[50+60*Math.sin(p),-150],f:{m:"pant",open:.5,bt:-1,brow:.5,fx:16,lx:.6}});for(let i=0;i<3;i++){const q=(t*1.7+i/3+ph)%1;P("#8fe3ff",()=>el(X-60-q*90,Y-400*s-Math.sin(q*3)*50+i*24,9,13),5)}};
 run(930-t*330,1400,.98,HAIR.spike,"#46c46f","#2b9b57",1);run(1500-t*400,1408,1.02,HAIR.cap,"#ff7d98","#e24d78",2.6);
 const p=t*15,w=walk(p,66,50);shadow(500,1514,150);x.strokeStyle="rgba(255,255,255,.75)";x.lineWidth=9;for(let i=0;i<6;i++){const q=(t*3+rnd(i))%1;x.beginPath();x.moveTo(300-q*300,1130+i*62);x.lineTo(180-q*300,1130+i*62);x.stroke()}
 const sip=K(t,1.5,0,1.8,1,2.4,1,2.7,0),hx=lerp(96,58,sip),hy=lerp(-170,-222,sip);
 hero(500,1510,1.36,{...w,dir:1,lean:.1,hd:[8,Math.sin(p*2)*4],hl:[-40-50*Math.sin(p),-128],hr:[hx,hy],front:"r",f:{m:sip>.5?"flat":"smile",open:sip>.5?0:.8,fx:18,lx:.6,brow:.3},over(){at(hx+20,hy-26,.95,-sip*.5,()=>{P("#fff",()=>{x.moveTo(-26,-26);x.lineTo(26,-26);x.lineTo(20,24);x.quadraticCurveTo(0,32,-20,24);x.closePath()},8);P(null,()=>x.arc(28,-4,13,-1.4,1.4),8);x.fillStyle="#ff4f64";x.beginPath();el(0,0,9,9);x.fill();x.lineWidth=6;x.strokeStyle="rgba(255,255,255,.85)";for(const e of[-9,9]){x.beginPath();x.moveTo(e,-36);x.quadraticCurveTo(e+10*Math.sin(t*6),-52,e,-70);x.stroke()}})}})});dust(t);vig();cap(t,"МУТАЦИЯ EPOR","Больше кислорода","БЕЖИШЬ БЕЗ ОДЫШКИ")};

// 6. the downside ----------------------------------------------------------------
const S6=t=>{const J=1.0,I=1.62,F=2.2,fl=1520,wy=930,sh=t>F?Math.max(0,1-(t-F)*2.4)*20:t>I?Math.max(0,1-(t-I)*4)*7:0;cam(K(t,0,1.02,2.2,1.04,3.0,1.12,5.4,1.2),K(t,2.2,540,3.2,560),K(t,0,890,1.4,900,2.2,1000,3.2,1060,5.4,1080),sh,()=>{
 x.fillStyle=lg(0,300,0,930,"#49b8ff","#c9f3ff");x.fillRect(-60,-80,1200,1100);for(const[a,b,q]of[[820,560,1],[420,640,.7]]){x.fillStyle="#fff";for(const[c,d,r]of[[0,0,62],[70,14,46],[-70,14,46]]){x.beginPath();el(a+c*q+t*8,b+d*q,r*q,r*q*.8);x.fill()}}
 x.drawImage(cached("pool",()=>{x.fillStyle=lg(0,900,0,1540,"#3fc4f0","#1d7fc9");x.fillRect(0,900,W,1020);x.strokeStyle="rgba(255,255,255,.22)";x.lineWidth=5;for(let i=0;i<12;i++){x.beginPath();x.moveTo(i*98,900);x.lineTo(i*98,1540);x.stroke()}for(let j=0;j<7;j++){x.beginPath();x.moveTo(0,940+j*98);x.lineTo(W,940+j*98);x.stroke()}P("#8fd8ee",()=>x.rect(-20,1540,W+40,420),10)},3),-40,0,1160,H);
 x.fillStyle="rgba(255,255,255,.12)";for(let i=0;i<5;i++){x.beginPath();x.moveTo(120+i*220,930);x.lineTo(190+i*220,930);x.lineTo(80+i*220+Math.sin(t+i)*30,1540);x.lineTo(-40+i*220+Math.sin(t+i)*30,1540);x.fill()}
 if(t>F){const q=out((t-F)/.25);x.lineWidth=9;x.strokeStyle="#1b4f7d";for(let i=0;i<7;i++){const a=Math.PI*(.04+i*.153);x.beginPath();x.moveTo(600+Math.cos(a)*60,fl+22+Math.sin(a)*14);x.lineTo(600+Math.cos(a+.1)*150*q,fl+22+Math.sin(a+.1)*70*q);x.lineTo(600+Math.cos(a-.05)*260*q,fl+22+Math.sin(a-.05)*150*q);x.stroke()}}
 const bnc=t<J?Math.abs(Math.sin(t*9))*46:0;let X,Y,r=0,o;
 if(t<J){X=235;Y=850-bnc}else if(t<I){const q=(t-J)/(I-J);X=lerp(235,600,q);Y=lerp(850,1010,q)-Math.sin(q*3.1416)*120}else{const q=cl((t-I)/(F-I));X=600;Y=lerp(1010,fl,q*q*.6+q*.4)}
 const ld=t-F,sq=ld>0?1-.36*Math.exp(-ld*6)*Math.cos(ld*22):t>I?1.12:1,g={col:"#ff8a3d",cd:"#e0661c",pants:"#7b4fe0",goggles:1};
 if(t<J+.5){const q=t<J?Math.sin(t*9):Math.sin((t-J)*40)*Math.exp(-(t-J)*7)*1.5;P("#e9edf8",()=>rr(-30,880,120,60,10),10);x.lineWidth=36;x.strokeStyle=INK;x.beginPath();x.moveTo(-40,868);x.quadraticCurveTo(170,868,300,868+q*14);x.stroke();x.lineWidth=18;x.strokeStyle="#fff";x.stroke()}else{P("#e9edf8",()=>rr(-30,880,120,60,10),10);x.lineWidth=36;x.strokeStyle=INK;x.beginPath();x.moveTo(-40,868);x.lineTo(300,868);x.stroke();x.lineWidth=18;x.strokeStyle="#fff";x.stroke()}
 if(ld>0)shadow(600,fl+6,120,.3);const lk=t>3.7&&t<4.7;
 hero(X,Y,.98,t<J?{...g,sq:bnc<8?.88:1,hl:[-108,-220],hr:[108,-220],f:{m:"grin",brow:.6,lx:.6,fx:10}}:t<I?{...g,hl:[-110,-310],hr:[118,-310],fl:[-50,-20],fr:[50,-30],f:{m:"grin",big:1.1,brow:1,fx:8}}:ld<0?{...g,sq,hl:[-96,-330],hr:[96,-330],f:{m:"o",big:1.25,brow:1,ly:-.6}}:{...g,sq,hl:[-94,-108],hr:[94,-108],hr0:lk?-.12:0,f:{m:t<4.8?"flat":"wavy",open:ld<.25?0:[2.9,3.15,4.95].some(b=>Math.abs(t-b)<.06)?0:.85,ly:lk?-1:0,lx:lk?.5:0,fy:lk?-14:0,bt:-1,brow:.2}});
 if(t>I){const q=t-I;for(let i=0;i<26;i++){const u=(q*(1.1+rnd(i)*.6)+(q<1.2?0:rnd(i+8)))%1.5;const bx=600+(rnd(i+4)-.5)*(q<1.2?230:120)+Math.sin(u*9+i)*12,by=(q<1.2?lerp(1000,Math.min(Y,fl)-60,rnd(i+2)):fl-330)-u*320;if(by>wy+20&&(q<1.2||i<6))bub(bx,by,6+rnd(i+1)*15)}}
 x.fillStyle="rgba(40,150,225,.16)";x.fillRect(-60,wy,1200,640);P("rgba(190,240,255,.85)",()=>{x.moveTo(-60,wy+30);for(let i=0;i<=40;i++)x.lineTo(-60+i*30,wy+Math.sin(i*.8+t*5)*9);x.lineTo(1140,wy+30);x.closePath()},0);x.lineWidth=9;x.strokeStyle="#fff";x.beginPath();for(let i=0;i<=40;i++)x.lineTo(-60+i*30,wy+Math.sin(i*.8+t*5)*9);x.stroke();
 if(t>I&&t<I+.9){const q=t-I;for(let i=0;i<24;i++){const vx=(rnd(i)-.5)*900,vy=-500-rnd(i+5)*700,Y=wy+vy*q+1800*q*q;if(Y<wy+30)P(i%3?"#bff1ff":"#fff",()=>el(600+vx*q,Y,10+rnd(i+2)*18,14+rnd(i+2)*22),7)}}
 const dy=wy-12+Math.sin(t*3)*9+(t>I?-40*Math.exp(-(t-I)*3)*Math.abs(Math.sin((t-I)*9)):0);at(860,dy,1,Math.sin(t*2.4)*.1,()=>{P("#ffd23d",()=>{x.moveTo(-86,-14);x.quadraticCurveTo(-60,40,10,40);x.quadraticCurveTo(82,40,84,-20);x.quadraticCurveTo(50,-6,10,-18);x.closePath()},9);P("#ffd23d",()=>el(-34,-62,50,48),9);P("#ff8a3d",()=>{x.moveTo(-80,-64);x.lineTo(-118,-52);x.lineTo(-78,-42);x.closePath()},8);x.fillStyle=INK;x.beginPath();el(-50,-72,8,11);x.fill()})});vig();
 if(t<F)cap(t,null,"Но есть","МИНУС…");else cap(t-F,"ШУТКА ПРИРОДЫ","Такие кости","ТЯНУТ НА ДНО",.15)};

// 7. choose --------------------------------------------------------------------------
const S7=t=>{burst(540,1000,"#0fa3a3","#16b8b0",t*.3);cam(1+.03*ss(t/4),540,960,0,()=>{const c=[["bone","КОСТИ","#ffb347"],["arm","МЫШЦЫ","#8d6bff"],["moon","СОН","#3d7bff"],["drop","ВЫНОСЛИВОСТЬ","#5bd47e"]],sel=Math.floor(cl((t-1.2)/.55,0,3.99)),on=t>1.2&&t<3.4;
 c.forEach(([i,n,f],k)=>{const q=back((t-.25-k*.13)/.32),X=310+(k%2)*460,Y=668+Math.floor(k/2)*366;if(q<=0)return;const a=on&&sel==k;at(X,Y,q*(a?1:.92),(k%2?1:-1)*.03+Math.sin(t*3+k)*.012,()=>{P("rgba(10,5,40,.3)",()=>rr(-196,-160,420,370,40),0);P("#fffaf0",()=>rr(-205,-175,410,360,40),12,a?"#ffe02e":INK);P(f,()=>rr(-177,-147,354,214,26),8);icon(i,0,-40,1.35,Math.sin(t*4+k)*.06);text(n,0,143,58,INK,350,0)})});
 const h=out((t-.5)/.45),lx=on?(sel%2?.9:-.9):0;hero(540,lerp(2150,1690,h),1.12,{hl:on&&!(sel%2)?[-150,-300]:[-100,-250],hr:on&&sel%2?[150,-300]:[100,-250],hr0:lx*.08,f:on?{lx,ly:-1,fy:-14,fx:lx*14,m:"o",mo:.6,brow:.8}:{m:"grin",big:1.1,brow:.7}})});dust(t);vig();cap(t,null,"Какую мутацию","ВЫБЕРЕШЬ ТЫ?")};

const S=[S1,S2,S3,S4,S5,S6,S7],TR=.2;
window.frame=t=>{let i=0;while(i<6&&t>=CUT[i+1])i++;const u=t-CUT[i];x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.lineCap=x.lineJoin="round";
 if(i&&u<TR){const q=ss(u/TR);x.save();x.translate(-q*W,0);S[i-1](CUT[i]-CUT[i-1]);x.restore();x.save();x.translate((1-q)*W,0);x.beginPath();x.rect(0,0,W,H);x.clip();S[i](u);x.restore()}else S[i](u)}}};
