const fs=require('fs'),path=require('path');
function load(f){const g=JSON.parse(fs.readFileSync(f));const bufs=g.buffers.map(b=>fs.readFileSync(path.join(path.dirname(f),b.uri)));
 function acc(i){const a=g.accessors[i],bv=g.bufferViews[a.bufferView];const n={SCALAR:1,VEC2:2,VEC3:3,VEC4:4}[a.type];const out=[];const b=bufs[bv.buffer];const st=bv.byteStride||(n*(a.componentType==5126?4:a.componentType==5123?2:a.componentType==5125?4:1));
  for(let k=0;k<a.count;k++){const o=(bv.byteOffset||0)+(a.byteOffset||0)+k*st;const v=[];for(let c=0;c<n;c++){if(a.componentType==5126)v.push(b.readFloatLE(o+c*4));else if(a.componentType==5123)v.push(b.readUInt16LE(o+c*2));else if(a.componentType==5125)v.push(b.readUInt32LE(o+c*4));else v.push(b[o+c]);}out.push(n==1?v[0]:v);}return out;}
 const prims=[];for(const m of g.meshes)for(const p of m.primitives){prims.push({P:acc(p.attributes.POSITION),UV:p.attributes.TEXCOORD_0!=null?acc(p.attributes.TEXCOORD_0):null,I:acc(p.indices)});}
 return {g,prims};}
module.exports=load;
if(require.main===module){const {g,prims}=load(process.argv[2]);console.log(JSON.stringify(g.nodes));for(const p of prims){const mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];p.P.forEach(v=>v.forEach((x,i)=>{mn[i]=Math.min(mn[i],x);mx[i]=Math.max(mx[i],x)}));console.log('verts',p.P.length,'tris',p.I.length/3,mn.map(x=>x.toFixed(3)),mx.map(x=>x.toFixed(3)));if(p.UV&&p.P.length<50)p.P.forEach((v,i)=>console.log(v.map(x=>x.toFixed(3)).join(','),' uv',p.UV[i].map(x=>x.toFixed(4)).join(',')));}}
