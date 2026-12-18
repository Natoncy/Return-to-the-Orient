// separable gaussian via 3 box passes, with optional weight (normalized)
function box1(src,dst,W,H,r,horiz){const n=horiz?W:H,m=horiz?H:W;for(let j=0;j<m;j++){let acc=0;const idx=i=>horiz?j*W+i:i*W+j;const win=2*r+1;
 for(let i=-r-1;i<r;i++){acc+=src[idx(Math.min(n-1,Math.max(0,i)))];}
 for(let i=0;i<n;i++){acc+=src[idx(Math.min(n-1,i+r))]-src[idx(Math.min(n-1,Math.max(0,i-r-1)))];dst[idx(i)]=acc/win;}}}
function gblur(a,W,H,sx,sy){sy=sy==null?sx:sy;let A=Float32Array.from(a),B=new Float32Array(W*H);const rx=Math.max(0,Math.round(Math.sqrt(12*sx*sx/3+1)/2-0.5)),ry=Math.max(0,Math.round(Math.sqrt(12*sy*sy/3+1)/2-0.5));
 for(let p=0;p<3;p++){if(rx){box1(A,B,W,H,rx,true);[A,B]=[B,A];}if(ry){box1(A,B,W,H,ry,false);[A,B]=[B,A];}}return A;}
function wblur(v,w,W,H,sx,sy){const vw=new Float32Array(W*H);for(let i=0;i<W*H;i++)vw[i]=v[i]*w[i];const a=gblur(vw,W,H,sx,sy),b=gblur(w,W,H,sx,sy);const o=new Float32Array(W*H);for(let i=0;i<W*H;i++)o[i]=b[i]>1e-4?a[i]/b[i]:0;return {v:o,w:b};}
module.exports={gblur,wblur};
