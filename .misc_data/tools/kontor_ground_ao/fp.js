const load=require('./gl.js'),png=require('./png.js'),fs=require('fs');
function rotY(v,q){const th=2*Math.atan2(q[1],q[3]);const c=Math.cos(th),s=Math.sin(th);return [v[0]*c+v[2]*s,v[1],-v[0]*s+v[2]*c];}
// chain: list of {p,q,s} applied innermost first
function xf(v,chain){for(const t of chain){v=[v[0]*t.s,v[1]*t.s,v[2]*t.s];v=rotY(v,t.q);v=[v[0]+t.p[0],v[1]+t.p[1],v[2]+t.p[2]];}return v;}
const W=+process.env.W||576,H=Math.round(W*1792/2304);
function toPix(X,Z){const lx=(X-2.635022)/1.3,lz=Z/1.3;const u=(lx+3.592)/6.985,v=(2.707-lz)/5.414;return [u*W,v*H];}
function raster(mask,tri){const [a,b,c]=tri;const minx=Math.max(0,Math.floor(Math.min(a[0],b[0],c[0]))),maxx=Math.min(W-1,Math.ceil(Math.max(a[0],b[0],c[0])));const miny=Math.max(0,Math.floor(Math.min(a[1],b[1],c[1]))),maxy=Math.min(H-1,Math.ceil(Math.max(a[1],b[1],c[1])));
 const d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);if(Math.abs(d)<1e-9)return;
 for(let y=miny;y<=maxy;y++)for(let x=minx;x<=maxx;x++){const px=x+.5,py=y+.5;const l1=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(py-c[1]))/d,l2=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(py-c[1]))/d,l3=1-l1-l2;if(l1>=0&&l2>=0&&l3>=0)mask[y*W+x]=1;}}
function render(parts,ymax){const m=new Uint8Array(W*H);for(const pt of parts){const {prims}=load(pt.f);for(const p of prims){const P=p.P.map(v=>xf(v,pt.chain));for(let i=0;i<p.I.length;i+=3){const t=[P[p.I[i]],P[p.I[i+1]],P[p.I[i+2]]];if(ymax!=null&&Math.min(t[0][1],t[1][1],t[2][1])<ymax)continue;raster(m,t.map(v=>toPix(v[0],v[2])));}}}return m;}
const I={p:[0,0,0],q:[0,0,0,1],s:1};
const KQ={p:[2.537889,0,-0.281027],q:[0,-0.707107,0,0.707107],s:1};
const NEW=[{f:'s_oriental_warehouse_lod0/out.gltf',chain:[{p:[0.12,0,0],q:[0,0,0,1],s:1.05},KQ]},
 {f:'s_oriental_warehouse_goods_lod0/out.gltf',chain:[{p:[0.125069,0,0],q:[0,0,0,1],s:1.05},KQ]},
 {f:'box_orient_warehouse_no_anim_lod0/out.gltf',chain:[{p:[-1.485638,0.223049,-1.223539],q:[0,0.692427,0,0.721399],s:1},KQ]}];
const OLD=[{f:'kontor_03_lod0/out.gltf',chain:[{p:[2.537807,0,0],q:[0,-1,0,0],s:1.3}]}];
module.exports={render,NEW,OLD,W,H,toPix};
if(require.main===module){const ymax=process.argv[3]!=null?+process.argv[3]:null;const mn=render(NEW,ymax),mo=render(OLD,ymax);
 const src=png.decode('kontor_03_ground_plane_diff_2.png');const out=Buffer.alloc(W*H*4);
 for(let i=0;i<W*H;i++){let r=src.data[i*4],g=src.data[i*4+1],b=src.data[i*4+2];const a=src.data[i*4+3]/255;r=r*a+255*(1-a);g=g*a+255*(1-a);b=b*a+255*(1-a);
  // boost to see darkness
  r=Math.min(255,r*2.5);g=Math.min(255,g*2.5);b=Math.min(255,b*2.5);
  if(mo[i]){r=r*.5+255*.5;}if(mn[i]){b=b*.5+255*.5;g=g*.7+255*.3;}
  out[i*4]=r;out[i*4+1]=g;out[i*4+2]=b;out[i*4+3]=255;}
 png.encode(process.argv[4]||'overlay.png',W,H,out);console.log('ok',W,H);}
