"""Render the full V5 variants from occurrence-aware NX meshes."""
import json
import math
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'experiments/cabin'))
import preview

root=Path(sys.argv[1]).resolve()
planar=root/'v5-integrated-planar'
curved=root/'v5-integrated-curved'
out=root/(sys.argv[2] if len(sys.argv)>2 else 'v5-main-variants.png')
if out.exists():raise FileExistsError(out)


def images(folder):
    preview.select_scene(folder)
    side=preview.render(850,260,(30830.,0.),65000.,1,0.,True,0.)
    oblique=preview.render(850,260,(7700.,250.),6500.,1,math.radians(16),True,math.radians(48))
    return side,oblique


left=images(planar);right=images(curved)
board=Image.new('RGB',(1800,780),'#edf3f6');draw=ImageDraw.Draw(board)
bold=ImageFont.truetype('segoeuib.ttf',28);normal=ImageFont.truetype('segoeui.ttf',18)
draw.rectangle((0,0,1800,78),fill='#153247')
draw.text((30,17),'CONCORDE  /  V5 MAIN WINDSCREEN',font=bold,fill='white')
draw.text((1110,26),'Same source base · same camera',font=normal,fill='#9dd4cf')
draw.text((35,92),'PLANAR PANE',font=bold,fill='#155875')
draw.text((935,92),'SHALLOW CURVED PANE',font=bold,fill='#155875')
labels=['FULL AIRCRAFT / SIDE','COCKPIT / OBLIQUE']
for row,(a,b,label) in enumerate(zip(left,right,labels)):
    y=132+row*300
    draw.text((35,y-27),label,font=normal,fill='#345163')
    draw.text((935,y-27),label,font=normal,fill='#345163')
    board.paste(a,(25,y));board.paste(b,(925,y))
draw.rectangle((0,732,1800,780),fill='#153247')
draw.text((30,744),'CAD_PROPOSAL · 10 mm main pane solid · solid exterior cockpit deck mock-up; not a pressure-shell model',font=normal,fill='white')
board.save(out)
print('Saved',out,flush=True)
