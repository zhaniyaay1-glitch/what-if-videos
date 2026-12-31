// case 2, "Жоғалған сақина": a guest has lost her mother's ring and accuses the cleaner
import * as THREE from 'three'; import {gz,toned} from './people.js'; import {acted} from './acted.js';
const here={dana:q=>q<3||q>4,gulnar:q=>q>2,madina:()=>true};
const RING={id:'ring',title:'Жоғалған сақина',ends:{eg:'the ring is back, the women make peace',em:'the guest leaves in a hurry',eb:'the guest will complain'},walkers:['madina'],
  people:[['madina','arman'],['gulnar','queue'],['dana','dana',{body:'data/'}]],
  async things(E,{G,S},{DIR}){const std=o=>toned(new THREE.MeshStandardMaterial({envMap:E.arman,...o}),'prop'),pad=new THREE.Group(),b=new THREE.Mesh(new THREE.BoxGeometry(.105,.009,.105),std({color:new THREE.Color(.035,.05,.11),roughness:.95}));b.position.y=.0005;pad.add(b);
    const ring=new THREE.Group(),gold=std({color:new THREE.Color(1,.72,.30),metalness:1,roughness:.2,envMapIntensity:1.8}),t=new THREE.Mesh(new THREE.TorusGeometry(.0125,.00165,14,56),gold);const cup=new THREE.Mesh(new THREE.CylinderGeometry(.0034,.002,.0032,16),gold);cup.position.y=.0148;const st=new THREE.Mesh(new THREE.OctahedronGeometry(.0042,1),std({color:new THREE.Color(1,1,1),roughness:.04,envMapIntensity:3.2}));st.position.y=.0176;const r=new THREE.Group();r.add(t,cup,st);r.rotation.x=-1.02;r.position.y=.0085;ring.add(r);
    for(const [n,o] of [['pad',pad],['ring',ring]]){S.add(o);o.visible=false;G.props[n]={o,D:new Float32Array(await gz(DIR+n+'.prop.gz'))};}},
  // Dana's advice after a wrong answer. still: only the words, for in the acted scene the ring is taken; late: nothing can be repaired any more
  help:{1:{line:'h21'},2:{line:'h22'},3:{line:'h23'},4:{line:'h24'},5:{line:'h25',still:true},6:{line:'h26',late:true}},
  pose(n,q,kind,who){if(!here[n](q))return n=='gulnar'?'work':'off';if(kind=='talk'&&n==who)return n=='madina'&&(q==2||q==4)?'talk1':'talk0';if(kind=='think'&&n==((q==3||q==6)?'gulnar':'madina'))return'think';return n=='dana'?(kind=='talk'?'listen0':'idle'):n=='madina'&&q>1&&q<5?'listen1':'listen0';},
  end(e,W,K,{P}){if(W[6]=='C')P.gulnar.off=true;},
  // the pad and the ring follow the acted time line; in the free talk they lie on the counter
  props({G},{P,scenes,stage,first}){const f=P.madina?.f??0,seg=P.madina?.seg,s=stage();for(const n of['pad','ring']){const{o,D:A}=G.props[n],N=A.length/8-1,loop=f>=first()-.5;let i=Math.min(N,Math.max(0,f));if(loop)i=Math.floor(scenes().w5[0]*30)+2;const a=Math.floor(i),x=i-a,j=a*8,k=Math.min(N,a+1)*8;o.visible=!!seg&&(loop?(n=='pad'?s>=5:s==5):A[j+7]>.5);if(o.visible){o.position.set(A[j]+(A[k]-A[j])*x,A[j+1]+(A[k+1]-A[j+1])*x,A[j+2]+(A[k+2]-A[j+2])*x);o.quaternion.set(A[j+3],A[j+4],A[j+5],A[j+6]);}}}};
export const TITLE=RING.title,make=K=>acted(K,RING);
