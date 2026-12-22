"""Compare two verified cabin builds with a common camera and framing."""
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import preview


def compare(before, after):
    if set(before['bounds']) != set(after['bounds']) or before['scene'] != after['scene']:
        raise ValueError('Assembly instances or placements changed')
    changed = {'PortFrontFrame','PortMiddleFrame','PortFrontPanel','PortMiddlePanel'}
    stable = []
    for key, old in before['bounds'].items():
        box = np.array(after['bounds'][key])
        prev = np.array(old)
        if key in changed:
            delta = box[:,1:] - prev[:,1:]
            if not np.allclose(delta, [[0,0],[-186,0]], atol=.01, rtol=0):
                raise ValueError((key,delta))
        else:
            stable.append(float(abs(box-prev).max()))
    if max(stable)>.01 or before['base_contacts']!=after['base_contacts']:
        raise ValueError('Unrelated geometry or original contacts changed')
    print('Stable envelopes:',len(stable),'max difference (mm):',max(stable))
    print('Wing clearance (mm):',after['wing_clearance_mm'])
    return {'matched_bounds':len(stable),'maximum_box_difference_mm':max(stable),
            'changed_door_parts':sorted(changed),'projected_head_drop_mm':186}


def draw(original, revised):
    a,b = [json.loads((p/'audit.json').read_text()) for p in (original,revised)]
    summary = compare(a,b)
    (revised/'comparison.json').write_text(json.dumps(summary,indent=2))
    image=Image.new('RGB',(1720,1160),'#ffffff')
    g=ImageDraw.Draw(image)
    def text(x,y,t,size=24,ink='#123848'):
        g.text((x,y),t,font=ImageFont.truetype('msyhbd.ttc',size),fill=ink)
    g.rectangle((0,0,1720,88),fill='#153448')
    text(32,17,'CONCORDE    /    左舷客舱门对照',36,'white')
    text(1120,24,'同角度投影    ·    框顶降低 186 mm',26,'#b1e6e2')
    angle=np.deg2rad(30.9)
    for j,(folder,title,color) in enumerate(((original,'原试件','#984f34'),(revised,'调整样件','#007568'))):
        preview.select_scene(folder)
        x=26+846*j
        text(x,110,title+'    /    左前门',27,color)
        image.paste(preview.render(822,410,(15300,200),6500,-1,angle,True),(x,161))
        text(x,604,title+'    /    左中门与翼根',27,color)
        image.paste(preview.render(822,410,(28100,200),6500,-1,angle,True),(x,655))
    text(30,1097,'NX 装配网格着色    ·    仅比较侧投影外形，非实机净高标定    ·    门槛、纵向位置及窗列不变',23)
    image.save(revised/'port_comparison.png')


if __name__=='__main__':
    draw(*(Path(k).resolve() for k in sys.argv[1:3]))
