// Sinking model for the Baghlah: the hull broken into rigid pieces (one bone each) + a generated break-and-sink animation.
const fs=require('fs');const {writeGltf}=require(__dirname+'/gltfw.js');
const d=JSON.parse(fs.readFileSync('hull_tris.json','utf8'));
const cen=t=>[0,1,2].map(i=>(t.v[0][i]+t.v[1][i]+t.v[2][i])/3);
// rig components -> piece by component centre
const cc=new Map();for(const t of d.tris)if(t.m===2){const c=cen(t);const e=cc.get(t.c)||{s:[0,0,0],n:0,mnx:9,mxx:-9,mxy:-9};e.s=e.s.map((x,i)=>x+c[i]);e.n++;for(const v of t.v){e.mnx=Math.min(e.mnx,v[0]);e.mxx=Math.max(e.mxx,v[0]);e.mxy=Math.max(e.mxy,v[1]);}cc.set(t.c,e);}
const JOINTS=[{name:'root',p:[0,0,0]},{name:'stern',p:[-2.1,0.6,0]},{name:'mid',p:[-0.1,0.3,0]},{name:'bow',p:[1.9,0.5,0]},{name:'mizzen',p:[-2.0,1.3,0]},{name:'mainmast',p:[-0.19,0.7,0]}];
const tris=d.tris.map(t=>{const c=cen(t);let j;
 if(t.m===2){const e=cc.get(t.c),cx=e.s[0]/e.n;j=(e.mxy<1.8&&e.mnx>0.5)?3:cx<-1.2?4:5;}
 else j=c[0]<-0.9?1:c[0]<0.85?2:3;
 return {...t,m:t.m===2?1:0,j};});
console.log('pieces',[1,2,3,4,5].map(j=>JOINTS[j].name+':'+tris.filter(t=>t.j===j).length).join(' '));
const T=10.4,FPS=16,NF=Math.round(T*FPS)+1;
const ss=(t,a,b)=>{const x=Math.min(1,Math.max(0,(t-a)/(b-a)));return x*x*(3-2*x);};
const qmul=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
const qax=(ax,ang)=>{const s=Math.sin(ang/2);return [ax[0]*s,ax[1]*s,ax[2]*s,Math.cos(ang/2)];};
const X=[1,0,0],Y=[0,1,0],Z=[0,0,1];
// per joint: time -> {q, offset}
const MOVE={
 1:t=>({q:qmul(qax(Z,-0.75*ss(t,0.4,6.5)),qax(X,0.22*ss(t,0.3,5))),o:[-0.7*ss(t,0.4,6),-4.6*ss(t,2.2,9.6),0.2*ss(t,1,8)]}),
 2:t=>({q:qmul(qax(X,-0.55*ss(t,0.2,5)),qax(Z,0.08*ss(t,0.5,4))),o:[0,-3.4*ss(t,0.8,7.5),-0.3*ss(t,0.5,6)]}),
 3:t=>({q:qmul(qax(Z,0.85*ss(t,0.5,7)),qax(X,-0.18*ss(t,0.4,5))),o:[0.7*ss(t,0.4,6),-4.8*ss(t,3.0,10.2),-0.15*ss(t,1,8)]}),
 4:t=>({q:qmul(qax(X,1.3*ss(t,0.15,3.4)),qax(Z,-0.25*ss(t,0.3,3))),o:[-0.5*ss(t,0.4,6),-4.2*ss(t,2.4,9.2),0.4*ss(t,0.5,4)]}),
 5:t=>({q:qmul(qax(X,-1.35*ss(t,0.4,4.2)),qax(Z,0.2*ss(t,0.5,4))),o:[0.2*ss(t,0.5,6),-4.6*ss(t,2.8,9.8),-0.5*ss(t,0.6,4.5)]}),
};
module.exports={tris,JOINTS,MOVE,T};if(require.main===module)writeGltf('out/baghlah_death_lod0.gltf',tris,2,{joint:true,matNames:['baghlah_death_hull','baghlah_death_rig'],finish(g,h){
 g.nodes=JOINTS.map((j,i)=>({name:j.name,translation:j.p,rotation:[0,0,0,1],...(i===0?{children:[1,2,3,4,5],mesh:0,skin:0}:{})}));
 g.scenes=[{nodes:[0]}];
 const ibm=JOINTS.map(j=>[1,0,0,0, 0,1,0,0, 0,0,1,0, -j.p[0],-j.p[1],-j.p[2],1]);
 h.acc.push({bufferView:h.add(h.f32(ibm)),componentType:5126,count:JOINTS.length,type:'MAT4'});
 g.skins=[{inverseBindMatrices:h.acc.length-1,joints:JOINTS.map((_,i)=>i),skeleton:0}];
 const times=[...Array(NF)].map((_,i)=>[i/FPS]);h.acc.push({bufferView:h.add(h.f32(times)),componentType:5126,count:NF,type:'SCALAR',min:[0],max:[(NF-1)/FPS]});const ti=h.acc.length-1;
 const an={name:'baghlah_death_01',channels:[],samplers:[]};
 for(let j=0;j<JOINTS.length;j++){const mv=MOVE[j]||(()=>({q:[0,0,0,1],o:[0,0,0]}));const R=[],TR=[];for(const [t] of times){const m=mv(t);R.push(m.q);TR.push(JOINTS[j].p.map((x,i)=>x+m.o[i]));}
  h.acc.push({bufferView:h.add(h.f32(R)),componentType:5126,count:NF,type:'VEC4'});an.samplers.push({input:ti,output:h.acc.length-1,interpolation:'LINEAR'});an.channels.push({sampler:an.samplers.length-1,target:{node:j,path:'rotation'}});
  h.acc.push({bufferView:h.add(h.f32(TR)),componentType:5126,count:NF,type:'VEC3'});an.samplers.push({input:ti,output:h.acc.length-1,interpolation:'LINEAR'});an.channels.push({sampler:an.samplers.length-1,target:{node:j,path:'translation'}});}
 g.animations=[an];h.rebin();}});
