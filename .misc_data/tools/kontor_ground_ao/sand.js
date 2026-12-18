// Replace grass + mud around/on the kontor deck with sand. Input: new_diff_0.png (AO rebake), vanilla norm, beach_05.
const png=require('./png.js'),{gblur}=require('./blur.js');
const D=png.decode(process.env.DIFF||'new_diff_0.png'),N=png.decode('kontor_03_ground_plane_norm_0.png'),S=png.decode('sand/colony02_beach_05_diff_0.png');
const W=D.w,H=D.h;const RX0=646,RX1=1678,RY0=257,RY1=1534; // plank rectangle
// sand colour: recolour beach_05 to target mean
const T=(process.env.SAND||'173,144,102').split(',').map(Number);let m=[0,0,0];for(let i=0;i<S.w*S.h;i++)for(let c=0;c<3;c++)m[c]+=S.data[i*4+c];m=m.map(v=>v/S.w/S.h);const g=T.map((t,c)=>t/m[c]);
const sand=(x,y)=>{const i=((y%S.h)*S.w+(x%S.w))*4;return [S.data[i]*g[0],S.data[i+1]*g[1],S.data[i+2]*g[2]];};
// value noise fbm
let seed=7;const rnd=()=>{seed=(seed*1103515245+12345)&0x7fffffff;return seed/0x7fffffff;};
function vnoise(cell){const gw=Math.ceil(W/cell)+2,gh=Math.ceil(H/cell)+2;const v=new Float32Array(gw*gh).map(()=>rnd());return (x,y)=>{const fx=x/cell,fy=y/cell,ix=Math.floor(fx),iy=Math.floor(fy),tx=fx-ix,ty=fy-iy;const sx=tx*tx*(3-2*tx),sy=ty*ty*(3-2*ty);const a=v[iy*gw+ix],b=v[iy*gw+ix+1],c=v[(iy+1)*gw+ix],d=v[(iy+1)*gw+ix+1];return a+(b-a)*sx+(c-a)*sy+(a-b-c+d)*sx*sy;};}
const n1=vnoise(90),n2=vnoise(36),n3=vnoise(12);const fbm=(x,y)=>(n1(x,y)*0.55+n2(x,y)*0.3+n3(x,y)*0.15);
const sm=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t);};
// grass / debris mask inside the plank rect: anything clearly brighter or greener than wood
const V=png.decode('kontor_03_ground_plane_diff_0.png');const EDGE=+(process.env.EDGE||170);
const gm=new Float32Array(W*H);
for(let y=RY0;y<=RY1;y++)for(let x=RX0;x<=RX1;x++){const e=Math.min(x-RX0,RX1-x,y-RY0,RY1-y);if(e>EDGE)continue;const i=(y*W+x)*4;const r=V.data[i],gg=V.data[i+1],b=V.data[i+2];const L=.3*r+.59*gg+.11*b;if(gg>r+2||L>78||(gg>=r&&L>40))gm[y*W+x]=1;}
const gmb=gblur(gm,W,H,5,5);
const out=Buffer.from(D.data),no=Buffer.from(N.data);
// sand luminance for normal perturbation
const sl=(x,y)=>{const s=sand(x,y);return .3*s[0]+.59*s[1]+.11*s[2];};
let changed=0;
for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x,p=i*4;
 const dx=Math.max(RX0-x,0,x-RX1),dy=Math.max(RY0-y,0,y-RY1);const d=Math.hypot(dx,dy);const inside=d===0;
 let w=0,alpha=D.data[p+3]/255;
 if(inside){w=Math.min(1,gmb[i]*2.2);}
 else{w=1;const f=fbm(x,y);const AMP=+(process.env.AMP||1.35),FALL=+(process.env.FALL||75),CUT=+(process.env.CUT||260);let a=AMP*Math.exp(-d/FALL)+(f-0.5)*1.1;a=sm(0.15,0.75,a)*sm(CUT,CUT*0.65,d);
  // also fade toward texture border
  const bd=Math.min(x,y,W-1-x,H-1-y);a*=sm(0,40,bd);alpha=a;}
 if(w<=0&&inside)continue;
 const s=sand(x,y);const shade=0.9+0.2*fbm(W-1-x,H-1-y);
 for(let c=0;c<3;c++)out[p+c]=Math.max(0,Math.min(255,Math.round(D.data[p+c]*(1-w)+s[c]*shade*w)));
 out[p+3]=Math.round(alpha*255);
 // normal: flat + slight sand bump
 const gx=(sl(x+1,y)-sl(x-1,y))*0.6,gy=(sl(x,y+1)-sl(x,y-1))*0.6;
 const sn=[126-gx,126-gy,0,8];for(let c=0;c<4;c++)no[p+c]=Math.max(0,Math.min(255,Math.round(N.data[p+c]*(1-w)+sn[c]*w)));
 changed++;}
console.log('changed px',changed);
png.encode('sand_diff_0.png',W,H,out);png.encode('sand_norm_0.png',W,H,no);
