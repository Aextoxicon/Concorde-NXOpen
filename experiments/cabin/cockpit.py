"""Nose-up visual study. Convex XZ footprints in model mm, not factory ordinates."""
from math import hypot


CUT_Y = -400.
PANES = {
    'VisorIn': ((14,5350),(210,5370),(357,5510),(410,7870),(14,7780)),
    'VisorMid': ((380,5540),(550,5770),(680,6090),(723,7950),(432,7870)),
    'VisorOut': ((704,6140),(838,6520),(1030,7760),(750,7940)),
    'Direct': ((783,8040),(1049,7880),(1106,8450),(819,8570)),
    'Quarter': ((838,8635),(1115,8520),(1144,9090),(1000,8970),(880,8780)),
}


def inset(points, distance):
    normals=[]
    for (x,z),(u,v) in zip(points,points[1:]+points[:1]):
        length=hypot(u-x,v-z)
        normals.append(((z-v)/length,(u-x)/length))
    result=[]
    for i,(x,z) in enumerate(points):
        a,b=normals[i-1]; c,d=normals[i]
        scale=distance/(1+a*c+b*d)
        result.append((x+(a+c)*scale,z+(b+d)*scale))
    return result


def profiles():
    for sign,side in ((-1,'Port'),(1,'Stbd')):
        for label,points in PANES.items():
            yield side+label,[(sign*x,z) for x,z in points[::sign]]


def names():
    return [key+role for key,_ in profiles() for role in ('Frame','Glass')]


def clip(part,points,label,keep=False):
    from windows import nx,gu,option,update
    targets=[body for body in part.Bodies if body.IsSolidBody]
    if len(targets)!=1:raise ValueError((label,'expected one target solid',len(targets)))
    target=targets[0]
    vertices=[nx.Point3d(float(x),CUT_Y,float(z)) for x,z in points]
    lines=[part.Curves.CreateLine(a,b) for a,b in zip(vertices,vertices[1:]+vertices[:1])]
    builder=part.Features.CreateExtrudeBuilder(None)
    try:
        section=part.Sections.CreateSection(.01,.0095,.5)
        rule=part.ScRuleFactory.CreateRuleBaseCurveDumb(lines)
        section.AddToSection([rule],lines[0],None,None,vertices[0],nx.Section.Mode.Create,False)
        builder.Section=section
        builder.Direction=part.Directions.CreateDirection(vertices[0],nx.Vector3d(0.,1.,0.),option)
        builder.Limits.StartExtend.Value.RightHandSide='0'
        builder.Limits.EndExtend.Value.RightHandSide='3000'
        boolean=gu.BooleanOperation.BooleanType
        builder.BooleanOperation.Type=boolean.Intersect if keep else boolean.Subtract
        builder.BooleanOperation.SetTargetBodies([target])
        builder.CommitFeature().SetName(label)
    finally:
        builder.Destroy()
    for line in lines:line.Blank()
    update()
    solids=[body for body in part.Bodies if body.IsSolidBody]
    if len(solids)!=1:raise ValueError((label,'expected one solid result',len(solids)))
    body=solids[0]
    return body


def openings(part):
    for key,points in profiles():
        clip(part,points,'Opening_'+key)
        print('Cut',key,flush=True)


def make(color):
    import build
    from windows import check
    for key,points in profiles():
        for role in ('Frame','Glass'):
            frame=role=='Frame'
            part=build.new(key+role)
            build.hull(part)
            outer=clip(part,inset(points,.6 if frame else 13.),'Outline',True)
            def inner(row):
                section=build.geo.fuselage(row)
                for pt in section[0]:pt[1]-=16 if frame else 8
                return section
            core=build.loft(part,map(inner,build.data['stations']),'InnerEnvelope')
            body=build.cut(part,outer,core,'SkinDepth')
            if frame:body=clip(part,inset(points,12.),'LightOpening')
            check(all(not f.GetFeatureErrorMessages() for f in part.Features),key+role)
            color(body,216 if frame else 211,0 if frame else 35)
            build.save(part)


def inspect(bodies,boxes):
    from windows import uf,check
    identity=[float(i%5==0) for i in range(16)]
    results={}
    for key,points in profiles():
        frame,glass=key+'Frame',key+'Glass'
        centre=tuple(sum(axis)/len(points) for axis in zip(*points))
        def sample(xz):
            x,z=xz
            origin=[float(x),CUT_Y,float(z)]
            belly=uf.Modeling.TraceARay(1,[bodies['Fuselage'].Tag],origin,[0.,-1.,0.],identity,0)[1]
            check(len(belly)==2,('Lower skin',key,xz,len(belly)))
            return [sorted(h.HitPoint[1] for h in uf.Modeling.TraceARay(
                1,[bodies[k].Tag],origin,[0.,1.,0.],identity,0)[1])
                for k in ('Fuselage',frame,glass)]
        for offset,expected in ((None,[0,0,2]),(6,[0,2,0]),(-4,[2,0,0])):
            loop=inset(points,offset) if offset is not None else []
            probes=[tuple((a+b)/2 for a,b in zip(v,w)) for v,w in zip(loop,loop[1:]+loop[:1])]
            for pos in probes or [centre]:
                hits=sample(pos)
                check(list(map(len,hits))==expected,(key,pos,hits))
                if offset is None:
                    depth=hits[2][1]-hits[2][0]
                    check(abs(depth-8)<.03,(key,depth))
                    results[key]=depth
        for role in (frame,glass):
            lo,hi=boxes[role]
            check((hi[0]<0 if key.startswith('Port') else lo[0]>0) and 5300<lo[2]<hi[2]<9150,role)
    return results
