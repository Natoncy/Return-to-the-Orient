// node symmetry.js <modRoot> <list.txt> <extraRoot> <out prefix> <parts> <part>: how symmetric is each model? (mirror_island.py)
// symmetry of each model about its box centre: flip x (reflection rule d -> -d) or flip z (d -> pi-d). Mean / 95 % distance.
const {loadScene,IDENT}=require(process.argv[2]+'/.misc_data/tools/ornament_icons/scene.js');const fs=require('fs');
const out={},all=fs.readFileSync(process.argv[3],'utf8').split('\n');const n=+process.argv[6],k0=+process.argv[7];
all.forEach((c,ci)=>{if(ci%n!==k0||!c)return;let s;try{s=loadScene(process.argv[2],c,IDENT,{extraRoots:[process.argv[4]]});}catch(e){console.log('fail',c,e.message);return}
 let b=[1e9,1e9,1e9,-1e9,-1e9,-1e9];for(const t of s.tris)for(const v of t.v)for(let k=0;k<3;k++){b[k]=Math.min(b[k],v[k]);b[k+3]=Math.max(b[k+3],v[k]);}
 if(b[0]>1e8){out[c]={none:1};return}
 // area weighted samples
 let A=0;const ar=s.tris.map(t=>{const [p,q,r]=t.v,u=[0,1,2].map(i=>q[i]-p[i]),w=[0,1,2].map(i=>r[i]-p[i]);return A+=Math.hypot(u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0])/2});
 let sd=1;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;const P=[];const N=6000;
 for(let i=0,j=0;i<N;i++){const a=(i+rnd())/N*A;while(j<ar.length-1&&ar[j]<a)j++;let u=rnd(),w=rnd();if(u+w>1){u=1-u;w=1-w}const [p,q,r]=s.tris[j].v;P.push([0,1,2].map(k=>p[k]+u*(q[k]-p[k])+w*(r[k]-p[k])))}
 const D=Math.max(b[3]-b[0],b[4]-b[1],b[5]-b[2]),h=D/24;const G=new Map();const key=(x,y,z)=>Math.floor(x/h)*1e6+Math.floor(y/h)*1e3+Math.floor(z/h);
 const L=P.map(p=>[p[0]-b[0],p[1]-b[1],p[2]-b[2]]);L.forEach(p=>{const q=key(...p);(G.get(q)||G.set(q,[]).get(q)).push(p)});
 const f=(ax)=>{const W=b[ax+3]-b[ax],d=[];for(let i=0;i<N;i+=4){const p=L[i].slice();p[ax]=W-p[ax];let m=3*h;for(let a=-1;a<2;a++)for(let e=-1;e<2;e++)for(let g=-1;g<2;g++){const l=G.get(key(p[0]+a*h,p[1]+e*h,p[2]+g*h));if(l)for(const q of l){const v=Math.hypot(q[0]-p[0],q[1]-p[1],q[2]-p[2]);if(v<m)m=v}}d.push(m)}d.sort((x,y)=>x-y);return [+(d.reduce((x,y)=>x+y)/d.length).toFixed(3),+d[Math.floor(d.length*.95)].toFixed(3)]};
 out[c]={b:b.map(x=>+x.toFixed(4)),x:f(0),z:f(2)}});
fs.writeFileSync(process.argv[5]+k0+'.json',JSON.stringify(out));
