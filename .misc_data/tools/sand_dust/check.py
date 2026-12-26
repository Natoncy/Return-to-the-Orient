# Re-reads the written files of an island and verifies them against format rules and the terrain.
import sys,struct,json,re
from common import *
from place import FIRST
n=sys.argv[1];s,W,H,h,b=load(n);d=os.path.join(MOD,FX);bad=0;M=[];far=coast(h);wet=0
def chk(c,m):
    global bad
    if not c:bad+=1;print('FAIL',m)
for k,c in enumerate(json.load(open(os.path.join(OUT,n+'.json')))):
    raw=open(os.path.join(d,c['file']+'.rdp'),'rb').read();r={};i=0
    while (j:=raw.find(b'CDATA[',i))>=0:
        l=struct.unpack('<i',raw[j+6:j+10])[0];r[raw[raw.rfind(b'<',0,j)+1:j-1].decode()]=raw[j+10:j+10+l];chk(raw[j+10+l:j+14+l]==b']</>','block end');i=j+10+l
    hd=raw[:raw.find(b'CDATA[')].decode();f=lambda t:float(re.search(f'<{t}>([^<]+)',raw.decode('latin1'))[1])
    v2=f;v=lambda t:np.array([float(x) for x in re.search(f'<{t}><x>([^<]+)</>\r\n<y>([^<]+)</>\r\n<z>([^<]+)',hd).groups()])
    F=int(f('FrameCount'));N=int(f('ParticleCount'));st=np.frombuffer(r['P_Starts'],'<u2').astype(int);en=np.frombuffer(r['P_Ends'],'<u2').astype(int)
    t=(en-st)%F+1;T=int(f('TotalTickCount'));chk(t.sum()==T and len(st)==N,'ticks');chk(F<=255 and st.max()<F and en.max()<F,'frames')
    for a,w in(('T_Positions',6),('T_Rotations',3),('T_Scales',3),('T_Colors',4)):chk(len(r[a])==T*w,a)
    p=np.frombuffer(r['T_Positions'],'<i2').reshape(-1,3)/32767*v('Extents')+v('Center')+np.array(c['pos']);al=np.frombuffer(r['T_Colors'],'u1').reshape(-1,4)[:,3]
    sz=np.frombuffer(r['T_Scales'],'u1').reshape(-1,3)[:,0]/255*v2('MaxScale')      # visible radius = about a third of the quad
    e=np.cumsum(t);chk((al[e-1]==0).all() and (al[e-t]==0).all(),'fade')
    f=np.arange(T)-np.repeat(e-t,t);L=np.repeat(t,t);vis=al>5;D=drift(f/L,L*v2('FrameTime')/1000,1.45);low=9;over=[]      # strongest wind from 16 directions
    for w in np.arange(16)/8*np.pi:
        X=p[:,0]+D*np.cos(w);Z=p[:,2]+D*np.sin(w);g=h[np.clip(np.round(Z*2).astype(int),0,2*H),np.clip(np.round(X*2).astype(int),0,2*W)];q=(p[:,1]-g)[vis];wet=max(wet,(far[np.clip(np.round(Z*2).astype(int),0,2*H),np.clip(np.round(X*2).astype(int),0,2*W)][vis]<=sz[vis]*.33).sum());low=min(low,q.min());over.append((q<.05).mean())
    chk(np.mean(over)<.2 and max(over)<.5,f'dust inside hills {low:.2f}, share {np.mean(over):.3f}, worst direction {max(over):.3f}');M.append((np.mean(over),max(over)));lift=(p[:,1]-h[np.round(p[:,2]*2).astype(int),np.round(p[:,0]*2).astype(int)])
    chk(all((p[x-y:x]==p[x-1]).all() for x,y in zip(e,t)),'puff moves by itself');chk(f'<WindImpact>{IMPACT:.6f}<' in open(os.path.join(d,c['file']+'.cfg')).read(),'wind')
    o=re.search(rf'<guid>{FIRST[n]+k}</guid>.*?<Position>([^<]+)',s,re.S);chk(o and np.allclose([float(x) for x in o[1].split()],c['pos'],atol=1e-3),'object')
    for x in('cfg','ifo'):q=open(os.path.join(d,c['file']+'.'+x),encoding='utf8').read();chk('{' not in q and '<!--' not in q,x);__import__('xml.dom.minidom').dom.minidom.parseString(q)
    print(c['file'],N,'puffs, lift over ground',round(lift.min(),2),'-',round(lift.max(),2))
chk(wet==0,f'{wet} dust puffs over the sea');print(f'over the sea {wet}, behind hills in the strongest wind: average {np.mean([m[0] for m in M])*100:.0f} %, worst patch {max(m[0] for m in M)*100:.0f} %, worst direction {max(m[1] for m in M)*100:.0f} %');print('PASS' if not bad else f'{bad} problems')
