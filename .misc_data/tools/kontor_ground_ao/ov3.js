process.env.W='2304';const FP=require('./fp.js'),png=require('./png.js');const W=2304,H=1792;const M=FP.render(FP.NEW,null);
const f=png.decode('fnew.png'),n=png.decode(process.argv[2]||'new_diff_0.png');const k=4,w=W/k,h=H/k;const o=Buffer.alloc(w*h*4);
for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*k*W+x*k);const j=(y*w+x)*4;const edge=M[i]&&(!M[i+k]||!M[i-k]||!M[i+k*W]||!M[i-k*W]);const g=v=>255*Math.pow(v/255,0.45);
 o[j]=edge?255:g(n.data[i*4]);o[j+1]=edge?40:g(n.data[i*4+1]);o[j+2]=edge?40:g(n.data[i*4+2]);o[j+3]=255;}
png.encode(process.argv[3]||'ov3.png',w,h,o);
