// tris [{v,n,uv,m}] -> glTF with one primitive per material; per-vertex tangents (glTF +dP/du, w for B)
const fs=require('fs'),path=require('path');
const sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],nrm=a=>{const l=Math.hypot(...a)||1;return a.map(x=>x/l)};
function writeGltf(file,tris,nmat,extra={}){
 const prims=[];
 for(let m=0;m<nmat;m++){const P=[],N=[],UV=[],TA=[],BA=[],idx=[],map=new Map();
  for(const t of tris.filter(t=>t.m===m)){const e1=sub(t.v[1],t.v[0]),e2=sub(t.v[2],t.v[0]);const du1=t.uv[1][0]-t.uv[0][0],dv1=t.uv[1][1]-t.uv[0][1],du2=t.uv[2][0]-t.uv[0][0],dv2=t.uv[2][1]-t.uv[0][1];let r=du1*dv2-du2*dv1;
   let dPdu,dPdv;if(Math.abs(r)<1e-12){dPdu=nrm(e1);dPdv=nrm(cross(t.n[0],dPdu));}else{dPdu=e1.map((v,k)=>(v*dv2-e2[k]*dv1)/r);dPdv=e1.map((v,k)=>(e2[k]*du1-v*du2)/r);}
   const hand=dot(cross(cross(e1,e2),dPdu),dPdv)>0?1:-1;
   for(let i=0;i<3;i++){const k=[...t.v[i],...t.n[i],...t.uv[i]].map(x=>x.toFixed(5)).join(',')+'|'+hand+(extra.joint?'|'+t.j:'');let j=map.get(k);if(j===undefined){j=P.length;map.set(k,j);P.push(t.v[i]);N.push(nrm(t.n[i]));UV.push(t.uv[i]);TA.push([0,0,0]);BA.push(hand);if(extra.joint)(extra.J=extra.J||[])[m]=(extra.J[m]||[]).concat([t.j]);}
    TA[j]=TA[j].map((x,q)=>x+nrm(dPdu)[q]);idx.push(j);}}
  const TAN=TA.map((t,i)=>{let x=sub(t,N[i].map(v=>v*dot(N[i],t)));if(Math.hypot(...x)<1e-6)x=cross(N[i],[0,1,0]);if(Math.hypot(...x)<1e-6)x=[1,0,0];return [...nrm(x),BA[i]];});
  prims.push({P,N,UV,TAN,idx,J:extra.J&&extra.J[m]});}
 const bufs=[],views=[],acc=[];let off=0;
 const add=(buf,target)=>{views.push({buffer:0,byteOffset:off,byteLength:buf.length,...(target?{target}:{})});bufs.push(buf);off+=buf.length;const pad=(4-off%4)%4;if(pad){bufs.push(Buffer.alloc(pad));off+=pad;}return views.length-1;};
 const f32=arr=>{const b=Buffer.alloc(arr.length*arr[0].length*4);let o=0;for(const e of arr)for(const v of e){b.writeFloatLE(v,o);o+=4;}return b;};
 const gp=[];
 prims.forEach((p,m)=>{if(!p.P.length)return;const nv=p.P.length;const mn=[0,1,2].map(k=>Math.min(...p.P.map(q=>q[k]))),mx=[0,1,2].map(k=>Math.max(...p.P.map(q=>q[k])));
  const a={};acc.push({bufferView:add(f32(p.P),34962),componentType:5126,count:nv,type:'VEC3',min:mn,max:mx});a.POSITION=acc.length-1;
  acc.push({bufferView:add(f32(p.N),34962),componentType:5126,count:nv,type:'VEC3'});a.NORMAL=acc.length-1;
  acc.push({bufferView:add(f32(p.TAN),34962),componentType:5126,count:nv,type:'VEC4'});a.TANGENT=acc.length-1;
  acc.push({bufferView:add(f32(p.UV),34962),componentType:5126,count:nv,type:'VEC2'});a.TEXCOORD_0=acc.length-1;
  if(p.J){const jb=Buffer.alloc(nv*4);p.J.forEach((j,i)=>jb[i*4]=j);acc.push({bufferView:add(jb,34962),componentType:5121,count:nv,type:'VEC4'});a.JOINTS_0=acc.length-1;
   acc.push({bufferView:add(f32(p.J.map(()=>[1,0,0,0])),34962),componentType:5126,count:nv,type:'VEC4'});a.WEIGHTS_0=acc.length-1;}
  const ib=Buffer.alloc(p.idx.length*2);p.idx.forEach((v,i)=>ib.writeUInt16LE(v,i*2));acc.push({bufferView:add(ib,34963),componentType:5123,count:p.idx.length,type:'SCALAR'});
  gp.push({attributes:a,indices:acc.length-1,material:m});if(nv>65535)throw new Error('too many verts');});
 const bin=Buffer.concat(bufs);const binName=path.basename(file).replace(/\.gltf$/,'.bin');fs.writeFileSync(path.join(path.dirname(file),binName),bin);
 const name=path.basename(file,'.gltf');
 const g={asset:{version:'2.0',generator:'baghlah build'},scene:0,scenes:[{nodes:[0]}],nodes:[{name,mesh:0}],meshes:[{name,primitives:gp}],
  materials:[...Array(nmat)].map((_,i)=>({name:(extra.matNames||[])[i]||'mat'+i,pbrMetallicRoughness:{baseColorFactor:[1,1,1,1],metallicFactor:0,roughnessFactor:1}})),
  buffers:[{uri:binName,byteLength:bin.length}],bufferViews:views,accessors:acc};
 if(extra.finish)extra.finish(g,{add,acc,f32,rebin:()=>{const nb=Buffer.concat(bufs);fs.writeFileSync(path.join(path.dirname(file),binName),nb);g.buffers[0].byteLength=nb.length;}});
 fs.writeFileSync(file,JSON.stringify(g,null,1));return prims.map(p=>[p.P.length,p.idx.length/3]);}
module.exports={writeGltf};
