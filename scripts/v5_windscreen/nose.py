"""Independent NX batch journal: local nose, fixed cockpit and exposed glazing."""
import json
import sys
from pathlib import Path

here=Path(__file__).resolve().parent
repo=here.parents[1]
sys.path[:0]=[str(here),str(repo/'experiments/cabin'),str(repo/'experiments/windows'),str(repo/'src')]
import build, cockpit, shape
from windows import nx,gu,option,check,update,session

out=Path(sys.argv[1]).resolve()
curved='curved' in sys.argv[2:]
five='five' in sys.argv[2:]
prefix='V51_' if curved else 'V5_'
FRAME_OUTSET=20.
SEAT_OUTSET=35. if curved else 25.
build.path=lambda key:out/(prefix+key+'.prt')
plane_residuals={}


def finish(part,index,alpha=0):
    update()
    solids=[body for body in part.Bodies if body.IsSolidBody]
    check(len(solids)==1 and all(not f.GetFeatureErrorMessages() for f in part.Features),part.FullPath)
    body=solids[0]
    mod=session.DisplayManager.NewDisplayModification()
    try:
        mod.ApplyToAllFaces=True
        mod.NewColor=index
        mod.NewTranslucency=alpha
        mod.Apply([body])
    finally:mod.Dispose()
    build.save(part,False)


def prism(part,points,depth,name,cut=False,axis=None):
    pts=[nx.Point3d(*map(float,p)) for p in points]
    lines=[part.Curves.CreateLine(a,b) for a,b in zip(pts,pts[1:]+pts[:1])]
    b=part.Features.CreateExtrudeBuilder(None)
    try:
        sec=part.Sections.CreateSection(.01,.0095,.5)
        rule=part.ScRuleFactory.CreateRuleBaseCurveDumb(lines)
        sec.AddToSection([rule],lines[0],None,None,pts[0],nx.Section.Mode.Create,False)
        b.Section=sec
        axis=(0.,1.,0.) if axis is None else axis
        sign=1. if depth>0 else -1.
        b.Direction=part.Directions.CreateDirection(pts[0],nx.Vector3d(axis[0]*sign,axis[1]*sign,axis[2]*sign),option)
        b.Limits.StartExtend.Value.RightHandSide='0'
        b.Limits.EndExtend.Value.RightHandSide=str(abs(depth))
        if cut:
            target,=part.Bodies
            b.BooleanOperation.Type=gu.BooleanOperation.BooleanType.Subtract
            b.BooleanOperation.SetTargetBodies([target])
        feature=b.CommitFeature();feature.SetName(name)
        bodies=list(feature.GetBodies())
    finally:b.Destroy()
    for line in lines:line.Blank()
    update()
    return bodies[0] if bodies else None


def panes():
    for sign,side in ((-1,'Port'),(1,'Stbd')):
        main=shape.front5(sign,build.data['stations'],build.geo.fuselage) if five else (shape.curved_front(sign) if curved else shape.front(sign))
        yield side+'Main',main
    for key,points in cockpit.profiles():
        if curved and key.endswith('Direct'):
            points=[(x,z-115 if z==7880 else z) for x,z in points]
        if key.endswith(('Direct','Quarter')):yield key,points


def mould(p,dy=0,smooth=True,sag_outline=None,sag_mm=0,rows=None,front=6650,rear=shape.REAR,
          profile=None,flatten_regions=None,blend_mm=30.):
    rows=build.data['stations'] if rows is None else rows
    source_profile=build.geo.fuselage if profile is None else profile
    if not smooth or sag_outline is not None:
        def adjusted(row):
            sections=source_profile(row)
            span=shape.span_at_z(sag_outline,row[0]) if sag_outline is not None and sag_mm else None
            for point in sections[0]:
                point[1]+=dy
                if span and span[0]<=point[0]<=span[1]:
                    u=(point[0]-span[0])/(span[1]-span[0])
                    point[1]+=sag_mm*4*u*(1-u)
            return sections
        return build.loft(p,shape.sections(rows,adjusted,False),'BaseSkin')
    return build.loft(p,shape.deck_sections(rows,source_profile,dy,smooth=True,front=front,rear=rear,
                                            flatten_regions=flatten_regions,blend_mm=blend_mm),'CockpitEnvelope')


def layer(p,outline,level,depth,smooth=True,sag_outline=None,sag_mm=0):
    mould(p,level,smooth,sag_outline,sag_mm)
    outer=cockpit.clip(p,outline,'Outline',True)
    core=mould(p,level-depth,smooth,sag_outline,sag_mm)
    build.cut(p,outer,core,'Depth')


def flat_frame(p,points,plane):
    a,b,c=plane
    outer=cockpit.inset(points,-FRAME_OUTSET)
    inner=cockpit.inset(points,20)
    outer_body=prism(p,[(x,a*x+b*z+c+2,z) for x,z in outer],-20,'FlatFrameOuter')
    inner_tool=prism(p,[(x,a*x+b*z+c+3,z) for x,z in inner],-22,'FlatFrameInnerTool')
    build.cut(p,outer_body,inner_tool,'FlatMainFrame')


def glass_set():
    for key,points in panes():
        for frame in (True,False):
            p=build.new(key+('Frame' if frame else 'Glass'))
            outline=cockpit.inset(points,-FRAME_OUTSET if frame else 25)
            if key.endswith('Main') and not curved:
                a,b,c,residual=shape.window_plane(points,build.data['stations'],build.geo.fuselage,True)
                plane_residuals[key]=residual
                if frame:flat_frame(p,points,(a,b,c))
                else:prism(p,[(x,a*x+b*z+c-1,z) for x,z in outline],-10,'FlatMainPane')
            elif key.endswith('Main'):
                layer(p,outline,2 if frame else -1,20 if frame else 10,smooth=True)
            else:
                layer(p,outline,2 if frame else -1,16 if frame else 8,smooth=True)
            if frame and not (key.endswith('Main') and not curved):cockpit.clip(p,cockpit.inset(points,20),'Opening')
            finish(p,216 if frame else 211,0 if frame else 32)
    p=build.new('Mullion')
    if curved:
        layer(p,[(-34,7020),(34,7020),(28,7760),(-28,7760)],10,9,smooth=True)
    else:
        loop=[(-35,6980),(35,6980),(35,7760),(-35,7760)]
        a,b,c,residual=shape.window_plane(shape.front5(1,build.data['stations'],build.geo.fuselage),
                                           build.data['stations'],build.geo.fuselage,True)
        prism(p,[(x,a*x+b*z+c+1,z) for x,z in loop],-12,'PlaneCentrePost',axis=(-a,1.,-b))
    finish(p,216)


def hull(moving):
    p=build.new('Droop' if moving else 'Deck')
    if moving:
        body=build.loft(p,shape.sections(build.data['stations'],build.geo.fuselage,True),'NoseSections')
    elif five:
        rows=build.data['stations']
        body=mould(p,rows=rows,front=6650,rear=shape.REAR)
    elif curved:
        body=mould(p)
    else:
        body=build.loft(p,shape.sections(build.data['stations'],build.geo.fuselage,False),'NoseSections')
    block=p.Features.CreateBlockFeatureBuilder(nx.Features.Block.Null)
    try:
        z=shape.PIVOT[0]-shape.SEAM if moving else shape.PIVOT[0]-2000
        block.SetOriginAndLengths(nx.Point3d(-2000.,-3000.,z),'4000','6000','2000')
        tool=block.CommitFeature().GetBodies()[0]
    finally:block.Destroy()
    build.cut(p,body,tool,'JointPlane')
    if moving or (not curved and not five):
        for sign,label in ((-1,'Port'),(1,'Stbd')):
            coords=((0,-100),(sign*1800,-100),(sign*1800,11000),(0,11000))
            prism(p,[(x,shape.roof(x,z,moving),z) for x,z in coords],5000,'Brow'+label,True)
    if not moving:
        for key,points in panes():
            print('Opening',key,flush=True)
            opening=cockpit.inset(points,-SEAT_OUTSET) if five else points
            cockpit.clip(p,opening,'Seat'+key)
    finish(p,129)


if __name__=='__main__':
    check(session.Parts.Work is None,'Use batch NX')
    out.mkdir(parents=True,exist_ok=True)
    if sys.argv[2]=='panes':
        glass_set()
        if plane_residuals:(out/'pane-plane-fit.json').write_text(json.dumps(plane_residuals,indent=2),encoding='utf8')
    elif sys.argv[2]=='body':
        hull(True);hull(False)
        build.assembly('Nose5',['Droop','Deck','Mullion']+[k+r for k,_ in panes() for r in ('Frame','Glass')])
        if plane_residuals:(out/'deck-plane-fit.json').write_text(json.dumps(plane_residuals,indent=2),encoding='utf8')
    else:raise ValueError(sys.argv[2])
