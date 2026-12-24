"""Render three views from the independent NX audit meshes."""
import sys
from pathlib import Path
from math import radians
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'experiments/cabin'))
import preview

root=Path(sys.argv[1]).resolve()
preview.select_scene(root)
im=Image.new('RGB',(1540,1080),'#eff4f7')
d=ImageDraw.Draw(im)
def label(x,y,value,size=24,color='#18384d'):
    d.text((x,y),value,font=ImageFont.truetype('segoeuib.ttf',size),fill=color)
d.rectangle((0,0,1540,82),fill='#153247')
version='V5.1' if preview.audit.get('curved') else 'V5.0'
label(32,16,f'CONCORDE   /   {version}     •     NOSE STUDY',34,'white')
label(1060,24,'5° DOWN    /    VISOR STOWED',24,'#98d8d3')
im.paste(preview.render(1540,410,(5270,-330),11600,-1,0,True),(0,86))
for x,t,yaw,tilt,z,span,y in [(15,'01    FRONT   /   MAIN PANES',90,0,7350,3500,280),(782,'02    PORT   /   FLIGHT DECK',38,12,7890,4950,130)]:
    label(x+18,508,t)
    im.paste(preview.render(742,425,(z,y),span,-1,radians(tilt),True,radians(yaw)),(x,560))
label(34,1010,'NX mesh    /    Static exterior mock-up    /    Image-based proportions, not factory dimensions',22)
im.save(root/'nose5.png')

if len(sys.argv)>2:
    board=Image.new('RGB',(1590,1050),'#eff4f7')
    d=ImageDraw.Draw(board)
    d.rectangle((0,0,1590,78),fill='#153247')
    for i,(folder,title) in enumerate(((sys.argv[2],'V5.0    /    PLANAR'),(root,'V5.1    /    CURVED'))):
        preview.select_scene(folder)
        x=12+795*i
        label(x+18,17,title,32,'white')
        for row,(yaw,tilt,z,span) in enumerate(((0,0,8030,3800),(38,12,7890,4550),(90,0,7350,3300))):
            board.paste(preview.render(770,305,(z,385),span,-1,radians(tilt),True,radians(yaw)),(x,88+row*318))
    board.save(root/'comparison.png')
