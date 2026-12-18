const png=require('./png.js');const [f,o,x0,y0,w,h,k]=process.argv.slice(2);const s=png.decode(f);const K=+k||1;const W=s.w;const ow=(+w/K)|0,oh=(+h/K)|0;const b=Buffer.alloc(ow*oh*4);
for(let y=0;y<oh;y++)for(let x=0;x<ow;x++){let a=[0,0,0];for(let dy=0;dy<K;dy++)for(let dx=0;dx<K;dx++){const i=((+y0+y*K+dy)*W+(+x0+x*K+dx))*4;for(let c=0;c<3;c++)a[c]+=s.data[i+c];}const j=(y*ow+x)*4;for(let c=0;c<3;c++)b[j+c]=255*Math.pow(a[c]/K/K/255,0.45);b[j+3]=255;}
png.encode(o,ow,oh,b);
