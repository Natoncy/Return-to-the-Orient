// 1404 s_cannon_warship_lod2 -> Anno 1800 hull glTF (3 primitives: deck/cutout, outer hull/water, rig) with extra gun barrels
const L=require(__dirname+'/lib.js');const {fs,sub,cross,dot,norm}=L;
const o=L.readObj('obj/s_cannon_warship_lod2.obj');
let tris=L.annoTris(o);
// components
const key=v=>v.map(x=>x.toFixed(3)).join(',');const id=new Map();const pidOf=v=>{const k=key(v);if(!id.has(k))id.set(k,id.size);return id.get(k)};
tris.forEach(t=>t.p=t.v.map(pidOf));const par=[...Array(id.size).keys()];const find=x=>{while(par[x]!==x){par[x]=par[par[x]];x=par[x];}return x;};
for(const t of tris){par[find(t.p[0])]=find(t.p[1]);par[find(t.p[0])]=find(t.p[2]);}
const comps=new Map();for(const t of tris){const r=find(t.p[0]);if(!comps.has(r))comps.set(r,[]);comps.get(r).push(t);t.c=r;}
const box=ts=>{const P=ts.flatMap(t=>t.v);return{mn:[0,1,2].map(i=>Math.min(...P.map(p=>p[i]))),mx:[0,1,2].map(i=>Math.max(...P.map(p=>p[i])))}};
const C=[...comps.values()].map(ts=>({ts,g:ts[0].g,...box(ts)}));
const mainHull=C.filter(c=>c.g==='hull').sort((a,b)=>b.ts.length-a.ts.length)[0];
// material: 0 cutout (deck, inside, superstructure), 1 water (outer skin, keel, rudder, ribs), 2 rig
for(const c of C)for(const t of c.ts){
  if(c.g!=='hull'){t.m=2;continue;}
  const cen=[0,1,2].map(i=>(t.v[0][i]+t.v[1][i]+t.v[2][i])/3);const n=norm(t.n.reduce((a,b)=>a.map((x,i)=>x+b[i]),[0,0,0]));
  if(c===mainHull){const out=n[2]*Math.sign(cen[2]||1);t.m=(n[1]>0.6||(out<-0.05&&n[1]>-0.5))?0:1;}
  else t.m=(c.mn[1]<0.3)?1:0;
}
// deck gun template: barrel + carriage on the +z side nearest x=-0.4
const gunParts=C.filter(c=>c.g==='hull'&&(c.ts.length===46||c.ts.length===14)&&c.mn[2]>0.2&&c.mx[0]<-0.2&&c.mn[0]>-0.6);
if(gunParts.length!==2)throw new Error('gun template parts: '+gunParts.length);
const barrel=gunParts.find(c=>c.ts.length===46),carr=gunParts.find(c=>c.ts.length===14);
console.log('barrel',barrel.mn.map(x=>x.toFixed(3)),barrel.mx.map(x=>x.toFixed(3)),'carriage',carr.mn.map(x=>x.toFixed(3)),carr.mx.map(x=>x.toFixed(3)));
// outermost hull z at (x,y) on the +z side (ray along -z from far out)
function hullZ(x,y){let best=null;for(const t of tris){if(t.g!=='hull')continue;const [a,b,c]=t.v;const den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);if(Math.abs(den)<1e-12)continue;
  const w0=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den,w1=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;const z=w0*a[2]+w1*b[2]+w2*c[2];if(best===null||z>best)best=z;}return best;}
// extra guns: [x, y of barrel axis, with carriage?]; mirrored to both sides. Barrel muzzle ends OUT metres outside the hull skin.
const bc=[(barrel.mn[0]+barrel.mx[0])/2,(barrel.mn[1]+barrel.mx[1])/2,barrel.mx[2]];
const EXTRA=JSON.parse(process.env.GUNS||'[[1.15,0.96,1,0.8,0.12],[1.58,0.96,1,0.8,0.12],[-1.45,1.45,0],[-1.95,1.5,0]]'),OUT0=+(process.env.OUT||0.3);
const muzzles=[];
const added=[];
for(const [gx,gy,withCarr,yProbe,out] of EXTRA){const hz=hullZ(gx,yProbe??gy);const OUT=out??OUT0;if(hz===null){console.log('no hull at',gx,gy);continue;}
  const d=[gx-bc[0],gy-bc[1],hz+OUT-bc[2]];
  for(const side of [1,-1]){const src=withCarr?[...barrel.ts,...carr.ts]:barrel.ts;
    for(const t of src){const mv=v=>[v[0]+d[0],v[1]+d[1],(v[2]+d[2])*side],mn=n=>[n[0],n[1],n[2]*side];
      const nt={g:'hull',v:t.v.map(mv),n:t.n.map(mn),uv:t.uv,m:0};if(side<0){nt.v=[nt.v[0],nt.v[2],nt.v[1]];nt.n=[nt.n[0],nt.n[2],nt.n[1]];nt.uv=[nt.uv[0],nt.uv[2],nt.uv[1]];}added.push(nt);}
    muzzles.push({side,p:[gx,gy,(hz+OUT)*side],extra:true});}
  console.log('extra gun x',gx,'y',gy,'hull z',hz.toFixed(3));}
// built-in deck guns: muzzle = barrel component outer end
for(const c of C)if(c.g==='hull'&&c.ts.length===46&&c.mx[0]-c.mn[0]<0.4){const side=c.mn[2]>0?1:-1;muzzles.push({side,p:[(c.mn[0]+c.mx[0])/2,(c.mn[1]+c.mx[1])/2,side>0?c.mx[2]:c.mn[2]]});}
tris=tris.concat(added);
// winding: make geometric normal agree with the vertex normals, then flip to the rdm convention (decided by FLIP)
let fl=0;for(const t of tris){const gn=cross(sub(t.v[1],t.v[0]),sub(t.v[2],t.v[0]));const s=t.n.reduce((a,n)=>a+dot(gn,n),0);if(s<0){fl++;[t.v[1],t.v[2]]=[t.v[2],t.v[1]];[t.n[1],t.n[2]]=[t.n[2],t.n[1]];[t.uv[1],t.uv[2]]=[t.uv[2],t.uv[1]];}}
console.log('flipped to match normals:',fl,'of',tris.length,'| per material',[0,1,2].map(m=>tris.filter(t=>t.m===m).length));
fs.writeFileSync('hull_tris.json',JSON.stringify({tris:tris.map(t=>({v:t.v,n:t.n,uv:t.uv,m:t.m,c:t.c??-1})),muzzles}));
