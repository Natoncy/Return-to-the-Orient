# Do other installed mods (local + mod.io) or the game define or use the GUIDs of the sand dust? Usage: check_guids.py
import glob,os,re
from place import POOL,FIRST,MOD,patches
mine={POOL}|{x for n in FIRST for g,_ in patches(n) for x in(g,g+250)}
pat=re.compile('|'.join(str(g) for g in sorted(mine)).encode());own={'assets_sand_dust_orient.xml','assets_sand_dust_triggers.xml'};n=bad=0;defs=[]
roots=[os.path.dirname(MOD.rstrip('/\\')),'C:/Users/Public/mod.io/4169/mods']
files=[os.path.join(d,f) for r in roots for d,_,fs in os.walk(r) if '.git' not in d.replace('\\','/').split('/') and '.misc_data' not in d for f in fs if f.endswith(('.xml','.lua','.json'))]
files.append('D:/anno_data/1800/data/config/export/main/asset/assets.xml')
for f in files:
    s=open(f,'rb').read();n+=1
    if os.path.basename(f) in own:defs+=re.findall(rb'<GUID>(\d+)</GUID>',s);continue
    h=set(pat.findall(s))
    if h:bad+=1;print('CLASH',f,sorted(h)[:5])
assert len(defs)==len(set(defs))==len(mine),(len(defs),len(mine))
print(n,'files,',len(mine),'GUIDs,','PASS' if not bad else f'{bad} files clash')
