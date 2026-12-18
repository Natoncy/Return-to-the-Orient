// close alpha holes inside the plank rect: take colour from the same plank column 24 px away
const png=require('./png.js');const s=png.decode(process.argv[2]);const W=s.w;const RX0=646,RX1=1678,RY0=257,RY1=1534;let n=0;
for(let y=RY0+20;y<=RY1-20;y++)for(let x=RX0+20;x<=RX1-20;x++){const i=(y*W+x)*4;if(s.data[i+3]>=250)continue;const sy=y>900?y-24:y+24;const j=(sy*W+x)*4;for(let c=0;c<3;c++)s.data[i+c]=s.data[j+c];s.data[i+3]=255;n++;}
png.encode(process.argv[2],W,s.h,s.data);console.log('holes fixed',n);
