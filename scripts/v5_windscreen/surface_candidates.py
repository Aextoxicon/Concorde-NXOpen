"""Build a dimensioned-but-conditional surface-family comparison from a five-edge outline."""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pane_geometry import WIDTH_MM,KINK_ALONG,KINK_OFFSET,VERTICES,CANDIDATES,candidate,surface


def report():
    return dict(source_outline=[list(p) for p in VERTICES],
                lower_kink=dict(along_chord_ratio=KINK_ALONG,offset_ratio=KINK_OFFSET,
                                along_chord_mm=[WIDTH_MM*x for x in KINK_ALONG],
                                offset_mm=[WIDTH_MM*x for x in KINK_OFFSET]),
                scale_assumption='1240mm catalogue width is the lower E-C projected chord; unresolved datum and perspective',
                candidates=[candidate(*spec) for spec in CANDIDATES])


def render(data,out):
    im=Image.new('RGB',(1480,980),'#f4f7f9');d=ImageDraw.Draw(im)
    navy='#153448';teal='#00786e';amber='#b45a2d'
    def label(x,y,s,size=23,color=navy):d.text((x,y),s,font=ImageFont.truetype('msyh.ttc',size),fill=color)
    d.rectangle((0,0,1480,82),fill=navy);label(35,17,'CONCORDE   /   同一五边投影边界 · 面形候选',32,'white')
    label(38,104,'边界：同一张双主片拆件照片的平均归一轮廓。红点 D 为下缘折点。',24)
    pts=np.array(VERTICES);pts[:,0]=(pts[:,0]+.2)*280+80;pts[:,1]=(-pts[:,1])*260+175
    d.polygon([tuple(x) for x in pts],fill='#c7e7e8',outline=navy,width=4)
    for p,n in zip(pts,'ABCDE'):
        label(p[0]-9,p[1]-27,n,22,amber if n=='D' else navy)
    label(600,205,'E–C 投影弦 = 1240 mm（条件假设）',24,teal)
    label(600,252,'D：沿弦 523–544 mm；弦外 68–73 mm（阈值范围）',22,teal)
    label(38,500,'沿下缘方向的法向位移 h(x)：同边界投影，改变面内曲率',24)
    x=np.linspace(0,1,250);v=float(np.mean([p[1] for p in VERTICES]));chart=[]
    entries=[('平面',0,0,navy),('单曲 2mm',2,0,'#5c88a5'),('单曲 5mm',5,0,teal),('双曲 5×5mm',5,5,amber)]
    for name,sx,sz,col in entries:
        y=np.array([surface(float(u),v,sx,sz) for u in x])
        q=np.c_[100+x*800,790-y*8]
        d.line([tuple(p) for p in q],fill=col,width=4)
        chart.append((name,sx,sz,col))
    label(105,706,'h (mm)',18);d.line((100,790,905,790),fill='#90a7b2',width=2)
    for i,(name,sx,sz,col) in enumerate(chart):
        x0=980+(i%2)*220;y0=640+(i//2)*64
        d.line((x0,y0+14,x0+34,y0+14),fill=col,width=4);label(x0+42,y0,name,20,col)
    label(38,875,'曲率值是候选设计变量，不是图像拟合结果。当前照片无法判别生产主片平面或微曲。',22)
    label(38,920,'模型像素/毫米比例对整片仍未校正；124cm对应E-C方向尚待物证确认。',21,amber)
    im.save(out)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[2]/'build'/'wind-candidates')
    out=parser.parse_args().out.resolve()
    if out.exists():raise FileExistsError(out)
    out.mkdir(parents=True)
    data=report();(out/'candidates.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    render(data,out/'surface-candidates.png')
    print('Wrote',out)


if __name__=='__main__':main()
