"""Shaded illustrations of the measured NX occurrences. Requires NumPy and Pillow."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def select_scene(directory):
    global root, audit, meshes
    root=Path(directory).resolve()
    audit=json.loads((root/'audit.json').read_text())
    meshes={}


def render(w,h,center,span,sign,tilt=0,full=False,yaw=0):
    w*=2;h*=2
    depth=np.full((h,w),-1e9)
    img=np.full((h,w,3),[239,244,247],dtype='uint8')
    ids=np.zeros((h,w),dtype='int32')
    px=w/span
    sn,cs=np.sin(tilt),np.cos(tilt)
    sy,cy=np.sin(yaw),np.cos(yaw)
    for i,(key,item) in enumerate(audit['scene'].items(),1):
        name,dz=item[:2]
        nx_color=item[2] if len(item)>2 else None
        if not full and name not in ('Fuselage','Fin') and not name.endswith(('Glass','Panel','Frame')):continue
        lo,hi=audit['bounds'][key]
        if yaw:
            if lo[2]>14000:continue
        elif hi[2]<center[0]-span/2 or lo[2]>center[0]+span/2 or (not full and sign*lo[0]<0 and sign*hi[0]<0):continue
        if name not in meshes:
            meshes[name]=np.fromfile(root/'mesh'/(name+'.stl'),dtype='(3,)f4,(3,3)f4,u2',offset=84)['f1'].astype(float)
        m=meshes[name];qz=m[:,:,2]+dz-center[0];qx=sign*m[:,:,0]
        depth_axis=qx*cy-qz*sy
        q=np.stack([(qz*cy+qx*sy)*px+w/2,(center[1]-m[:,:,1]*cs+sn*depth_axis)*px+h/2,depth_axis*cs+sn*m[:,:,1]],axis=2)
        color=[164,193,213]
        if nx_color==129:color=[201,218,228]
        elif nx_color==216:color=[51,78,90]
        elif nx_color==211:color=[22,107,139]
        elif name.endswith('Frame'):color=[51,78,90]
        elif name.endswith('Glass'):color=[22,107,139]
        elif name.endswith('Panel'):color=[96,167,172]
        elif name in ('Fuselage','V5_Deck','V51_Deck','V5_Droop','V51_Droop','V5_AftFuselage','CM_L_Cowling_Cutaway'):
            color=[201,218,228]
        elif name=='Fin':color=[118,152,179]
        elif '_' in name:color=[99,135,152]
        norm=np.cross(m[:,1]-m[:,0],m[:,2]-m[:,0]);norm/=np.maximum(1e-12,np.linalg.norm(norm,axis=1))[:,None]
        norm*=np.sign(norm[:,0:1]*sign*cs*cy+sn*norm[:,1:2]-norm[:,2:3]*cs*sy);light=np.clip(norm@np.array([.6*sign,.72,-.33]),0,1)
        rgb=np.clip(np.array(color)*(.45+.57*light[:,None]),0,255).astype('uint8')
        bounds=np.c_[np.ceil(q[:,:,:2].min(1)),np.floor(q[:,:,:2].max(1))].astype(int);bounds[:,:2]=np.maximum(bounds[:,:2],0);bounds[:,2:]=np.minimum(bounds[:,2:],[w-1,h-1])
        for j in np.flatnonzero((bounds[:,2]>=bounds[:,0])&(bounds[:,3]>=bounds[:,1])):
            x0,y0,x1,y1=bounds[j];a,b,c=q[j];dx,dy,dz1=b-a;ex,ey,ez=c-a;det=dx*ey-dy*ex
            if abs(det)<1e-10:continue
            x=np.arange(x0,x1+1)-a[0];y=(np.arange(y0,y1+1)-a[1])[:,None];u=(x*ey-y*ex)/det;v=(y*dx-x*dy)/det
            d=a[2]+u*dz1+v*ez;sl=np.s_[y0:y1+1,x0:x1+1];mask=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)&(d>depth[sl])
            depth[sl][mask]=d[mask];img[sl][mask]=rgb[j];ids[sl][mask]=i
    edge=(ids!=np.roll(ids,1,0))|(ids!=np.roll(ids,1,1));img[edge]=[28,56,71]
    return Image.fromarray(img).resize((w//2,h//2),Image.Resampling.LANCZOS)


def overview():
    im=Image.new('RGB',(1800,1320),'#eff4f7');g=ImageDraw.Draw(im)

    def title(x,y,text,size=25,c='#18384d'):
        g.text((x,y),text,font=ImageFont.truetype('segoeuib.ttf',size),fill=c)

    g.rectangle((0,0,1800,90),fill='#153247');title(35,18,'CONCORDE    /    CABIN DETAIL',36,'white');title(1100,32,'105 WINDOWS  ·  6 DOORS',20,'#98d8d3')
    im.paste(render(1760,292,(30830,2100),65000,-1,0,True),(20,98))
    for x,label,z,width,sign in [(28,'01   PORT   /   FRONT',15400,3250,-1),(620,'02   PORT   /   MIDDLE',28100,3500,-1),(1212,'03   PORT   /   AFT EXIT',46600,3200,-1)]:
        title(x,405,label);im.paste(render(558,400,(z,620),width,sign),(x,462))
    for x,label,z,width,sign in [(28,'04   STARBOARD   /   SERVICE',15000,3050,1),(620,'05   FRAME   /   GLAZING',16000,395,-1),(1212,'06   STARBOARD   /   AFT EXIT',46600,3200,1)]:
        title(x,887,label);im.paste(render(558,300,(z,580),width,sign),(x,942))
    title(32,1268,'NX mesh projection   /   Experimental placement   /   Both sides shown nose-left   /   Illustrative colors',23)
    im.save(root/'cabin.png')


def nose():
    im=Image.new('RGB',(1500,1100),'#eff4f7');g=ImageDraw.Draw(im)
    g.rectangle((0,0,1500,74),fill='#153247')
    g.text((24,15),'CONCORDE    /    NOSE UP     •     VISOR + COCKPIT',font=ImageFont.truetype('segoeuib.ttf',30),fill='white')
    im.paste(render(1500,445,(8200,-180),16400,-1,0,True),(0,75))
    for x,label,yaw,tilt in [(12,'PORT   /   PROFILE',0,0),(758,'FORWARD   /   OBLIQUE',60,22)]:
        g.text((x+10,535),label,font=ImageFont.truetype('segoeuib.ttf',22),fill='#153247')
        im.paste(render(730,450,(7280,210),5500,-1,np.deg2rad(tilt),True,np.deg2rad(yaw)),(x,578))
    g.text((24,1045),'NX mesh   /   Image-based visual study   /   Not production dimensions',font=ImageFont.truetype('segoeui.ttf',23),fill='#153247')
    im.save(root/'nose.png')


if __name__=='__main__':
    select_scene(sys.argv[1])
    if 'cockpit' in audit:nose()
    else:overview()
