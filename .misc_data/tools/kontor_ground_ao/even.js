// pull each plank's average brightness halfway toward the deck mean, keep grain
const png=require('./png.js'),{gblur}=require('./blur.js');const s=png.decode(process.argv[2]);const W=s.w,H=s.h;const P=+(process.env.P||0.5);
const RX0=646,RX1=1678,RY0=257,RY1=1534;const L=new Float32Array(W*H),M=new Float32Array(W*H);let sum=0,n=0;
for(let y=RY0;y<=RY1;y++)for(let x=RX0;x<=RX1;x++){const i=y*W+x;L[i]=.3*s.data[i*4]+.59*s.data[i*4+1]+.11*s.data[i*4+2];M[i]=1;sum+=L[i];n++;}
const mean=sum/n;const a=gblur(L,W,H,6,45),b=gblur(M,W,H,6,45);
for(let y=RY0;y<=RY1;y++)for(let x=RX0;x<=RX1;x++){const i=y*W+x;const lf=a[i]/Math.max(b[i],1e-3);const f=Math.pow(mean/Math.max(lf,4),P);for(let c=0;c<3;c++)s.data[i*4+c]=Math.min(255,Math.round(s.data[i*4+c]*f));}
png.encode(process.argv[3],W,H,s.data);console.log('mean',mean.toFixed(1));
