const fs=require('fs'),path=require('path');
const T=path.resolve(__dirname,'../ornament_icons')+'/';
const R=require(T+'render.js'),{decode}=require(T+'png.js');
const SCALE=1.3;
// 1404 gr2/obj (x right, y up, z stern) -> Anno 1800 (x bow, y up, z): quarter turn about y, the orientation the Dhow has (its yards lean the same way)
const xf=v=>[-v[2]*SCALE,v[1]*SCALE,v[0]*SCALE], xn=n=>[-n[2],n[1],n[0]];
function readObj(f){const V=[],VT=[],VN=[],groups=[];let g=null;
 for(const l of fs.readFileSync(f,'utf8').split(/\r?\n/)){const p=l.trim().split(/\s+/);
  if(p[0]==='v')V.push(p.slice(1,4).map(Number));else if(p[0]==='vt')VT.push(p.slice(1,3).map(Number));else if(p[0]==='vn')VN.push(p.slice(1,4).map(Number));
  else if(p[0]==='g'){g={name:p.slice(1).join(' '),tris:[]};groups.push(g);}
  else if(p[0]==='f'){if(!g){g={name:'',tris:[]};groups.push(g);}const c=p.slice(1).map(s=>s.split('/').map(x=>+x-1));for(let i=1;i+1<c.length;i++)g.tris.push([c[0],c[i],c[i+1]]);}}
 return {V,VT,VN,groups};}
const sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],norm=a=>{const l=Math.hypot(...a)||1;return a.map(x=>x/l)};
// triangles in Anno space: {v,n,uv,g}; uv taken as is: evegr2toobj already writes v top-down for these 1404 ship meshes
// (with 1 - v the hull sampled the wrong islands: no gold shields, plain planks; seen in game 2026-12-07)
function annoTris(o,raw){const out=[];for(const g of o.groups)for(const t of g.tris){
  out.push({g:g.name,v:t.map(c=>raw?o.V[c[0]]:xf(o.V[c[0]])),n:t.map(c=>raw?o.VN[c[2]]:xn(o.VN[c[2]])),uv:t.map(c=>[o.VT[c[1]][0],o.VT[c[1]][1]]),k:t.map(c=>c.join('/'))});}
 return out;}
function view(tris,out,o={}){const size=o.size||700;const r=R.render({tris,decals:[],sprites:[]},{el:o.el??20,az:o.az??320,mirror:true,size,amb:0.45,dif:0.7,groundClip:-100,ss:2,alphaRef:o.alphaRef??128,
  fit:{groundPts:tris.flatMap(t=>t.v),width:size*0.85,bottom:size*0.93,top:size*0.05,maxW:size*0.9},...o.look});
 const img=r.img;for(let i=0;i<size*size;i++){const a=img[i*4+3];for(let k=0;k<3;k++)img[i*4+k]=img[i*4+k]*a+ (o.bg||[70,90,110])[k]*(1-a);img[i*4+3]=1;}
 R.toPng(out,img,size,null);}
module.exports={fs,path,R,decode,readObj,annoTris,view,xf,xn,SCALE,sub,cross,dot,norm,T};
