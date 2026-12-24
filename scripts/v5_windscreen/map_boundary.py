"""Map a detached-pane kink onto the current CAD window envelope as a proposal."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(root/'src'))
import shape,profiles,scale


def affine_map(src,dst,p):
    coef=np.linalg.lstsq(np.c_[src,np.ones(len(src))],dst,rcond=None)[0]
    return np.r_[p,1.]@coef


def similarity_map(src,dst,p):
    sc=src.mean(0);dc=dst.mean(0);x=src-sc;y=dst-dc
    u,s,vt=np.linalg.svd(x.T@y);rot=u@vt
    if np.linalg.det(rot)<0:
        u[:,-1]*=-1;rot=u@vt
    scale_factor=float(s.sum()/(x*x).sum())
    pred=x@rot*scale_factor+dc
    point=(p-sc)@rot*scale_factor+dc
    rms=float(np.sqrt(np.mean(np.sum((pred-dst)**2,axis=1))))
    return point,rms


def model_corners(rows):
    e,c,b,a=shape.curved_front(1)
    return np.array([[a[0],shape.deck_top_y(*a,rows,profiles.fuselage)],
                     [b[0],shape.deck_top_y(*b,rows,profiles.fuselage)],
                     [c[0],shape.deck_top_y(*c,rows,profiles.fuselage)],
                     [e[0],shape.deck_top_y(*e,rows,profiles.fuselage)]])


def solve_z(x,target,rows):
    samples=[]
    for z in range(6400,8501,25):
        try:y=shape.deck_top_y(x,z,rows,profiles.fuselage)
        except ValueError:continue
        samples.append((z,y-target))
    pair=next(((p,q) for p,q in zip(samples,samples[1:]) if p[1]==0 or p[1]*q[1]<0),None)
    if not pair:return None
    lo,hi=pair[0][0],pair[1][0]
    flo=pair[0][1]
    for _ in range(45):
        mid=(lo+hi)/2;fm=shape.deck_top_y(x,mid,rows,profiles.fuselage)-target
        if flo*fm<=0:hi=mid
        else:lo=mid;flo=fm
    return (lo+hi)/2


def fit(photo,threshold,rows):
    p=scale.corners(photo,False,threshold)
    src=p[[0,1,2,4]]
    target=model_corners(rows)
    e,c=target[3],target[2]
    similar,similar_rms=similarity_map(src,target,p[3])
    maps={'similarity':(similar,similar_rms),'affine':(affine_map(src,target,p[3]),None),
          'homography':(scale.project(src,target,p[3]),None)}
    out={}
    chord=c-e
    for name,(xy,fit_rms) in maps.items():
        z=solve_z(float(xy[0]),float(xy[1]),rows)
        if z is None:raise ValueError((name,threshold,xy.tolist()))
        xz=np.array([xy[0],z])
        # Compare the projected kink with the lower E-C line in the same X/Y view.
        ec=np.array([c[0]-e[0],c[1]-e[1]])
        da=np.array([xz[0]-e[0],xy[1]-e[1]])
        out[name]=dict(image_D_px=p[3].tolist(),target_XY_mm=xy.tolist(),target_XZ_mm=xz.tolist(),
                       along_lower_chord=float(da@ec/(ec@ec)),
                       normal_offset_mm=float((ec[0]*da[1]-ec[1]*da[0])/np.linalg.norm(ec)),
                       solved_deck_y_mm=float(shape.deck_top_y(xz[0],xz[1],rows,profiles.fuselage)),
                       corner_fit_rms_mm=fit_rms)
    return out


def draw(rows,out):
    im=Image.new('RGB',(1520,760),'#f4f7f9');d=ImageDraw.Draw(im)
    navy='#153448';teal='#00786e';amber='#b45a2d'
    def text(x,y,s,size=23,color=navy):d.text((x,y),s,font=ImageFont.truetype('msyh.ttc',size),fill=color)
    d.rectangle((0,0,1280,78),fill=navy);text(32,16,'CONCORDE   /   Kink registration into the V5 nose',31,'white')
    candidates=[('Similarity',rows['similarity']),('Affine',rows['affine']),('4-point homography',rows['homography'])]
    for i,(method,item) in enumerate(candidates):
        x0=42+i*500;y0=270
        text(x0,y0-130,method,24,teal if i==0 else amber)
        text(x0,y0-90,'D model X %.1f mm / Z %.1f mm'%(item['target_XZ_mm'][0],item['target_XZ_mm'][1]),20)
        text(x0,y0-58,'along %.3f / normal %.1f mm'%(item['along_lower_chord'],item['normal_offset_mm']),20)
        if item['corner_fit_rms_mm'] is not None:text(x0,y0-26,'4-corner RMS %.1f mm'%item['corner_fit_rms_mm'],18)
        text(x0,y0+8,'Photo D %.1f, %.1f px'%(item['image_D_px'][0],item['image_D_px'][1]),18)
    text(32,560,'Registration methods disagree because the detached image is oblique and the CAD envelope is a proposal.',21,amber)
    text(32,610,'Treat the resulting D positions as an outline range, not a measured installation coordinate.',21)
    im.save(out)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('photo',type=Path);parser.add_argument('out',type=Path)
    args=parser.parse_args();rows=profiles.load()['stations']
    results={str(t):fit(args.photo,t,rows) for t in (210,220,230,240)}
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/'boundary-map.json').write_text(json.dumps(dict(model_corners_mm=model_corners(rows).tolist(),fits=results,
        status='CAD_PROPOSAL; image-to-model registration sensitivity, not a factory datum'),indent=2),encoding='utf8')
    draw(results['220'],args.out/'boundary-map.png')


if __name__=='__main__':main()
