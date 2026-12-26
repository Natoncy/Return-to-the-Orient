# Top-down map of the hide areas of an island -> out/<island>_areas.png. Usage: draw_areas.py colony02_l_01. Up = high z, right = high x (like the game's map image)
import sys,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from common import *
n=sys.argv[1];s,W,H,h,b=load(n);S=5;P=json.load(open(os.path.join(OUT,n+'.json')))
zz,xx=np.mgrid[0:H*S,0:W*S];Z=(H-(zz+.5)/S);X=(xx+.5)/S          # image row 0 = high z
i=lambda a,x,z:a[np.clip(np.round(z).astype(int),0,a.shape[0]-1),np.clip(np.round(x).astype(int),0,a.shape[1]-1)]
y=i(h,X*2,Z*2).astype(float);gz,gx=np.gradient(h);sh=np.clip(1+(i(gx,X*2,Z*2)*.55+i(-gz,X*2,Z*2)*.55),.45,1.35)
land=y>.05;build=i(b,X-.5,Z-.5)==8193
base=np.where(build[...,None],(236,212,155),np.where(land[...,None],(178,152,112),(74,112,128))).astype(float)
base[y<-2.5]=(52,84,102);base*=np.where(land,sh,1)[...,None]
near=np.zeros(X.shape,int)
for p in P:near+=(X-p['pos'][0])**2+(Z-p['pos'][2])**2<=p['reach']**2
u=near>0;base[u]=base[u]*.78+np.array((214,60,40))*.22
im=Image.fromarray(np.clip(base,0,255).astype('u1'));d=ImageDraw.Draw(im);f=lambda k:ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',k)
xy=lambda x,z:(x*S,(H-z)*S)
for p in P:
    (x,y0),r=xy(p['pos'][0],p['pos'][2]),p['reach']*S;d.ellipse((x-r,y0-r,x+r,y0+r),outline=(150,30,22),width=2)
e=np.zeros_like(u);e[2:-2,2:-2]=u[2:-2,2:-2]&~(u[4:,2:-2]&u[:-4,2:-2]&u[2:-2,4:]&u[2:-2,:-4]);a=np.array(im);a[e]=(255,32,16);im=Image.fromarray(a);d=ImageDraw.Draw(im)
for k,p in enumerate(P):
    x,y0=xy(p['pos'][0],p['pos'][2]);d.ellipse((x-15,y0-15,x+15,y0+15),fill=(30,30,30));d.text((x,y0),str(k+1),font=f(17),fill='white',anchor='mm')
    d.text((x,y0+26),f"r {p['reach']}",font=f(15),fill=(30,20,10),anchor='mm',stroke_width=2,stroke_fill=(245,228,185))
L=100*S;x0,y1=30,H*S-40;d.line((x0,y1,x0+L,y1),fill='white',width=5);d.text((x0+L/2,y1-18),'100 tiles',font=f(20),fill='white',anchor='mm')
im.save(os.path.join(OUT,n+'_areas.png'));print(im.size,W,H,'buildable',build.sum()//S**2,'inside',round(100*(u&build).sum()/build.sum()),'% ; areas per buildable tile inside',round(near[u&build].mean(),1),'max',near[build].max())
xs=[p['pos'][0]+t*p['reach'] for p in P for t in(-1,1)];zs=[p['pos'][2]+t*p['reach'] for p in P for t in(-1,1)];print('extent x',min(xs),max(xs),'z',min(zs),max(zs))
