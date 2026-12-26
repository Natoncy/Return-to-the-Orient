# Lists the buildings that hide the dust -> buildings.json. Usage: buildings.py <S3.xml of mod_audit/chain.sh>
import re,sys,collections,json
s=open(sys.argv[1],encoding='utf8').read();A={}
for a in re.findall(r'<Asset>.*?</Asset>',s,re.S):
    h=a[:1200];g=re.search(r'<GUID>(\d+)</GUID>',h)
    if not g:continue
    t=re.match(r'<Asset>\s*<Template>([^<]+)',a);b=re.match(r'<Asset>(?:\s*<ScenarioBaseAssetGUID>\d+</ScenarioBaseAssetGUID>)?\s*<BaseAssetGUID>(\d+)',a)
    r=re.search(r'<AssociatedRegions>([^<]*)',a);n=re.search(r'<Name>([^<]*)',h)
    A[g[1]]=(t and t[1],b and b[1],r and r[1],n and n[1])
def res(g,k,d=0):
    if g not in A or d>12:return None
    return A[g][k] or (A[g][1] and res(A[g][1],k,d+1))
out=collections.defaultdict(list)
for g in A:
    if 'Mod3' in (res(g,2) or '').split(';'):out[res(g,0)].append((g,A[g][3]))
# no streets, fields, ornaments, slots or ghosts: dust next to them is fine, or their building is near anyway
SKIP={'OrnamentalBuilding','HarborOrnament','OrnamentalBuildingRuin','OrnamentalModule','Street','Farmfield','Slot','WorkAreaRiverSlot','BridgeBuilding','FertilizerBaseModule','HarborWarehouseSlot7'}
l=sorted((int(g),n or '',t) for t,x in out.items() if t and t not in SKIP for g,n in x)
import os
json.dump(l,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'buildings.json'),'w'),indent=0);print(len(l),'buildings')
