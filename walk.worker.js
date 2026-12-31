// prepares the pictures for walking away from the desk, beside the game: nothing here can make the headset stutter
const gz=async u=>{const r=await fetch(u);if(!r.ok)throw new Error('missing '+u);return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();};
const HF=new Uint16Array(65536);{const f=new Float32Array(1),i=new Uint32Array(f.buffer);for(let k=1;k<65536;k++){f[0]=k/3000;const x=i[0],e=(x>>>23)-112,m=x&0x7fffff;HF[k]=e<=0?(e<-10?0:((m|0x800000)>>(1-e))+0x1000>>13):(e<<10)+((m+0x1000)>>13);}}
// red: the farthest of the 3x3 points around; green: the nearest within r points. Where green is much nearer, the picture shows the edge of something else
function dep(h,w,hh,r){const o=new Uint16Array(w*hh*2),ta=new Uint16Array(w*hh),tb=new Uint16Array(w*hh),tc=new Uint16Array(w*hh),td=new Uint16Array(w*hh);
  for(let y=0;y<hh;y++)for(let x=0;x<w;x++){let a=0,b=65535;for(let k=-r;k<=r;k++){const v=h[y*w+(x+k+w)%w];if(v<b)b=v;if(k>=-1&&k<=1&&v>a)a=v;}ta[y*w+x]=a;tb[y*w+x]=b;}
  for(let y=0;y<hh;y++)for(let x=0;x<w;x++){let a=0,b=65535;for(let k=-r;k<=r;k++){const q=Math.min(hh-1,Math.max(0,y+k))*w+x;if(tb[q]<b)b=tb[q];if(k>=-1&&k<=1&&ta[q]>a)a=ta[q];}tc[y*w+x]=a;td[y*w+x]=b;}
  for(let y=0;y<hh;y++){const y0=Math.max(0,y-1)*w,y1=y*w,y2=Math.min(hh-1,y+1)*w;for(let x=0;x<w;x++){const l=(x+w-1)%w,k=(x+1)%w,q=(y1+x)*2;o[q]=HF[tc[y1+x]];o[q+1]=HF[((td[y0+l]+td[y0+x]+td[y0+k]+td[y1+l]+td[y1+x]*2+td[y1+k]+td[y2+l]+td[y2+x]+td[y2+k])/10)|0];}}return o;}
const undo=(u,W,H)=>{const h=new Uint16Array(W*H);for(let y=0;y<H;y++){let c=0;for(let x=0;x<W;x++){c=(c+u[y*W+x])&65535;h[y*W+x]=c;}}return h;};
const blobs={},depths={};
const blob=u=>blobs[u]??=fetch(u).then(r=>{if(!r.ok)throw new Error('missing '+u);return r.blob();}).catch(e=>{delete blobs[u];throw e;});
const depth=async u=>undo(new Uint16Array(await(depths[u]??=gz(u))),1920,960);
const draw=async(u,w,h,exact)=>{const b=await createImageBitmap(await blob(u)),c=new OffscreenCanvas(w,h),g=c.getContext('2d',{willReadFrequently:true});if(exact)g.imageSmoothingEnabled=false;g.drawImage(b,0,0,w,h);b.close();return g;};
// the fourth channel of the small pictures: how far from the edge of something nearer (the picture fades out there), and the kind of surface; see walk/soft.py
const soft=(p,q)=>{for(let k=0;k<p.length;k+=4)p[k+3]=q[k];return p.buffer;};
let line=Promise.resolve();
self.onmessage=({data:m})=>{line=line.then(async()=>{try{
  if(m.do=='mesh'){const b=await gz(m.url);postMessage({id:m.id,buf:b},[b]);}
  else if(m.do=='low'){ // small version for the places that the two nearest pictures do not show
    const g=await draw(m.pic,1920,960),f=m.soft&&await draw(m.soft,1920,960,true),q=g.getImageData(0,0,1920,960).data,p=f?soft(q,f.getImageData(0,0,1920,960).data):q.buffer,h=await depth(m.dep),s=new Uint16Array(960*480);for(let y=0;y<480;y++)for(let x=0;x<960;x++){const q=y*2*1920+x*2;s[y*960+x]=Math.max(h[q],h[q+1],h[q+1920],h[q+1921]);}
    const n=new Uint16Array(960*480);for(let y=0;y<480;y++)for(let x=0;x<960;x++){const q=y*2*1920+x*2;n[y*960+x]=Math.min(h[q],h[q+1],h[q+1920],h[q+1921]);}const a=dep(s,960,480,1),b=dep(n,960,480,1);for(let i=1;i<b.length;i+=2)a[i]=b[i];postMessage({id:m.id,pic:p,dep:a.buffer},[p,a.buffer]);}
  else if(m.do=='high'){const g=await draw(m.pic,3840,1920),H=120;const d=dep(await depth(m.dep),1920,960,2);postMessage({id:m.id,dep:d.buffer},[d.buffer]);for(let y=0;y<1920;y+=H){const p=g.getImageData(0,y,3840,H).data.buffer;postMessage({id:m.id,y,h:H,pic:p,last:y+H>=1920},[p]);}}
 }catch(e){postMessage({id:m.id,error:e.message});}});};
