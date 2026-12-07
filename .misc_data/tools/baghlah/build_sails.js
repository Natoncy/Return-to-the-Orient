// New cloth sails for the Baghlah: Dhow sail rdms as templates (grid, UVs, pin colours, indices kept), positions/normals/tangents rewritten
// to the 1404 s_cannon_warship sail outlines. Writes out/baghlah_sail_{main,back,front}.rdm + out/sails.json (cfg transforms).
const L=require(__dirname+'/lib.js');const {fs,sub,cross,dot,norm}=L;
const qrot=(q,v)=>{const [x,y,z,w]=q,[vx,vy,vz]=v;const tx=2*(y*vz-z*vy),ty=2*(z*vx-x*vz),tz=2*(x*vy-y*vx);return [vx+w*tx+(y*tz-z*ty),vy+w*ty+(z*tx-x*tz),vz+w*tz+(x*ty-y*tx)];};
const DH=require('path').resolve(__dirname,'../../..').split(require('path').sep).join('/')+'/data/graphics/vehicle/orient/orient_cargo_ship/rdm/';
const SRC={ // 1404 cfg transform; corner vertex numbers (1-based obj): c1 yard end at the short side, c0 other yard end, c3 short-side lower corner, c2 clew
 main:{obj:'mn',p:[-0.147624,2.625580,0.002444],q:[0.003075,0.004741,0.398048,0.917231],c:{c1:3,c0:8,c3:2,c2:5},tpl:'orient_sail_middle.rdm',ci:1},
 back:{obj:'bck',p:[-0.060473,2.911057,1.609481],q:[0.005633,0.011824,0.429986,0.902641],c:{c1:3,c0:8,c3:2,c2:5},tpl:'orient_sail_back.rdm',ci:0},
 front:{obj:'frnt',p:[0.014526,1.937631,-1.614420],q:[-0.339878,-0.003908,0.008937,0.939835],c:{c1:6,c0:5,c2:2},tpl:'orient_sail_back.rdm',ci:2}};
const lerp=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t);
function matToQuat(X,Y,Z){const m=[[X[0],Y[0],Z[0]],[X[1],Y[1],Z[1]],[X[2],Y[2],Z[2]]];const tr=m[0][0]+m[1][1]+m[2][2];let q;
 if(tr>0){const s=Math.sqrt(tr+1)*2;q=[(m[2][1]-m[1][2])/s,(m[0][2]-m[2][0])/s,(m[1][0]-m[0][1])/s,s/4];}
 else if(m[0][0]>m[1][1]&&m[0][0]>m[2][2]){const s=Math.sqrt(1+m[0][0]-m[1][1]-m[2][2])*2;q=[s/4,(m[0][1]+m[1][0])/s,(m[0][2]+m[2][0])/s,(m[2][1]-m[1][2])/s];}
 else if(m[1][1]>m[2][2]){const s=Math.sqrt(1+m[1][1]-m[0][0]-m[2][2])*2;q=[(m[0][1]+m[1][0])/s,s/4,(m[1][2]+m[2][1])/s,(m[0][2]-m[2][0])/s];}
 else{const s=Math.sqrt(1+m[2][2]-m[0][0]-m[1][1])*2;q=[(m[0][2]+m[2][0])/s,(m[1][2]+m[2][1])/s,s/4,(m[1][0]-m[0][1])/s];}return q;}
const out={};
for(const [name,S] of Object.entries(SRC)){
 const o=L.readObj('obj/s_cannon_warship_sailcloth_'+S.obj+'.obj');
 const W=o.V.map(v=>L.xf(sub(qrot(S.q,v).map((x,i)=>x+S.p[i]),[0,0,0])));   // Anno world (scaled)
 const c1=W[S.c.c1-1],c0=W[S.c.c0-1],c2=W[S.c.c2-1];let c3=S.c.c3?W[S.c.c3-1]:lerp(c1,c2,0.14);
 // local frame like the Dhow sails: x along the yard (c1 -> c0), sail hangs toward -y, normal = z
 const org=lerp(c1,c0,0.5),X=norm(sub(c0,c1));let down=sub(lerp(c3,c2,0.5),org);down=sub(down,X.map(x=>x*dot(down,X)));const Y=norm(down.map(x=>-x));const Z=cross(X,Y);
 const q=matToQuat(X,Y,Z);const loc=p=>{const d=sub(p,org);return [dot(d,X),dot(d,Y),dot(d,Z)];};
 const C={c1:loc(c1),c0:loc(c0),c3:loc(c3),c2:loc(c2)};
 // template
 const b=Buffer.from(fs.readFileSync(DH+S.tpl)),u32=x=>b.readUInt32LE(x);const meta=u32(32),vfe=u32(meta+4),da=u32(vfe),dn=u32(da-8);
 const descs=[...Array(dn)].map((_,k)=>[0,1,2,3].map(j=>u32(da+k*16+j*4)));const vb=u32(meta+12),ib=u32(meta+16),n=u32(vb-8),st=u32(vb-4),ni=u32(ib-8);
 let off=0;const offs=descs.map(d=>{const x=off;off+=(d[1]===6?2:4)*d[3];return x;});const oP=offs[0],oN=offs[1],oG=offs[2],oB=offs[3],oT=offs[descs.findIndex(d=>d[0]===4)];
 const rd3=(i,o2)=>[0,1,2].map(j=>b.readFloatLE(vb+i*st+o2+j*4)),wr3=(i,o2,v)=>v.forEach((x,j)=>b.writeFloatLE(x,vb+i*st+o2+j*4));
 const UV=[...Array(n)].map((_,i)=>[b.readFloatLE(vb+i*st+oT),b.readFloatLE(vb+i*st+oT+4)]);
 // grid parameter (s along the yard c1->c0, t down) by inverse bilinear on the template UV corner quad (template corners are vertices 1,0,3,2)
 const [u1,u0,u3,u2]=[UV[1],UV[0],UV[3],UV[2]];const bil=(s,t,a1,a0,a3,a2)=>a1.map((_,k)=>(1-t)*((1-s)*a1[k]+s*a0[k])+t*((1-s)*a3[k]+s*a2[k]));
 const ST=UV.map(uv=>{let s=0.5,t=0.5;for(let it=0;it<60;it++){const f=bil(s,t,u1,u0,u3,u2),e=[uv[0]-f[0],uv[1]-f[1]];const h=1e-5,fs_=bil(s+h,t,u1,u0,u3,u2),ft=bil(s,t+h,u1,u0,u3,u2);
   const a=(fs_[0]-f[0])/h,c=(fs_[1]-f[1])/h,bb=(ft[0]-f[0])/h,d=(ft[1]-f[1])/h,det=a*d-bb*c;s+=(d*e[0]-bb*e[1])/det;t+=(-c*e[0]+a*e[1])/det;}return [s,t];});
 const maxErr=Math.max(...ST.map(([s,t],i)=>Math.hypot(...sub(bil(s,t,u1,u0,u3,u2),UV[i]))));
 // surface: bilinear patch + a little belly along the normal (free area only); the cloth simulation does the rest
 const BELLY=0.05*Math.hypot(...sub(C.c0,C.c1));
 const surf=(s,t)=>{const p=bil(s,t,C.c1,C.c0,C.c3,C.c2);p[2]-=BELLY*Math.sin(Math.PI*Math.min(1,Math.max(0,s)))*Math.sin(Math.PI*Math.min(1,Math.max(0,t)));return p;};
 const mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];const P=[];
 for(let i=0;i<n;i++){const [s,t]=ST[i],p=surf(s,t),h=1e-3;const ds=sub(surf(s+h,t),surf(s-h,t)),dt=sub(surf(s,t+h),surf(s,t-h));
  let N=norm(cross(ds,dt));const oldN=rd3(i,oN);if(i===0)var flipN=(N[2]*oldN[2]<0);if(flipN)N=N.map(x=>-x);
  // tangent/bitangent: keep the template's convention = same linear relation to (dP/ds, dP/dt) as in the template is overkill; use dP/du, dP/dv of the new surface with the template's signs
  wr3(i,oP,p);wr3(i,oN,N);P.push(p);p.forEach((x,k)=>{mn[k]=Math.min(mn[k],x);mx[k]=Math.max(mx[k],x);});}
 // tangent frame from UV derivatives per triangle, signs matched to the template (dot with the old vectors of vertex 0's first triangle)
 const I=[...Array(ni)].map((_,i)=>b.readUInt16LE(ib+i*2));const TA=P.map(()=>[0,0,0]),BA=P.map(()=>[0,0,0]);
 for(let k=0;k<ni;k+=3){const [a,c,d]=[I[k],I[k+1],I[k+2]];const e1=sub(P[c],P[a]),e2=sub(P[d],P[a]);const du1=UV[c][0]-UV[a][0],dv1=UV[c][1]-UV[a][1],du2=UV[d][0]-UV[a][0],dv2=UV[d][1]-UV[a][1],r=du1*dv2-du2*dv1;if(Math.abs(r)<1e-12)continue;
  const Tu=e1.map((v,j)=>(v*dv2-e2[j]*dv1)/r),Bv=e1.map((v,j)=>(e2[j]*du1-v*du2)/r);for(const v of [a,c,d]){TA[v]=TA[v].map((x,j)=>x+Tu[j]);BA[v]=BA[v].map((x,j)=>x+Bv[j]);}}
 // template sign: compare the template's stored G/B with its own dP/du, dP/dv
 const tb=fs.readFileSync(DH+S.tpl);const tP=[...Array(n)].map((_,i)=>[0,1,2].map(j=>tb.readFloatLE(vb+i*st+oP+j*4)));let sg=0,sb=0;
 for(let k=0;k<ni;k+=3){const [a,c,d]=[I[k],I[k+1],I[k+2]];const e1=sub(tP[c],tP[a]),e2=sub(tP[d],tP[a]);const du1=UV[c][0]-UV[a][0],dv1=UV[c][1]-UV[a][1],du2=UV[d][0]-UV[a][0],dv2=UV[d][1]-UV[a][1],r=du1*dv2-du2*dv1;if(Math.abs(r)<1e-12)continue;
  const Tu=e1.map((v,j)=>(v*dv2-e2[j]*dv1)/r),Bv=e1.map((v,j)=>(e2[j]*du1-v*du2)/r);const g=[0,1,2].map(j=>tb.readFloatLE(vb+a*st+oG+j*4)),bt=[0,1,2].map(j=>tb.readFloatLE(vb+a*st+oB+j*4));sg+=Math.sign(dot(Tu,g));sb+=Math.sign(dot(Bv,bt));}
 for(let i=0;i<n;i++){wr3(i,oG,norm(TA[i]).map(x=>x*Math.sign(sg)));wr3(i,oB,norm(BA[i]).map(x=>x*Math.sign(sb)));}
 [...mn,...mx].forEach((x,k)=>b.writeFloatLE(x,meta+28+k*4));
 fs.writeFileSync('out/baghlah_sail_'+name+'.rdm',b);
 out[name]={pos:org,q,ci:S.ci,corners:{c1,c0,c3,c2},local:C,uvInvErr:maxErr,sg,sb,flipN,normalWorld:Z};
 console.log(name,'pivot',org.map(x=>x.toFixed(3)).join(','),'q',q.map(x=>x.toFixed(4)).join(','),'yard',Math.hypot(...sub(c0,c1)).toFixed(2),'m  local c3',C.c3.map(x=>x.toFixed(2)),'c2',C.c2.map(x=>x.toFixed(2)),'uv inv err',maxErr.toExponential(1),'sgn',sg,sb,'flipN',flipN,'Z',Z.map(x=>x.toFixed(2)));
 console.log('   world corners c1',c1.map(x=>x.toFixed(2)),'c0',c0.map(x=>x.toFixed(2)),'c3',c3.map(x=>x.toFixed(2)),'c2',c2.map(x=>x.toFixed(2)));
}
fs.writeFileSync('out/sails.json',JSON.stringify(out,null,1));
