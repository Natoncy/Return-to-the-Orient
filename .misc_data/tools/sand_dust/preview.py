# Picture of the dust as the game's shader moves it. Usage: preview.py <island> <wind angle in degrees> <second> [x z size] -> out/<island>_wind<angle>_<second>.png. Up = high z
import sys,json,struct,re
from PIL import Image
from common import *
def read(f):
    raw=open(f,'rb').read();r={};i=0
    while (j:=raw.find(b'CDATA[',i))>=0:
        l=struct.unpack('<i',raw[j+6:j+10])[0];r[raw[raw.rfind(b'<',0,j)+1:j-1].decode()]=raw[j+10:j+10+l];i=j+10+l
    hd=raw[:raw.find(b'CDATA[')].decode();v=lambda t:np.array([float(x) for x in re.search(f'<{t}><x>([^<]+)</>\r\n<y>([^<]+)</>\r\n<z>([^<]+)',hd).groups()]);f=lambda t:float(re.search(f'<{t}>([^<]+)',hd)[1])
    F=int(f('FrameCount'));st=np.frombuffer(r['P_Starts'],'<u2').astype(int);en=np.frombuffer(r['P_Ends'],'<u2').astype(int);n=(en-st)%F+1
    return dict(F=F,ms=f('FrameTime'),st=st,n=n,e=np.cumsum(n)-n,mat=np.frombuffer(r['P_Materials'],'u1').astype(int),pos=np.frombuffer(r['T_Positions'],'<i2').reshape(-1,3)/32767*v('Extents')+v('Center'),
        size=np.frombuffer(r['T_Scales'],'u1').reshape(-1,3)/255*f('MaxScale'),col=np.frombuffer(r['T_Colors'],'u1').reshape(-1,4)/255)
def main(n,deg,sec,x0=0,z0=0,size=None,S=5):
    s,W,H,h,b=load(n);size=size or W;tex=np.asarray(Image.open(os.path.join(OUT,'sand_dust.png')),float)/255;N=int(size*S);w=np.array([np.cos(np.radians(deg)),np.sin(np.radians(deg))])
    zz,xx=np.mgrid[0:N,0:N];X=x0+(xx+.5)/S;Z=z0+(zz+.5)/S;y=h[np.clip(np.round(Z*2).astype(int),0,2*H),np.clip(np.round(X*2).astype(int),0,2*W)]
    lin=lambda c:(np.array(c)/255.)**2.2;gz,gx=np.gradient(y);im=np.where(y[...,None]>.05,lin((249,226,162)),lin((70,110,120)))*np.clip(1+(gx-gz)*2,.4,1.2)[...,None]
    for c in json.load(open(os.path.join(OUT,n+'.json'))):
        r=read(os.path.join(MOD,FX,c['file']+'.rdp'));fr=(sec*1000/r['ms'])%r['F']
        for i in range(len(r['st'])):
            a=(fr-r['st'][i])%r['F'];m=r['n'][i]
            if a>=m-1:continue
            k=r['e'][i]+int(a);f=a%1;al=r['col'][k,3]*(1-f)+r['col'][k+1,3]*f
            if al<.02:continue
            sz=r['size'][k,0];d=drift(a/m,m*r['ms']/1000);px=(r['pos'][k,0]+c['pos'][0]+d*w[0]-x0-sz/2)*S;pz=(r['pos'][k,2]+c['pos'][2]+d*w[1]-z0-sz/2)*S;l=int(sz*S)
            a0,b0=int(px),int(pz)
            i0,i1,j0,j1=max(a0,0),min(a0+l,N),max(b0,0),min(b0+l,N)
            if i0>=i1 or j0>=j1:continue
            u=(np.arange(l)+.5)/l*512;t=tex[np.ix_((r['mat'][i]//2*512+511-u).astype(int).clip(0,1023),(r['mat'][i]%2*512+u).astype(int))][j0-b0:j1-b0,i0-a0:i1-a0]
            q=t[...,3:]*al;im[j0:j1,i0:i1]=im[j0:j1,i0:i1]*(1-q)+r['col'][k,2::-1]*t[...,:3]**2.2*1.35*q
    o=os.path.join(OUT,f'{n}_wind{int(deg)}_{int(sec)}.png');Image.fromarray((np.clip(im[::-1],0,1)**(1/2.2)*255).astype('u1')).save(o);return o
if __name__=='__main__':a=sys.argv;print(main(a[1],float(a[2]),float(a[3]),*[float(x) for x in a[4:7]]))
