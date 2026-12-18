const load=require('./gl.js'),png=require('./png.js'),{gblur}=require('./blur.js');const {prims}=load('s_oriental_warehouse_lod0/out.gltf');
const W=1024,H=1024;const M=new Float32Array(W*H);
function tri(t){const [a,b,c]=t;const d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);if(Math.abs(d)<1e-9)return;for(let y=Math.max(0,Math.floor(Math.min(a[1],b[1],c[1]))-1);y<=Math.min(H-1,Math.ceil(Math.max(a[1],b[1],c[1]))+1);y++)for(let x=Math.max(0,Math.floor(Math.min(a[0],b[0],c[0]))-1);x<=Math.min(W-1,Math.ceil(Math.max(a[0],b[0],c[0]))+1);x++){const px=x+.5,py=y+.5;const l1=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(py-c[1]))/d,l2=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(py-c[1]))/d,l3=1-l1-l2;const e=-0.01;if(l1>=e&&l2>=e&&l3>=e)M[y*W+x]=1;}}
for(const p of prims)for(let i=0;i<p.I.length;i+=3){const ids=[p.I[i],p.I[i+1],p.I[i+2]];const P=ids.map(j=>p.P[j]);const u=[P[1][0]-P[0][0],P[1][1]-P[0][1],P[1][2]-P[0][2]],v=[P[2][0]-P[0][0],P[2][1]-P[0][1],P[2][2]-P[0][2]];const n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const L=Math.hypot(...n);if(L<1e-6||n[1]/L<0.95)continue;
 const y=(P[0][1]+P[1][1]+P[2][1])/3;if(Math.abs(y-1.08)>0.006||Math.max(P[0][0],P[1][0],P[2][0])>-0.5)continue;tri(ids.map(j=>[p.UV[j][0]*W,p.UV[j][1]*H]));}
let cnt=0,bb=[W,0,H,0];for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(M[y*W+x]){cnt++;bb=[Math.min(bb[0],x),Math.max(bb[1],x),Math.min(bb[2],y),Math.max(bb[3],y)];}console.log('mask px',cnt,'bbox',bb);
// soft mask (feather 2px)
const Ms=gblur(M,W,H,1.5,1.5);
const GAIN=+(process.env.GAIN||0);
for(const t of ['01','02','03']){const T=png.decode('wh/s_oriental_warehouse_'+t+'_diff_0.png');const lum=i=>.3*T.data[i*4]+.59*T.data[i*4+1]+.11*T.data[i*4+2];
 // reference: right-wing planks (uv .901-.997 x .083-.314)
 let rs=0,rn=0;for(let y=Math.round(.09*H);y<Math.round(.31*H);y++)for(let x=Math.round(.905*W);x<Math.round(.995*W);x++){rs+=lum(y*W+x);rn++;}const ref=rs/rn;
 let ms=0,mn=0;const Lm=new Float32Array(W*H);for(let i=0;i<W*H;i++)if(M[i]){Lm[i]=lum(i);ms+=Lm[i];mn++;}
 // low-frequency brightness of the deck (masked blur)
 const num=gblur(Lm,W,H,25,25),den=gblur(M,W,H,25,25);
 const out=Buffer.from(T.data);let after=0;
 for(let i=0;i<W*H;i++){if(Ms[i]<=0.001)continue;const lf=num[i]/Math.max(den[i],1e-3);const g=Math.min(2.2,Math.max(1,ref/Math.max(lf,4)))*(1+GAIN);const w=Math.min(1,Ms[i]*1.0);
  for(let c=0;c<3;c++){const v=T.data[i*4+c];out[i*4+c]=Math.min(255,Math.round(v*(1-w)+Math.min(255,v*g)*w));}if(M[i])after+=.3*out[i*4]+.59*out[i*4+1]+.11*out[i*4+2];}
 console.log(t,'ref',ref.toFixed(1),'deck before',(ms/mn).toFixed(1),'after',(after/mn).toFixed(1));
 png.encode('wh/new_'+t+'_diff_0.png',W,H,out);}
