"""Render orthographic shell views from the optional NX mesh and measured rows."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(sys.argv[1]).resolve()
report = json.loads((root/'assembly/windows.json').read_text())
mesh = np.fromfile(root/'window-shell.stl', dtype='(3,)f4,(3,3)f4,u2', offset=84)['f1'].astype(float)
scale = 2
canvas = Image.new('RGB', (1680*scale, 1120*scale), '#eff4f6')
draw = ImageDraw.Draw(canvas)


def text(x,y,value,size=22,color='#183647',bold=False):
    font = ImageFont.truetype('segoeuib.ttf' if bold else 'segoeui.ttf',size*scale)
    draw.text((x*scale,y*scale),value,font=font,fill=color)


def line(coords,color='#14796e',width=2):
    draw.line([(int(x*scale),int(y*scale)) for x,y in coords],fill=color,width=width*scale)


def render(rect,sign,z0,y0,span):
    x,y,width,height = rect
    w,h=width*scale,height*scale
    px=w/span
    t=mesh[(mesh[:,:,0].mean(axis=1)*sign>0)&(mesh[:,:,2].max(1)>z0-span/2)&(mesh[:,:,2].min(1)<z0+span/2)]
    t=t[(t[:,:,1].max(1)>y0-h/px/2)&(t[:,:,1].min(1)<y0+h/px/2)]
    q=np.stack([(t[:,:,2]-z0)*px+w/2,(y0-t[:,:,1])*px+h/2,sign*t[:,:,0]],axis=2)
    norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);norm/=np.maximum(1e-12,np.linalg.norm(norm,axis=1))[:,None];norm*=np.sign(sign*norm[:,0:1])
    light=np.clip(norm@np.array([sign*.56,.79,-.23]),0,1)
    c=np.clip(np.array([175,206,222])*(.36+.68*light[:,None]),0,255).astype('uint8')
    c[abs(norm[:,0])<.48]=[46,91,109]
    depth=np.full((h,w),-np.inf);idx=np.full((h,w),-1,dtype=np.int32)
    bounds=np.c_[np.ceil(q[:,:,:2].min(1)),np.floor(q[:,:,:2].max(1))].astype(int)
    bounds[:,:2]=np.maximum(bounds[:,:2],0);bounds[:,2:]=np.minimum(bounds[:,2:],[w-1,h-1])
    for i in np.flatnonzero((bounds[:,2]>=bounds[:,0])&(bounds[:,3]>=bounds[:,1])):
        x0,y1,x1,y2=bounds[i];a,b,d=q[i];dx,dy,dz=b-a;ex,ey,ez=d-a;det=dx*ey-dy*ex
        if abs(det)<1e-9:continue
        xx=np.arange(x0,x1+1)-a[0];yy=(np.arange(y1,y2+1)-a[1])[:,None]
        u=(xx*ey-yy*ex)/det;v=(yy*dx-xx*dy)/det
        z=a[2]+u*dz+v*ez;sl=np.s_[y1:y2+1,x0:x1+1]
        valid=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)&(z>depth[sl]);depth[sl][valid]=z[valid];idx[sl][valid]=i
    rgb=np.where((idx<0)[:,:,None],np.array([18,42,58],dtype='uint8'),c[idx])
    canvas.paste(Image.fromarray(rgb),(x*scale,y*scale))


for sign,side in [(-1,'Left'),(1,'Right')]:
    group=[a for a in report['windows'] if a['side']==side]
    assert len(group)==(53 if sign==-1 else 52)
    assert all(abs(a['height']-180)<.02 and abs(a['width']-122)<.02 for a in group)
text(44,17,'CONCORDE    /    CABIN WINDOWS',36,bold=True)
text(1125,28,'NX 2606    /    EXPERIMENTAL LAYOUT',23)
text(44,83,'01   Left side     21 + 32',23,bold=True);text(1210,83,'02   Right side     21 + 31',23,bold=True)
render((44,125,1592,196),-1,31125,0,34000)
render((44,332,1592,196),1,31125,0,34000)
text(44,538,'Upper: left    /    Lower: right      Both sections shown nose-left. Dark areas are background, not glass.',21)
text(44,613,'03   Forward seed and repeat',24,bold=True)
render((44,668,844,336),-1,16275,580,1250)
text(928,613,'04   Last station, Z = 46 250 mm',24,bold=True)
render((928,668,340,336),-1,46250,580,460)
render((1296,668,340,336),1,46250,580,460)
text(44,1027,'122 x 180 mm     /     R48     /     550 mm pitch',23,bold=True)
text(928,1027,'Left: opening',22,bold=True);text(1296,1027,'Right: solid skin',22,bold=True)
text(44,1080,'NX mesh projection   |   1967 basic specification: aperture and counts only. Radius, pitch, height and station layout are proposals.',19)
canvas.resize((1680,1120),Image.Resampling.LANCZOS).save(root/'windows.png')
