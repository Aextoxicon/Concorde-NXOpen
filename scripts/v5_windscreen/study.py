"""Offline geometry and image checks. No NX session, network or source image exports."""
from pathlib import Path
import argparse
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def bottom(path,flip,threshold):
    a=np.asarray(Image.open(path).convert('L'))
    if a.shape!=(579,1200):raise ValueError('Expected original 1200 x 579 photos')
    if flip:a=a[:,::-1]
    x=np.arange(385,812)
    y=np.where(a[:,x]<threshold,np.arange(len(a))[:,None],0).max(0)
    def fit(k):
        columns=[np.ones(len(x)),x]
        if k is not None:columns.append(np.maximum(0,x-k))
        m=np.stack(columns,axis=1)
        slope=np.linalg.lstsq(m,y,rcond=None)[0]
        pred=m@slope
        return float(np.sqrt(np.mean((pred-y)**2))),pred,slope
    one,straight,_=fit(None)
    k=min(range(450,740),key=lambda n:fit(n)[0])
    two,line,b=fit(k)
    angle=float(np.degrees(np.arctan(b[1])-np.arctan(b[1]+b[2])))
    return dict(threshold=threshold,knee_x=k,knee_y=float(line[k-385]),straight_rms=one,
                broken_rms=two,turn_deg=angle),x,y,straight,line


def mesh(path,xc,zc):
    t=np.fromfile(path,dtype='(3,)f4,(3,3)f4,u2',offset=84)['f1'].astype(float)
    a,b,c=t.transpose(1,0,2)
    u,v=b-a,c-a
    det=u[:,0]*v[:,2]-v[:,0]*u[:,2]
    ok=np.abs(det)>1e-8
    a,u,v,det=(q[ok] for q in (a,u,v,det))
    def y(x,z):
        dx,dz=x-a[:,0],z-a[:,2]
        s=(dx*v[:,2]-dz*v[:,0])/det
        r=(dz*u[:,0]-dx*u[:,2])/det
        inside=(s>=-1e-7)&(r>=-1e-7)&(s+r<=1.0000001)
        high=(a[:,1]+s*u[:,1]+r*v[:,1])[inside]
        if not high.size:raise ValueError((path,x,z))
        return float(high.max())
    def section(axis,h):
        points=[]
        for offset in (-h,0,h):
            x,z=xc+(offset if axis=='x' else 0),zc+(offset if axis=='z' else 0)
            points.append([x,y(x,z),z])
        start,mid,end=np.array(points)
        chord=np.linalg.norm(end-start)
        return dict(projected_span=2*h,chord=float(chord),bow_y=float(mid[1]-(start[1]+end[1])/2),
                    perpendicular=float(np.linalg.norm(np.cross(mid-start,end-start))/chord))
    return dict(x=section('x',220),z=section('z',110))


def pattern(kind):
    # Orthographic view of a virtual test patch. Reflected rays hit a known grid at w=1200.
    v,u=np.mgrid[150:-150:600j,-220:220:880j]
    r=(220**2+5**2)/10
    q=0*u if kind==0 else u*u+(v*v if kind==2 else 0)
    w=np.sqrt(r*r-q)-r
    n=np.stack((u if kind else 0*u,v if kind==2 else 0*v,w+r),axis=-1)/r
    ray=2*n*n[:,:,2:3]-[0,0,1]
    grid=np.stack((u,v),axis=-1)+(1200-w[:,:,None])*ray[:,:,:2]/ray[:,:,2:3]
    d=np.min(abs((grid+40)%80-40),axis=2)
    img=np.where((d<2.2)[:,:,None],[167,229,234],[18,58,77]).astype('uint8')
    return Image.fromarray(img).resize((440,300),Image.Resampling.LANCZOS)


def chart(fits,measurements,out):
    im=Image.new('RGB',(1500,1100),'#f3f6f7');g=ImageDraw.Draw(im)
    def text(x,y,s,size=24,color='#143649'):
        g.text((x,y),s,font=ImageFont.truetype('msyh.ttc',size),fill=color)
    g.rectangle((0,0,1500,90),fill='#143649')
    text(40,19,'CONCORDE   /   主风挡：下边缘折线与玻璃表面曲率',36,'white')
    text(42,108,'01   拆件外缘 · 两张照片独立拟合，第二张已水平翻转',26)
    for i,(row,x,y,straight,line) in enumerate(fits):
        left=55+725*i
        def xy(xx,yy):return left+(xx-385)*1.44,192+(yy-385)*1.44
        text(left,153,'照片 %d   |   单直线 RMS %.1f px    双线段 RMS %.1f px'%(i+1,row['straight_rms'],row['broken_rms']),20)
        for yy,col in [(straight,'#d87043'),(line,'#087d79')]:
            g.line([xy(a,b) for a,b in zip(x,yy)],fill=col,width=4)
        for a,b in zip(x[::10],y[::10]):
            h,k=xy(a,b);g.ellipse((h-2,k-2,h+2,k+2),fill='#143649')
        h,k=xy(row['knee_x'],row['knee_y']);g.ellipse((h-7,k-7,h+7,k+7),fill='#087d79')
        text(h+12,k-53,'%.1f°'%row['turn_deg'],22,'#087d79')
    text(50,453,'深色点：提取的外缘像素      橙色：直线      绿色：连续折线      角度为照片投影，不是玻璃弯曲角。',21)
    g.line((40,503,1460,503),fill='#b7c8cd',width=2)
    text(42,523,'02   相同视角的反射模拟 · 不是实机照片',26)
    for i,title in enumerate(('平面','单曲面  /  圆柱','双曲率面  /  球面')):
        left=43+i*484;text(left,576,title,22);im.paste(pattern(i),(left,620))
    text(42,940,'理想镜面，正视 440 × 300 mm 局部；网格距中心 1.2 m，两种曲面横向拱高均设 5 mm。',22)
    text(42,986,'03   NX 网格  /  横向投影 440 mm，中点相对两端平均高度差（Y）',23)
    text(43,1030,'V5.0  %.2f mm      V5.1  %.2f mm      实机：未定，不能由轮廓折点推出曲率。'%(abs(measurements['nose5']['Port']['x']['bow_y']),measurements['nose51b']['Port']['x']['bow_y']),24,'#087d79')
    im.save(out/'comparison.png')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('photos',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args();data={};fits=[];edges=[]
    for i in (1,2):
        for t in (210,220,230,240):
            fit=bottom(args.photos/f'{i}.jpg',i==2,t);edges.append(fit[0]|{'photo':i})
            if t==220:fits.append(fit)
    root=Path(__file__).resolve().parents[2]/'build'
    for name,xc,zc in [('nose5',(48+868+612+48)/4,6800+((260+180+632+765)/4-100+.28*394)/.72),
                       ('nose51b',428.5,7517.5)]:
        data[name]={side:mesh(root/name/'mesh'/(side+'MainGlass.stl'),sign*xc,zc) for side,sign in [('Port',-1),('Stbd',1)]}
    audit=json.loads((root/'nose51b'/'audit.json').read_text())
    for side in ('Port','Stbd'):
        assert abs(data['nose5'][side]['x']['bow_y'])<.01
        assert abs(data['nose51b'][side]['x']['bow_y']-audit['bow_y_mm'][side+'Main'])<.16
    args.output.mkdir(parents=True,exist_ok=False)
    chart(fits,data,args.output)
    (args.output/'results.json').write_text(json.dumps(dict(edges=edges,mesh_mm=data),indent=2),encoding='utf8')


if __name__=='__main__':main()
