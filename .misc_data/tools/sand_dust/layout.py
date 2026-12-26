# Writes FIRST in place.py: first patch GUID of every island, from the patch counts in out/. Run after build.py when the number of patches changed.
import json,re,os
from common import *
N=['colony02_'+x for x in 'l_01 l_03 l_05 l_06 m_02 m_04 m_05 m_09 s_01 s_02 s_03 s_05'.split()]
c=[len(json.load(open(os.path.join(OUT,n+'.json')))) for n in N];spare=min(2,(249-sum(c))//12);assert spare>=0,f'{sum(c)} patches, only 249 GUIDs'
g=1404002501;F=[]
for n,k in zip(N,c):F.append(f"'{n}':{g}");g+=k+spare
f=os.path.join(TOOL,'place.py');p=open(f).read();p,k=re.subn(r"FIRST=\{[^}]*\}[^\n]*","FIRST={"+',\n       '.join(', '.join(F[i:i+3]) for i in range(0,12,3))+"}   # first patch GUID per island, written by layout.py",p);assert k==1
open(f,'w').write(p);print(sum(c),'patches',c,'spare',spare)
