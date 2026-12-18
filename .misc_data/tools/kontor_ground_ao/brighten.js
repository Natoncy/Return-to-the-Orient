// scale the plank floor (inside the plank rect) per channel; sand.js runs afterwards
const png=require('./png.js');const s=png.decode(process.argv[2]);const W=s.w;const G=(process.env.G||'2.40,2.38,2.0').split(',').map(Number);
const RX0=646,RX1=1678,RY0=257,RY1=1534;
for(let y=RY0;y<=RY1;y++)for(let x=RX0;x<=RX1;x++){const i=(y*W+x)*4;for(let c=0;c<3;c++)s.data[i+c]=Math.min(255,Math.round(s.data[i+c]*G[c]));}
png.encode(process.argv[3],W,s.h,s.data);
let m=[0,0,0],n=0;for(let y=600;y<1200;y++)for(let x=800;x<1500;x++){const i=(y*W+x)*4;for(let c=0;c<3;c++)m[c]+=s.data[i+c];n++;}console.log('plank mean',m.map(v=>(v/n).toFixed(0)).join(','));
