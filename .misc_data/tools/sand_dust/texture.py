# 2x2 atlas of soft round dust puffs. They have no direction: the wind draws a group of them out into a cloud.
import numpy as np,subprocess,shutil,os
from PIL import Image
from common import *
R=np.random.default_rng(7);T=512
def noise(n,cu,cv):                     # periodic value noise
    g=R.random((cv,cu));y=np.arange(n)/n*cv;x=np.arange(n)/n*cu
    x0=x.astype(int);y0=y.astype(int);fx=x-x0;fy=y-y0;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
    a=g[np.ix_(y0%cv,x0%cu)];b=g[np.ix_(y0%cv,(x0+1)%cu)];c=g[np.ix_((y0+1)%cv,x0%cu)];d=g[np.ix_((y0+1)%cv,(x0+1)%cu)]
    fx=fx[None];fy=fy[:,None];return (a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy
def lookup(im,u,v):
    n=im.shape[0];return im[(v*n).astype(int)%n,(u*n).astype(int)%n]
v,u=np.mgrid[0:T,0:T]/T*2-1+1/T         # -1..1
at=np.zeros((2*T,2*T,4))
for k in range(4):
    p,q=u*.5+.5,v*.5+.5
    wu,wv=lookup(noise(T,5,5),p,q)-.5,lookup(noise(T,5,5),p,q)-.5;p,q=p+wu*.22,q+wv*.22      # bent noise looks like drifting smoke
    n=.45*lookup(noise(T,5,5),p,q)+.30*lookup(noise(T,11,11),p,q)+.17*lookup(noise(T,24,24),p,q)+.08*lookup(noise(T,60,60),p,q)
    ang=np.arctan2(v,u);r=np.hypot(u,v)*(1+.10*np.sin(ang*3+k*1.9)+.06*np.sin(ang*5+k))
    al=np.exp(-(r/.72)**2*1.5)*np.clip(.18+(n-.34)*2.6,0,1)*np.clip((1-np.hypot(u,v))/.4,0,1)
    shade=.82+.18*np.clip(.5+(n-.5)*2.2,0,1)
    oy,ox=(k//2)*T,(k%2)*T
    at[oy:oy+T,ox:ox+T,:3]=shade[...,None];at[oy:oy+T,ox:ox+T,3]=al
print('alpha max',at[...,3].max().round(2),'mean',at[...,3].mean().round(3))
im=(np.clip(at,0,1)*255+.5).astype('uint8');src=os.path.join(OUT,'sand_dust.png');Image.fromarray(im,'RGBA').save(src)
d=os.path.join(MOD,FX);os.makedirs(d,exist_ok=True)
tc=os.environ['TEXCONV']
for i in range(3):
    s=2*T>>i
    p=os.path.join(OUT,f'sand_dust_{i}.png');shutil.copy(src,p)
    subprocess.run([tc,'-nologo','-y','-sepalpha','-f','BC3_UNORM','-m','0','-w',str(s),'-h',str(s),'-o',d,p],check=True,stdout=subprocess.DEVNULL);os.remove(p)
print(sorted(os.listdir(d))[:6])
