# Dust effect for one island: one .rdp/.cfg/.ifo per patch (about SPOT tiles of ground). The puffs stand still, the game's wind moves them.
import sys,json,struct
from PIL import Image
from common import *
AREA_PER_WISP=140     # tiles of usable ground per streak that is visible at the same time
PUFFS,GAP=10,2        # a cloud = PUFFS puffs from the same spot, one every GAP frames; the wind draws them out into a line
LIFE=(23,28)          # frames a puff lives; it is invisible until it moves fast enough
SIZE=(18,26)          # quad size of a puff in tiles, about 0.8 of it is visible; smaller near the sea
REACH,RISE=19,2.4     # the wind can blow anywhere: ground up to RISE higher within REACH tiles is crossed above,
HILLS=.25             # higher ground (the dust vanishes at its foot) may take up at most this share of the surroundings
LIFT=(.30,.60)        # height above the highest ground within reach
ALPHA=(.26,.42)       # peak opacity of one puff, multiplied with the texture; puffs of a streak overlap
COLORS=[((.50,.31,.15),.45),((.62,.42,.22),.30),((.85,.68,.45),.25)]   # linear rgb, share
HIDE=85               # radius in which a building hides the patch: covers this share (%) of its visible dust
MIN_RADIUS,MAX_RADIUS=30,45    # limits of the hide radius
SPOT=2400             # tiles of usable ground per patch
WIDE=34               # 90 % of its ground is closer to its centre than this
SHORE=1.5             # the dust is gone this many tiles before the sea, whatever way the wind blows
MIN_AREA=150           # patches with less dry flat ground than this are left out
FRAMES,MS=50,400.     # loop: 20 s; FRAMES must stay <= 255, the game smooths between the frames
def filt(a,r,f):      # max/min over a disc of radius r (height map cells)
    out=a.copy()
    for dz in range(-r,r+1,2):
        for dx in range(-r,r+1,2):
            if dx*dx+dz*dz<=r*r:out=f(out,np.roll(a,(dz,dx),(0,1)))
    return out
def cdata(a):b=a.tobytes();return b'CDATA['+struct.pack('<i',len(b))+b+b']'
def xyz(t,v):return f'<{t}><x>{v[0]:f}</>\r\n<y>{v[1]:f}</>\r\n<z>{v[2]:f}</>\r\n</>\r\n'
def rdp(P):
    pos=np.concatenate([p['pos'] for p in P]);lo,hi=pos.min(0),pos.max(0);c=(lo+hi)/2;e=np.maximum((hi-lo)/2,.01)
    ms=max(p['size'].max() for p in P)
    h=f'<FrameCount>{FRAMES}</>\r\n<FrameTime>{MS:f}</>\r\n<Looped>1</>\r\n<ParticleCount>{len(P)}</>\r\n<SelfOcclusion>0</>\r\n<Lighting>1</>\r\n<DoSort>0</>\r\n<Invincible>0</>\r\n<MaxScale>{ms:f}</>\r\n'
    h+=xyz('Center',c)+xyz('Extents',e)+'<TexturePath>'+FX.replace('/','\\')+'\\sand_dust.psd</>\r\n<Materials>'
    for k in range(4):
        h+='<Material><ViewAligned>0</>\r\n<Order>0</>\r\n<ColorBoost>0</>\r\n<Refractive>0</>\r\n<WaveParticle>0</>\r\n<LineType>0</>\r\n'
        h+=f'<cropUVWH><w>0.500000</>\r\n<x>{(k%2)*.5:f}</>\r\n<y>{(k//2)*.5:f}</>\r\n<z>0.500000</>\r\n</>\r\n<Additive>0</>\r\n</>\r\n'
    h+='</>\r\n';b=h.encode()
    f=lambda t,a:f'<{t}>'.encode()+cdata(a)+b'</>\r\n'
    n=[len(p['pos']) for p in P]
    b+=f('P_Starts',np.array([p['start'] for p in P],'<u2'))+f('P_Ends',np.array([(p['start']+len(p['pos'])-1)%FRAMES for p in P],'<u2'))
    b+=f('P_Materials',np.array([p['mat'] for p in P],'u1'))+f'<TotalTickCount>{sum(n)}</>\r\n'.encode()
    b+=f('T_Positions',np.round((pos-c)/e*32767).clip(-32767,32767).astype('<i2'))+f('T_Rotations',np.zeros((sum(n),3),'u1'))
    b+=f('T_Scales',np.round(np.concatenate([np.repeat(p['size'][None],m,0) for p,m in zip(P,n)])/ms*255).astype('u1'))
    b+=f('T_Colors',np.concatenate([p['col'] for p in P]))
    return b,lo,hi,ms
VISIBLE=(np.mean(LIFE)*.6+PUFFS*GAP*.7)*MS/1000     # seconds a streak can be seen
smooth=lambda x:(lambda y:y*y*(3-2*y))(np.clip(x,0,1))
CFG=open(os.path.join(TOOL,'template.cfg'),encoding='utf8').read()
IFO=open(os.path.join(TOOL,'template.ifo'),encoding='utf8').read()
def spots(ok):          # splits the good tiles into compact spots of about SPOT tiles (k-means), from north-west to south-east
    z,x=np.nonzero(ok);p=np.stack([x,z],1)+.5;k=max(1,round(len(p)/SPOT))-1;wide=99
    while wide>WIDE:      # more spots if one is too spread out
     k+=1;c=[p[0]]
     for _ in range(k-1):c.append(p[np.min([((p-q)**2).sum(1) for q in c],0).argmax()])
     c=np.array(c)
     for _ in range(60):
        l=((p[:,None]-c[None])**2).sum(2).argmin(1);c=np.array([p[l==i].mean(0) if (l==i).any() else c[i] for i in range(k)])
     wide=max(np.percentile(np.hypot(*(p[l==i]-c[i]).T),90) if (l==i).sum()>=MIN_AREA else 0 for i in range(k))
    return [(p[l==i,0],p[l==i,1]) for i in np.lexsort((c[:,0],c[:,1]//40))]
def main(n):
    s,W,H,h,_=load(n);R=np.random.default_rng(sum(map(ord,n)))
    r=2*7;lo,up=filt(h,r,np.minimum),filt(h,r,np.maximum);hi=h.copy();hill=np.zeros(h.shape)
    ring=[(int(round(2*q*np.sin(w))),int(round(2*q*np.cos(w)))) for q in np.arange(4,REACH+4,2.5) for w in np.arange(16)/8*np.pi]
    for dz,dx in ring:                        # hills count 8 tiles and more away, where the dust spends most of its time
        t=np.roll(h,(dz,dx),(0,1));high=t>h+RISE;hill+=high*(dz*dz+dx*dx>16*16);hi=np.where(high,hi,np.maximum(hi,t))
    for q in (REACH+5,REACH+8):               # wide puffs touch the ground a bit further out
        for w in np.arange(16)/8*np.pi:t=np.roll(h,(int(round(2*q*np.sin(w))),int(round(2*q*np.cos(w)))),(0,1));hi=np.where(t>h+RISE,hi,np.maximum(hi,t))
    hill/=sum(a*a+b*b>16*16 for a,b in ring);ok=(lo>.45)&(up-lo<1.3)&(hill<HILLS)      # dry, flat, buildable or not
    sea=coast(h);ok&=sea>SHORE+7              # closer to the sea a streak would be too short
    Z,X=np.mgrid[0:h.shape[0],0:h.shape[1]]/2
    for x0,z0,x1,z1 in VALLEY.get(n,[]):ok|=(X>x0)&(X<x1)&(Z>z0)&(Z<z1)&(h>.35)&(lo>-.6)&(up-lo<1.7)&(hill<HILLS)&(sea>SHORE+7)
    for x,z,q in NO_DUST.get(n,[]):ok&=(X-x)**2+(Z-z)**2>q*q
    g=lambda a,x,z:a[np.clip(np.round(z*2).astype(int),0,2*H),np.clip(np.round(x*2).astype(int),0,2*W)]
    d=os.path.join(MOD,FX);
    for f in os.listdir(d):
        if f.startswith(n+'_'):os.remove(os.path.join(d,f))
    chunks=[];allp=[]
    for xx,zz in spots(ok[1:-1:2,1:-1:2]):
            area=len(xx);good=np.ones(area,bool)
            if area<MIN_AREA:continue
            want=area/AREA_PER_WISP*(FRAMES*MS/1000)/VISIBLE
            i=np.argmin((xx-xx[good].mean())**2+(zz-zz[good].mean())**2+1e9*~good);o=np.array([xx[i],float(g(h,xx[i],zz[i])),zz[i]])
            P=[];mids=[];tries=0
            while len(mids)<want and tries<6000:
                tries+=1;q=R.choice(np.flatnonzero(good));start=int(R.integers(FRAMES));m=int(R.integers(LIFE[0],LIFE[1]+1))
                if tries<4000 and any((xx[q]-a)**2+(zz[q]-c)**2<64 and min(abs(start-f),FRAMES-abs(start-f))<9 for a,c,f in mids):continue
                t=np.linspace(0,1,m);shore=float(g(sea,xx[q],zz[q]))-SHORE;size0=min(R.uniform(*SIZE),max(6,shore*.75));room=shore-1.5-size0*.55;last=min(1,(max(room,0)/drift(1,m*MS/1000,1.45))**.5)   # age at which the strongest wind brings it to the shore
                if last<.5:continue
                fade=smooth((t-.36*last)/(.24*last))*smooth((last-t)/(.26*last));fade[0]=0;fade[t>=last]=0;y=float(g(hi,xx[q],zz[q]))+R.uniform(*LIFT)
                D=drift(t,m*MS/1000,1.45)[fade>.05][:,None];w=np.arange(16)/8*np.pi              # strongest wind, 16 directions
                if (g(h,xx[q]+D*np.cos(w),zz[q]+D*np.sin(w))>y-.05).mean()>.30:continue           # too much of it would end up inside hills
                mids.append((xx[q],zz[q],start));al=R.uniform(*ALPHA)
                rgb=np.array(COLORS[R.choice(3,p=[c[1] for c in COLORS])][0])*R.uniform(.92,1.08)
                k=R.uniform(0,6.28,4);bend=lambda j:np.array([np.sin(j*.33+k[0])+.5*np.sin(j*.8+k[1]),np.sin(j*.33+k[2])+.5*np.sin(j*.8+k[3])])*R0      # slightly wavy
                R0=R.uniform(1,2.2)
                for j in range(PUFFS):
                    e=np.sin((j+.8)/(PUFFS+.6)*np.pi)**.6                     # thinner at both ends
                    size=size0*(.55+.45*e)*R.uniform(.88,1.12);col=np.empty((m,4),'u1');col[:,:3]=np.round(np.clip(rgb[::-1],0,1)*255);col[:,3]=np.round(fade*al*e*R.uniform(.8,1.2)*255)
                    bx,bz=bend(j)+R.normal(0,size0*.13,2).clip(-size0*.2,size0*.2);p=np.array([xx[q]+bx,y+j*.004,zz[q]+bz])
                    P.append(dict(pos=np.repeat((p-o)[None],m,0),start=(start+j*GAP)%FRAMES,mat=int(R.integers(4)),size=np.array([size,size,size]),col=col))
            if len(mids)<2:continue
            # how far the visible dust reaches from the object: a building closer than this hides the patch
            v=[]
            for p in P:
                t=np.linspace(0,1,len(p['pos']));k=p['col'][:,3]>20;f=drift(t,len(t)*MS/1000)[k]
                v+=[np.hypot(p['pos'][k,0]+f*np.cos(w),p['pos'][k,2]+f*np.sin(w))+p['size'][0]*.3 for w in np.arange(12)/12*2*np.pi]
            v=np.concatenate(v);reach=max(MIN_RADIUS,min(int(np.ceil(np.percentile(v,HIDE))),MAX_RADIUS))
            data,lo3,hi3,ms=rdp(P);nm=f'{n}_{len(chunks)}'
            far=drift(1,LIFE[1]*MS/1000,1.45)+ms/2;c=(lo3+hi3)/2;e=(hi3-lo3)/2+[far,.2,far]
            v=dict(cx=c[0],cy=c[1],cz=c[2],ex=e[0],ey=e[1],ez=e[2],rad=float(np.linalg.norm(e)))
            v={k:f'{x:.6f}' for k,x in dict(v,wind=IMPACT).items()};v['rdp']=(FX+'/'+nm+'.rdp').replace('/','\\')
            open(os.path.join(d,nm+'.rdp'),'wb').write(data)
            for ext,t in(('cfg',CFG),('ifo',IFO)):
                for k,x in v.items():t=t.replace('{'+k+'}',x)
                open(os.path.join(d,nm+'.'+ext),'w',encoding='utf8',newline='\r\n').write(t)
            chunks.append(dict(file=nm,pos=[round(float(x),4) for x in o],area=area,reach=reach,streaks=len(mids),particles=len(P),wanted=round(want),kb=len(data)//1024))
            allp+= [dict(p,pos=p['pos']+o) for p in P]
    json.dump(chunks,open(os.path.join(OUT,n+'.json'),'w'),indent=1)
    for c in chunks:print(c)
    print(len(chunks),'patches',sum(c['streaks'] for c in chunks),'streaks',len(allp),'puffs',sum(c['kb'] for c in chunks),'kb')
if __name__=='__main__':main(sys.argv[1])
