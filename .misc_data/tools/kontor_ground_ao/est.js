const png=require('./png.js'),{gblur,wblur}=require('./blur.js'),fs=require('fs');
const s=png.decode('kontor_03_ground_plane_diff_0.png');const W=s.w,H=s.h;
const L=new Float32Array(W*H),deck=new Float32Array(W*H);
for(let i=0;i<W*H;i++){const r=s.data[i*4],g=s.data[i*4+1],b=s.data[i*4+2];L[i]=.3*r+.59*g+.11*b;deck[i]=(s.data[i*4+3]>250&&L[i]<110)?1:0;}
// deck rectangle approx level0: x 650..1680, y 255..1540 ; restrict
for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(x<650||x>1680||y<255||y>1545)deck[y*W+x]=0;
const S=wblur(L,deck,W,H,30,30).v;
// reference: plank brightness in border ring
let vals=[];for(let y=0;y<H;y+=4)for(let x=0;x<W;x+=4){const i=y*W+x;if(!deck[i])continue;const ring=(x<720||x>1610||y<300||y>1500);if(ring)vals.push(S[i]);}
vals.sort((a,b)=>a-b);console.log('ring n',vals.length,'p10',vals[vals.length*.1|0].toFixed(1),'p50',vals[vals.length*.5|0].toFixed(1),'p90',vals[vals.length*.9|0].toFixed(1));
// print S grid
for(let y=260;y<1560;y+=80){let row='';for(let x=660;x<1690;x+=60)row+=String(Math.round(S[y*W+x])).padStart(4);console.log(String(y).padStart(5),row);}
fs.writeFileSync('S.bin',Buffer.from(S.buffer));fs.writeFileSync('deck.bin',Buffer.from(deck.buffer));
