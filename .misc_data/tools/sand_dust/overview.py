# All area maps of draw_areas.py on one sheet -> out/all_areas.png (same scale for every island)
import json,os
from PIL import Image,ImageDraw,ImageFont
from common import OUT
N=['l_01','l_03','l_05','l_06','m_02','m_04','m_05','m_09','s_01','s_02','s_03','s_05'];K=.45;C=880;T=44
S=Image.new('RGB',(4*C+50,3*(C+T)+40),(38,60,74));d=ImageDraw.Draw(S);f=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',28)
for i,n in enumerate(N):
    im=Image.open(os.path.join(OUT,f'colony02_{n}_areas.png'));im=im.resize((int(im.width*K),int(im.height*K)),Image.LANCZOS);x=10+(i%4)*(C+10);y=10+(i//4)*(C+T+10)
    c=json.load(open(os.path.join(OUT,f'colony02_{n}.json')));r=[p['reach'] for p in c]
    d.text((x+C/2,y+T/2),f'{n}:  {len(c)} areas, radius {min(r)}-{max(r)} tiles',font=f,fill='white',anchor='mm');S.paste(im,(x+(C-im.width)//2,y+T+(C-im.height)//2))
S.save(os.path.join(OUT,'all_areas.png'));print(S.size)
