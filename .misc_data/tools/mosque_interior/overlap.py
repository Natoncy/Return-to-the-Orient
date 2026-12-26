"""flicker check: pairs of triangles that face the same way, lie within 3 mm of one plane and overlap. python overlap.py W file.npz"""
import sys,numpy as np
W,f=sys.argv[1:3]; z=np.load(W+'/'+f); o=np.load(W+'/orig.npz'); T=np.concatenate([z['P'][z['I']],o['P'][o['I']]]); nh=len(z['I'])
g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(g,axis=1); ok=a>1e-5; idx=np.flatnonzero(ok); T=T[ok]; n=g[ok]/a[ok][:,None]; own=idx<nh; d=(n*T[:,0]).sum(1)
# bucket by direction and plane offset
from collections import defaultdict
B=defaultdict(list); K=np.round(n*12).astype(int); D=d/.02
for i in range(len(T)):
    for e in (0,1): B[(*K[i],int(np.floor(D[i]))+e)].append(i)
seen=set(); bad=[]
def clip(p,q):
    for i in range(3):
        a,b=q[i],q[(i+1)%3]; out=[]; s=lambda x:(b[0]-a[0])*(x[1]-a[1])-(b[1]-a[1])*(x[0]-a[0])
        for j in range(len(p)):
            u,v=p[j],p[(j+1)%len(p)]; su,sv=s(u),s(v)
            if su>=0: out.append(u)
            if su*sv<0: t=su/(su-sv); out.append(u+(v-u)*t)
        p=out
        if len(p)<3: return 0
    p=np.array(p); x,y=p.T; return abs((x*np.roll(y,-1)-y*np.roll(x,-1)).sum())/2
lo,hi=T.min(1),T.max(1)
for k,l in B.items():
    l=np.array(l)
    if len(l)<2 or not own[l].any(): continue
    for ii,i in enumerate(l[:-1]):
        r=l[ii+1:]; r=r[(own[r]|own[i])&(n[r]@n[i]>.999)]; r=r[(np.abs((T[r].mean(1)-T[i].mean(0))@n[i])<.003)&(lo[r]<hi[i]+1e-5).all(1)&(hi[r]>lo[i]-1e-5).all(1)]
        for j in r:
            if (i,j) in seen: continue
            seen.add((i,j)); ax=np.argmax(np.abs(n[i])); p,q=np.delete(T[i],ax,1),np.delete(T[j],ax,1)
            sg=lambda p:(p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0])
            if sg(q)<0: q=q[::-1]
            if sg(p)<0: p=p[::-1]
            A=clip(list(p),q)
            if A>2e-5: bad.append((A,bool(own[i] and own[j]),abs((T[j].mean(0)-T[i].mean(0))@n[i]),*T[i].mean(0),*n[i],*T[j].mean(0)))
bad.sort(key=lambda b:-b[0]); print(f,len(bad),'pairs, hall+hall',sum(b[1] for b in bad),'hall+mosque',sum(not b[1] for b in bad))
for b in bad[:45]: print('%.5f %s gap %.4f at %.2f %.2f %.2f n %.1f %.1f %.1f | %.2f %.2f %.2f'%b)
