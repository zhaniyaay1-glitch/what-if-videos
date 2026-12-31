(async()=>{const o={},s=ms=>new Promise(r=>setTimeout(r,ms)),r=v=>[v.x,v.y,v.z].map(x=>+x.toFixed(2)),until=async(f,t=25000)=>{const a=performance.now();while(!f()){if(performance.now()-a>t)throw new Error('long '+f);await s(40);}};const key=(c,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c,bubbles:true,cancelable:true}));
 try{G.R.render=(a,c)=>{a.updateMatrixWorld();c.updateMatrixWorld();};G.from=1;o.pm0=document.getElementById('pm').hidden;document.getElementById('pc').click();await until(()=>G.playing);o.pm=document.getElementById('pm').hidden;await until(()=>G.cards.list.length==3);G.move.limit=99;
 key('KeyD',1);await s(700);key('KeyD',0);await s(300);o.right=r(G.cam.position);key('KeyS',1);await s(500);key('KeyS',0);o.back=r(G.cam.position);
 // Esc: pause and go on
 key('Escape',1);key('Escape',0);await s(300);o.esc=[G.paused,G.menu.isOpen];const x=G.cam.position.x;key('KeyA',1);await s(300);key('KeyA',0);o.still=G.cam.position.x===x;key('Escape',1);key('Escape',0);await s(100);o.esc2=[G.paused,G.menu.isOpen];
 // another case by a click on the picture
 document.getElementById('pm').click();await s(400);const cv=G.R.domElement,click=async id=>{const m=G.menu,b=m.list.find(q=>q.id==id),p=m.m.localToWorld(G.cam.position.clone().set((b.x+b.w/2)/1500-.5,.5-(b.y+b.h/2)/m.H,0)).project(G.cam),R=cv.getBoundingClientRect(),X=R.left+(p.x+1)/2*R.width,Y=R.top+(1-p.y)/2*R.height;for(const t of['pointermove','pointerdown','pointerup']){cv.dispatchEvent(new PointerEvent(t,{clientX:X,clientY:Y,bubbles:true,pointerId:1,button:0,isPrimary:true}));await s(120);}};
 await click('case:ring');o.changing=!!G.changing;await until(()=>G.ready&&G.playing&&!G.changing);await s(500);o.ring=[document.title,location.search,Object.keys(G.person).join(),r(G.cam.position),document.getElementById('m').hidden,document.getElementById('name').textContent];
 // the wrong answer, the hint, then again from the start
 G.log.length=0;document.getElementById('pm').click();await s(300);await click('again');await s(400);o.again=[G.playing,G.paused,G.log.map(l=>l.type)];
 document.getElementById('pm').click();await s(300);history.pushState=()=>{};const b=G.menu.list.find(q=>q.id=='exit');o.exit=!!b;
 }catch(e){o.err=String(e.stack||e);}return o})()
