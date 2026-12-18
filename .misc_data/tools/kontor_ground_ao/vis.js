const png=require('./png.js');const s=png.decode(process.argv[2]);const W=s.w,H=s.h,k=+process.argv[4]||4;const w=W/k|0,h=H/k|0;const o=Buffer.alloc(w*h*4);
const mode=process.argv[5]||'stretch';
for(let y=0;y<h;y++)for(let x=0;x<w;x++){let r=0,g=0,b=0,a=0;for(let dy=0;dy<k;dy++)for(let dx=0;dx<k;dx++){const i=((y*k+dy)*W+x*k+dx)*4;r+=s.data[i];g+=s.data[i+1];b+=s.data[i+2];a+=s.data[i+3];}const n=k*k;r/=n;g/=n;b/=n;a/=n;const j=(y*w+x)*4;
 if(mode=='alpha'){o[j]=o[j+1]=o[j+2]=a;}else{const f=v=>255*Math.pow(v/255,0.45);o[j]=f(r);o[j+1]=f(g);o[j+2]=f(b);}o[j+3]=255;}
png.encode(process.argv[3],w,h,o);
