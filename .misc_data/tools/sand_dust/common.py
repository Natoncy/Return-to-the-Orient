import os,re,numpy as np
TOOL=os.path.dirname(os.path.abspath(__file__))
MOD=os.path.normpath(os.path.join(TOOL,'..','..','..'))
FX='data/graphics/effects/orient/sand_dust'
OUT=os.path.join(TOOL,'out');os.makedirs(OUT,exist_ok=True)
CHUNK=31                                # patch size in tiles, the dust hides patch by patch
IMPACT=7.0                              # WindImpact in the .cfg: how strongly the ship wind pushes the dust
WIND=1.3                                # usual length of the wind vector x wind strength (1.1 - 1.45)
def drift(t,sec,w=WIND):return t*t*sec*.2*w*IMPACT      # shader particle.fx: tiles moved along the wind at relative age t
# wishes per island (x, z in tiles): no dust starts within r tiles of (x, z); dust also over the dry riverbed inside the box x0, z0, x1, z1
NO_DUST={'colony02_l_03':[(x,z,22) for x,z in [(180, 150), (174, 162)]]}
VALLEY={'colony02_m_02':[(140,44,196,140)]}
def isl(n):return os.path.join(MOD,'.misc_data/data/sessions/islands/pool/orient',n)
def load(n):
    s=open(os.path.join(isl(n),'gamedata.xml'),encoding='utf8').read()
    W,H=map(int,re.search(r'<WorldSize>(\d+) (\d+)',s).groups())
    m=re.search(r'<HeightMap>\s*<Width>(\d+)</Width>\s*<Height>(\d+)</Height>\s*<HeightMap>([^<]+)',s)
    h=np.array(m.group(3).split(),dtype=np.int64).astype(np.uint16).astype(np.int16).reshape(int(m.group(2)),int(m.group(1)))/128.
    m=re.search(r'<AreaIDs>\s*<x>(\d+)</x>\s*<y>(\d+)</y>\s*<val>([^<]+)',s)
    b=np.array(m.group(3).split(),dtype=np.uint8).view('<u2').reshape(int(m.group(2)),int(m.group(1)))
    return s,W,H,h,b                    # h[2z, 2x], b[z, x]
