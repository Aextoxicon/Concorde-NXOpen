"""Render the independently audited NX sheet meshes as a common-footprint comparison."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont


def mesh(path):
    return np.fromfile(path,dtype='(3,)f4,(3,3)f4,u2',offset=84)['f1'].astype(float)


def shade(value,lo,hi):
    t=0.5 if hi-lo<1e-8 else max(0.,min(1.,(value-lo)/(hi-lo)))
    a=np.array([42,109,150]);b=np.array([212,127,55])
    return tuple((a*(1-t)+b*t).astype(int))


def main():
    root=Path(sys.argv[1]).resolve();mesh_dir=root/'mesh'
    audit=json.loads((root/'assembly'/'nx-audit.json').read_text(encoding='utf8'))
    names=list(audit['candidates'])
    tri={name:mesh(mesh_dir/(name+'_sheet.stl')) for name in names}
    allv=np.concatenate([v.reshape(-1,3) for v in tri.values()])
    x0,x1=allv[:,0].min(),allv[:,0].max();z0,z1=allv[:,2].min(),allv[:,2].max()
    ylo=min(float(v[:,:,1].mean(axis=1).min()) for v in tri.values())
    yhi=max(float(v[:,:,1].mean(axis=1).max()) for v in tri.values())
    im=Image.new('RGB',(1560,1110),'#f4f7f9');d=ImageDraw.Draw(im)
    def label(x,y,s,size=23,color='#153448'):
        d.text((x,y),s,font=ImageFont.truetype('msyh.ttc',size),fill=color)
    d.rectangle((0,0,1560,84),fill='#153448')
    label(34,16,'CONCORDE   /   NX中面回读 · 同一投影轮廓',34,'white')
    label(36,100,'共用色标表示面外偏移Y；蓝=低，橙=高。视图沿面法向投影。',23)
    for i,name in enumerate(names):
        col=i%3;row=i//3;x=28+col*510;y=152+row*424
        w,h=450,335
        data=tri[name];ys=data[:,:,1].mean(axis=1)
        for face,cy in zip(data,ys):
            p=[(x+(v[0]-x0)/(x1-x0)*w,y+h-(v[2]-z0)/(z1-z0)*h) for v in face]
            d.polygon(p,fill=shade(cy,ylo,yhi))
        measured=audit['candidates'][name]
        label(x+8,y-34,name,22)
        label(x+8,y+h+8,'NX sag X %.2f mm  /  Z %.2f mm'%(measured['sag_x_mm'],measured['sag_z_mm']),18)
    label(38,1030,'6 个同边界NX候选实体 · 第二进程回读 · 10mm单侧法向厚化 · CAD_PROPOSAL',22,'#9a4d28')
    im.save(root/'nx-surface-candidates.png')


if __name__=='__main__':main()
