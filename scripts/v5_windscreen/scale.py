"""Check single-scale transfer, four-point registration and projected lengths."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
import profiles


def line(x,y,swap=False):
    m,b=np.polyfit(x,y,1)
    return np.array([1,-m,-b] if swap else [-m,1,-b])


def corners(photo,flip,t):
    im=np.asarray(Image.open(photo).convert('L'))
    if im.shape!=(579,1200):raise ValueError('Expected 1200x579 original')
    mask=(im[:,::-1] if flip else im)<t
    y=np.arange(110,345);x=np.arange(455,756)
    edges=[line(x,mask[:,x].argmax(0)),line(y,1199-mask[y,::-1].argmax(1),True)]
    for x in (np.arange(600,788),np.arange(395,526)):
        edges.append(line(x,578-mask[::-1,x].argmax(0)))
    edges.append(line(y,mask[y].argmax(1),True))
    pts=np.cross(np.roll(edges,1,axis=0),edges)
    return pts[:,:2]/pts[:,2:]


def project(p,q,x):
    rows=[]
    for (a,b),(u,v) in zip(p,q):
        rows.extend([[a,b,1,0,0,0,-a*u,-b*u],[0,0,0,a,b,1,-a*v,-b*v]])
    h=np.append(np.linalg.solve(rows,q.ravel()),1).reshape(3,3)
    r=h@[*x,1]
    return r[:2]/r[2]


def knee_ratio(points):
    c,d,e=points[2:]
    v,w=c-e,d-e
    return dict(along_EC=float((w@v)/(v@v)),offset_over_EC=float(abs(v[0]*w[1]-v[1]*w[0])/(v@v)))


def transfer(a,b):
    # A,B,C,E are registration points; D is the held-out lower kink.
    dist=np.linalg.norm
    def axes(p):
        v=p[1]-p[0]
        return np.array([v,[-v[1],v[0]]]).T
    simple=b[0]+axes(b)@np.linalg.solve(axes(a),a[3]-a[0])
    i=[0,1,2,4];warped=project(a[i],b[i],a[3])
    return {'two_point_error_px':float(dist(simple-b[3])),
            'four_point_error_px':float(dist(warped-b[3])),
            'ratios':[knee_ratio(a),knee_ratio(b)],
            'edge_scales':(dist(np.roll(b,-1,axis=0)-b,axis=1)/dist(np.roll(a,-1,axis=0)-a,axis=1)).tolist(),
            'knee_xy':b[3].tolist(),'two_point_xy':simple.tolist(),'four_point_xy':warped.tolist()}


def model(path):
    v=np.fromfile(path,dtype='(3,)f4,(3,3)f4,u2',offset=84)['f1'].reshape(-1,3).astype(float)
    outer={}
    for x,y,z in v:outer[x,z]=max(y,outer.get((x,z),-np.inf))
    if len(outer)!=4:raise ValueError('Use V5.0 planar glass')
    p=np.array([[x,y,z] for (x,z),y in outer.items()]);c=p.mean(0)
    p=p[np.argsort(np.arctan2(p[:,1]-c[1],p[:,0]-c[0]))]
    p=np.roll(p,-np.argmin(p[:,2]),axis=0)
    delta=np.roll(p,-1,axis=0)-p
    length=np.linalg.norm(delta,axis=1);image=np.linalg.norm(delta[:,:2],axis=1)
    scale=length[0]/image[0];est=image*scale
    return dict(xy=p[:,:2].tolist(),true_mm=length.tolist(),estimated_mm=est.tolist(),error_pct=((est/length-1)*100).tolist())


def draw(out,r,a):
    im=Image.new('RGB',(1540,1020),'#f4f7f9');g=ImageDraw.Draw(im)
    navy='#153448';teal='#00786e';red='#b74e26'
    def label(x,y,t,size=24,color=navy):g.text((x,y),t,font=ImageFont.truetype('msyh.ttc',size),fill=color)
    g.rectangle((0,0,1540,86),fill=navy);label(38,17,'CONCORDE   /   一把比例尺能量完整块风挡吗？',36,'white')
    label(40,108,'01    已知答案的试验：用 V5.0 右主片下边定标，再从正视图反算其余边长',28)
    m=r['model'];xy=np.array(m['xy']);pts=[tuple(p) for p in (xy-[70,750])*[.64,-.64]+[88,177]]
    g.polygon(pts,fill='#c1e3e6',outline=navy,width=4);g.line(pts[:2],fill=teal,width=9)
    for pt,letter in zip(pts,'ABCD'):label(pt[0]-13,pt[1]+(5 if letter in 'AB' else -40),letter,25)
    for x,h in zip([663,845,1070,1305],['边','三维实长','按图估长','相对误差']):label(x,186,h)
    for i,name in enumerate(['AB 下边','BC 外侧','CD 上边','DA 内侧']):
        y=254+61*i;g.line((652,y-12,1480,y-12),fill='#c6d4dc')
        for j,(x,h) in enumerate(zip([663,845,1070,1305],[name,'%.1f mm'%m['true_mm'][i],'%.1f mm'%m['estimated_mm'][i],('定标边' if i==0 else '%+.1f%%'%m['error_pct'][i])])):label(x,y,h,24,teal if not i else red if j==3 else navy)
    label(42,576,'02    同一拆件的正反照片：不用折点 D 定标，比较预测 D 的位置误差',28)
    poly=[tuple(p) for p in (a-[350,20])*.52+[118,647]];g.polygon(poly,fill='#c1e3e6',outline=navy,width=3)
    for i,(x,y) in enumerate(poly):label(x-11,y+(-34 if i<2 else 1),'ABCDE'[i],22,red if i==3 else navy)
    t=r['photos']['220'];label(510,670,'方法                                        折点定位误差（图 2）',24)
    for i,(tag,v) in enumerate([('两点：统一缩放、旋转、平移',t['two_point_error_px']),('四点：平面透视配准',t['four_point_error_px'])]):
        y=747+i*70;label(510,y,tag,25);label(967,y,'%.1f px'%v,27,teal if i else red)
    label(510,874,'沿 E → C 投影，D 约在 43%–44% 处，偏离弦线约为弦长的 5.7%–5.8%。',21)
    label(510,918,'像素对齐不是毫米标定；两张图均没有已知长度的实物标尺。',22)
    c=r['conditional_catalog_scale']
    label(42,956,'条件试算：1240mm=E–C时，D沿弦 %.0f–%.0fmm、偏移 %.0f–%.0fmm；尺寸端点未确认。'%(c['knee_along_chord_mm_range'][0],c['knee_along_chord_mm_range'][1],c['knee_offset_mm_range'][0],c['knee_offset_mm_range'][1]),18)
    label(42,990,'上图为模型正投影，下图为拆件轮廓拟合。字母在各自实验内编号。',19)
    im.save(out/'scale.png')


def main():
    cli=argparse.ArgumentParser();cli.add_argument('photos',type=Path);cli.add_argument('out',type=Path);args=cli.parse_args()
    data={'photos':{},'model':model(Path(__file__).resolve().parents[2]/'build/nose5/mesh/StbdMainGlass.stl')}
    for t in (210,220,230,240):
        a,b=[corners(args.photos/f'{i}.jpg',i==2,t) for i in (1,2)]
        data['photos'][str(t)]=transfer(a,b)
        if t==220:sample=a;data['corners_px']=[a.tolist(),b.tolist()]
    ratios=[ratio for photo in data['photos'].values() for ratio in photo['ratios']]
    anchor=1240.
    along=[anchor*r['along_EC'] for r in ratios]
    offset=[anchor*r['offset_over_EC'] for r in ratios]
    data['conditional_catalog_scale']={
        'anchor_mm':anchor,
        'assumption':'Bonhams 124 cm width maps to detached-pane lower outer chord E-C; datum unverified',
        'knee_along_chord_mm_range':[min(along),max(along)],
        'knee_offset_mm_range':[min(offset),max(offset)],
        'status':'CAD_PROPOSAL; conditional scenario, not a measured installed dimension'
    }
    fuselage_width_mm=2*next(r[1] for r in profiles.load()['stations'] if r[0]==7800)
    photo_pair_ratio=138/180
    data['scale_cross_check']={
        'class':'INFERENCE',
        'photo_front_pair_width_ratio':photo_pair_ratio,
        'photo_ratio_local_fuselage_width_mm':fuselage_width_mm,
        'photo_conditional_pair_span_mm':fuselage_width_mm*photo_pair_ratio,
        'two_single_panels_at_catalog_width_mm':2*anchor,
        'catalog_chord_pair_over_photo_ratio_estimate':2*anchor/(fuselage_width_mm*photo_pair_ratio),
        'notes':'Maps catalogue width directly to transverse lower E-C chord on each pane; conflicts with image and current cross-section, so this mapping is not accepted as a calibration.'
    }
    args.out.mkdir(parents=True,exist_ok=False)
    draw(args.out,data,sample)
    (args.out/'scale.json').write_text(json.dumps(data,indent=2),encoding='utf8')


if __name__=='__main__':main()
