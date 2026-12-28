import * as THREE from 'three';
import {FBXLoader} from 'three/addons/loaders/FBXLoader.js';
export {THREE};
const EXT=new URLSearchParams(location.search).has('kit')?'.webp':'.png';
const texL=new THREE.TextureLoader();
const tex=async(u,srgb)=>{const t=await texL.loadAsync(u);t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=8;t.wrapS=t.wrapT=THREE.RepeatWrapping;return t;};
export async function loadClip(name){
  const r=await fetch('clips/'+name+'.bin'); if(!r.ok) throw new Error('clip '+name); const b=await r.arrayBuffer();
  const hl=new DataView(b).getUint32(0,true); const h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,hl)));
  const nb=h.names.length; h.q=new Float32Array(b,4+hl,h.n*nb*4); h.p=new Float32Array(b,4+hl+h.n*nb*16,h.n*6);
  h.idx=Object.fromEntries(h.names.map((n,i)=>[n,i])); return h;
}
export async function loadChar(name,opt={}){
  const g=await new FBXLoader().loadAsync('chars/'+name+'/m.fbx');
  const d='chars/'+name+'/';
  const [hc,hn,hs,bc,bn,bs,oc]=await Promise.all([tex(d+'head_color'+EXT,1),tex(d+'head_normal'+EXT),tex(d+'head_specular'+EXT),tex(d+'body_color'+EXT,1),tex(d+'body_normal'+EXT),tex(d+'body_specular'+EXT),tex(d+'opacity_color'+EXT,1)]);
  let mesh; g.traverse(o=>{if(o.isSkinnedMesh)mesh=o;});
  const conv=(m)=>{
    const n=m.name.toLowerCase(); let r;
    const isHead=n.includes('head'),isOp=n.includes('opacity');
    r=new THREE.MeshPhysicalMaterial({map:isOp?oc:isHead?hc:bc,normalMap:isOp?null:isHead?hn:bn,roughness:isHead?0.62:isOp?0.75:0.88,metalness:0});
    r.name=n; r.userData.spec=isOp?null:isHead?hs:bs;
    if(!isOp){ r.specularColorMap=null; r.specularIntensityMap=null; r.specularIntensity=isHead?0.55:0.3; r.normalScale.set(1,1);
      const sp=isHead?hs:bs;
      r.onBeforeCompile=(s)=>{ s.uniforms.uSpec={value:sp}; s.uniforms.uHead={value:isHead?1:0};
        s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D uSpec;uniform float uHead;')
        .replace('#include <roughnessmap_fragment>',`float roughnessFactor=roughness; vec3 spT=texture2D(uSpec,vMapUv).rgb; float spL=dot(spT,vec3(.333)); roughnessFactor=clamp(roughness-spL*0.35,0.25,1.0);`)
        .replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\n material.specularF90*=clamp(0.25+spL*1.5,0.,1.); material.specularColor*=clamp(0.25+spL*2.0,0.,1.5);');
      };
    } else { r.transparent=false; r.alphaTest=0.22; r.alphaToCoverage=true; r.side=THREE.DoubleSide; r.specularIntensity=0.25; r.onBeforeCompile=(s)=>{ s.fragmentShader=s.fragmentShader.replace('#include <alphatest_fragment>','#include <alphatest_fragment>\n diffuseColor.rgb*=mix(.12,1.,smoothstep(.25,.85,diffuseColor.a));'); };}
    return r;
  };
  mesh.material=Array.isArray(mesh.material)?mesh.material.map(conv):conv(mesh.material);
  // keep only visemes + arkit morphs
  const dict={};for(const k in mesh.morphTargetDictionary){const n=(k.match(/(AA_VI|AK_|AU_|HB_|SR_).*/)||[k])[0].replace(/[^A-Za-z0-9_].*$/,'');dict[n]=mesh.morphTargetDictionary[k];}
  if(!('AA_VI_10_aa' in dict))console.log('morphs',Object.keys(mesh.morphTargetDictionary).slice(0,6).join('|')); const keep=Object.keys(dict).filter(k=>/^(AA_VI|AK_)/.test(k));
  const geo=mesh.geometry; for(const a of ['position','normal']) if(geo.morphAttributes[a]) geo.morphAttributes[a]=keep.map(k=>geo.morphAttributes[a][dict[k]]);
  mesh.morphTargetDictionary=Object.fromEntries(keep.map((k,i)=>[k,i])); mesh.morphTargetInfluences=keep.map(()=>0);
  mesh.frustumCulled=false; mesh.castShadow=true; mesh.receiveShadow=true;
  const bones={}; g.traverse(o=>{if(o.isBone||o.name.startsWith('Bip01'))bones[o.name]=o;});
  const rest={}; for(const k in bones) rest[k]={q:bones[k].quaternion.clone(),p:bones[k].position.clone()};
  const root=new THREE.Group(); root.add(g); root.scale.setScalar(0.01); 
  return {name,root,g,mesh,bones,rest};
}
