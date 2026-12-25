"""Render a full-aircraft context and close-up of the visual engine cutaway."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
repo=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(repo/'experiments/cabin'))
import preview

root=Path(sys.argv[1]).resolve()
out=root/'engine-cutaway-view.png'
if out.exists():raise FileExistsError(out)
preview.select_scene(root)
whole=preview.render(1200,280,(30830.,0.),65000.,-1,0.,True,0.)
detail=preview.render(1200,300,(42000.,-1850.),7600.,-1,0.,True,0.)
board=Image.new('RGB',(1240,820),'#edf3f6');draw=ImageDraw.Draw(board)
bold=ImageFont.truetype('segoeuib.ttf',30);small=ImageFont.truetype('segoeui.ttf',18)
draw.rectangle((0,0,1240,75),fill='#153247')
draw.text((28,17),'CONCORDE V5 PLANAR  /  ENGINE CUTAWAY',font=bold,fill='white')
draw.text((28,88),'FULL AIRCRAFT / PORT SIDE',font=small,fill='#345163')
board.paste(whole,(20,115))
draw.text((28,408),'OUTBOARD ENGINE / CUTAWAY DETAIL',font=small,fill='#345163')
board.paste(detail,(20,435))
draw.rectangle((0,775,1240,820),fill='#153247')
draw.text((28,788),'CAD_PROPOSAL · generic internal modules · not an as-built Olympus 593 drawing',font=small,fill='white')
board.save(out)
print('Saved',out,flush=True)
