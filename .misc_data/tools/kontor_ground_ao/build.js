process.env.W='2304';
const png=require('./png.js'),fs=require('fs'),{gblur}=require('./blur.js');const FP=require('./fp.js');
const s=png.decode('kontor_03_ground_plane_diff_0.png');const W=s.w,H=s.h;if(FP.W!==W||FP.H!==H)throw 'size';
const S=new Float32Array(fs.readFileSync('S.bin').buffer.slice(0)),deck=new Float32Array(fs.readFileSync('deck.bin').buffer.slice(0));
const R=48;const lum=i=>.3*s.data[i*4]+.59*s.data[i*4+1]+.11*s.data[i*4+2];
// seams
let det=[730,751,773,795,816,837,859,881,902,923,945,966,988,1009,1031,1053,1074,1096,1138,1160,1180,1202,1223,1245,1265,1286,1329,1351,1371,1413,1434,1455,1477,1497,1518,1538,1559,1580];
let seams=[];for(let k=0;k<det.length;k++){seams.push(det[k]);if(k+1<det.length&&det[k+1]-det[k]>32){const n=Math.round((det[k+1]-det[k])/21.3);for(let j=1;j<n;j++)seams.push(Math.round(det[k]+j*(det[k+1]-det[k])/n));}}
while(seams[0]-21.3>=630)seams.unshift(Math.round(seams[0]-21.3));while(seams[seams.length-1]+21.3<=1700)seams.push(Math.round(seams[seams.length-1]+21.3));
console.log('seams',seams.length,seams[0],seams[seams.length-1]);
// plank stats in y 350..1450
const planks=[];for(let k=0;k+1<seams.length;k++){const a=seams[k],b=seams[k+1];let sm=0,n=0,gr=0;for(let y=350;y<1450;y+=2)for(let x=a+2;x<b-2;x++){const i=y*W+x;if(!deck[i]){n++;gr++;continue;}sm+=S[i];n++;const r=s.data[i*4],g=s.data[i*4+1];if(g>r+4)gr++;}planks.push({a,b,S:sm/n,bad:gr/n});}
const src=planks.filter(p=>p.S>=30&&p.bad<0.01);console.log('sources',src.map(p=>p.a+':'+p.S.toFixed(0)+'/'+p.bad.toFixed(3)).join(' '));
// rng
let seed=12345;const rnd=()=>{seed=(seed*1103515245+12345)&0x7fffffff;return seed/0x7fffffff;};
const assign=[];let last=-1;for(let k=0;k<planks.length;k++){let j;do{j=Math.floor(rnd()*src.length);}while(j===last&&src.length>1);last=j;assign.push({p:src[j],dy:Math.round((rnd()*2-1)*140)});}
// footprint AO
const M=FP.render(FP.NEW,null);const Mf=new Float32Array(W*H);for(let i=0;i<W*H;i++)Mf[i]=M[i];
const pxm=W/(6.985*1.3);const sig=+(process.env.SIG||0.4)*pxm,K=+(process.env.K||2.7);
const D=gblur(Mf,W,H,sig,sig);
const out=Buffer.from(s.data);const fnew=new Float32Array(W*H);
const smooth=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t);};
for(let y=0;y<H;y++){for(let x=0;x<W;x++){const i=y*W+x;const f=Math.pow(Math.max(0,1-D[i]),K);fnew[i]=f;let rgb=[s.data[i*4],s.data[i*4+1],s.data[i*4+2]];
 if(deck[i]||(x>=650&&x<=1680&&y>=255&&y<=1545&&s.data[i*4+3]>250)){
  const fo=S[i]/R;const w=smooth(0.45,0.8,fo);const gain=Math.min(2.2,Math.max(1,R/Math.max(S[i],1)));
  // synth
  let k=0;while(k+1<seams.length&&seams[k+1]<=x)k++;let syn=rgb;
  if(k<planks.length&&x>=seams[0]){const P=planks[k],A=assign[k];const t=(x-P.a)/(P.b-P.a);const sx=Math.min(A.p.b-1,Math.max(A.p.a,Math.round(A.p.a+t*(A.p.b-A.p.a))));let sy=y+A.dy;const Y0=430,Y1=1400;if(sy<Y0)sy=2*Y0-sy;if(sy>Y1)sy=2*Y1-sy;sy=Math.min(Y1,Math.max(Y0,sy));const j=sy*W+sx;const g2=R/Math.max(S[j],8);syn=[s.data[j*4]*g2,s.data[j*4+1]*g2,s.data[j*4+2]*g2];}
  rgb=rgb.map((v,c)=>w*v*gain+(1-w)*syn[c]);}
 for(let c=0;c<3;c++)out[i*4+c]=Math.max(0,Math.min(255,Math.round(rgb[c]*f)));}}
png.encode(process.env.OUT||'new_diff_0.png',W,H,out);
const fv=Buffer.alloc(W*H*4);for(let i=0;i<W*H;i++){fv[i*4]=fv[i*4+1]=fv[i*4+2]=fnew[i]*255;fv[i*4+3]=255;}png.encode('fnew.png',W,H,fv);
