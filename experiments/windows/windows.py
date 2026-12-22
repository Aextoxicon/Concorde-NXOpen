"""Optional window experiment, run only from a separate NX batch session."""
import math
import shutil
import sys
from pathlib import Path
import NXOpen as nx
import NXOpen.Features
import NXOpen.GeometricUtilities as gu
import NXOpen.UF

S = nx.Sketch
session = nx.Session.GetSession()
uf = nx.UF.UFSession.GetUFSession()
P = nx.Point3d
V = nx.Vector3d
option = nx.SmartObject.UpdateOption.WithinModeling


def check(ok, message):
    if not ok:
        raise RuntimeError(str(message))


def point(z, y):
    return P(0., float(y), float(z))


def constrain(obj, kind='NotSet'):
    g = S.ConstraintGeometry()
    g.Geometry = obj
    g.PointType = getattr(S.ConstraintPointType, kind)
    g.SplineDefiningPointIndex = 0
    return g


def dim(obj, kind='NotSet'):
    d = S.DimensionGeometry()
    d.Geometry = obj
    d.AssocType = getattr(S.AssocType, kind)
    d.AssocValue = 0
    return d


def hint(p):
    h = S.ConstraintGeometryHelp()
    h.Type = S.ConstraintGeometryHelpType.Point
    h.Point = p
    h.Parameter = 0.
    return h


def update():
    mark = session.SetUndoMark(nx.Session.MarkVisibility.Invisible, 'Window validation')
    check(session.UpdateManager.DoUpdate(mark) == 0, 'Update failed')


def parameters(part):
    mm = part.UnitCollection.FindObject('MilliMeter')
    values = dict(WindowWidth=122, WindowHeight=180, WindowRadius=48,
                  WindowY=580, ForwardZ=16000, AftZ=29200, WindowPitch=550)
    return {k: part.Expressions.CreateWithUnits(f'{k}={v}', mm) for k,v in values.items()}


def profile(part, params, station, prefix='Window'):
    z = params[station].Value
    y = params['WindowY'].Value
    a, b, r = params['WindowWidth'].Value/2, params['WindowHeight'].Value/2, params['WindowRadius'].Value
    check(0 < r < min(a,b), 'Corner radius out of range')
    mat = nx.Matrix3x3()
    mat.Xz, mat.Yy, mat.Zx = 1., 1., -1.
    cs = part.CoordinateSystems.CreateCoordinateSystem(point(0,0), mat, False)
    builder = part.Sketches.CreateSketchInPlaceBuilder2(S.Null)
    try:
        builder.Csystem = cs
        sk = builder.Commit()
    finally:
        builder.Destroy()
    sk.SetName(station + '_' + prefix)
    sk.Activate(S.ViewReorient.FalseValue)
    vertices = [(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r),(-a+r,-b),(a-r,-b)]
    vertices = [point(z+u,y+v) for u,v in vertices]
    curves = []
    for i, (su,sv) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        cn = point(z+su*(a-r), y+sv*(b-r))
        curves.append(part.Curves.CreateLine(vertices[i*2], vertices[i*2+1]))
        curves.append(part.Curves.CreateArc(cn, V(0.,0.,1.), V(0.,1.,0.), r, i*math.pi/2, (i+1)*math.pi/2))
    for c in curves:
        sk.AddGeometry(c, S.InferConstraintsOption.InferNoConstraints)
    for i,c in enumerate(curves):
        prev = curves[i-1]
        sk.CreateCoincidentConstraint(constrain(prev,'EndVertex'), constrain(c,'StartVertex'))
        sk.CreateTangentConstraint(constrain(prev), hint(vertices[i]), constrain(c), hint(vertices[i]))
    for i in (0,4):sk.CreateVerticalConstraint(constrain(curves[i]))
    for i in (2,6):sk.CreateHorizontalConstraint(constrain(curves[i]))
    for i in (3,5,7):sk.CreateEqualRadiusConstraint(constrain(curves[1]),constrain(curves[i]))
    sk.Update()
    drive = S.DimensionOption.CreateAsDriving
    def linear(typ,first,second,at,formula):
        d = sk.CreateDimension(typ, first, second, at, None, drive)
        d.AssociatedExpression.RightHandSide = formula
    hor,ver = S.ConstraintType.HorizontalDim,S.ConstraintType.VerticalDim
    start = lambda i: dim(curves[i],'StartPoint')
    linear(hor,start(4),start(0),point(z,y+b+110),prefix+'Width')
    linear(ver,start(6),start(2),point(z+a+140,y),prefix+'Height')
    rd = sk.CreateRadialDimension(dim(curves[1]),point(z+120,y+120),None,drive)
    rd.AssociatedExpression.RightHandSide = prefix+'Radius'
    linear(hor,dim(sk.OriginPoint,'StartPoint'),start(4),point(z/2,y+b+200),station+' - '+prefix+'Width/2')
    if y>b:
        linear(ver,dim(sk.OriginPoint,'StartPoint'),start(6),point(z-a-240,y/2),prefix+'Y - '+prefix+'Height/2')
    else:
        linear(ver,dim(sk.OriginPoint,'StartPoint'),start(2),point(z-a-240,y+b+100),prefix+'Y + '+prefix+'Height/2')
    sk.Update()
    sk.CalculateStatus()
    status,dof=sk.GetStatus()
    print('sketch',station,status,dof,'well',status==S.Status.WellConstrained,flush=True)
    check(status==S.Status.WellConstrained and dof==0,'Sketch not fully constrained')
    sk.Deactivate(S.ViewReorient.FalseValue,S.UpdateLevel.Model)
    return sk,curves


def extrude(part, sketch, curves, sign, name, intersect=False):
    body, = part.Bodies
    b = part.Features.CreateExtrudeBuilder(None)
    try:
        sec = part.Sections.CreateSection(.01,.0095,.5)
        rule = part.ScRuleFactory.CreateRuleBaseCurveDumb(curves)
        sec.AddToSection([rule],curves[0],None,None,curves[0].StartPoint,nx.Section.Mode.Create,False)
        b.Section = sec
        b.Direction = part.Directions.CreateDirection(point(0,0),V(float(sign),0.,0.),option)
        b.Limits.StartExtend.Value.RightHandSide='0'
        b.Limits.EndExtend.Value.RightHandSide='1800'
        b.BooleanOperation.Type = (gu.BooleanOperation.BooleanType.Intersect if intersect
                                   else gu.BooleanOperation.BooleanType.Subtract)
        b.BooleanOperation.SetTargetBodies([body])
        f=b.CommitFeature()
    finally:
        b.Destroy()
    f.SetName(name)
    sketch.Blank()
    return f


def verify_cut(f,params,station,sign,generated=None):
    faces = list(f.GetFaces()) if generated is None else generated
    print('cut faces',len(faces),[uf.Modeling.AskFaceType(a.Tag) for a in faces],flush=True)
    check(len(faces)==8,'Window must have 8 walls')
    boxes=[uf.ModlGeneral.AskBoundingBoxExact(a.Tag,0) for a in faces]
    low=[min(i[0][k] for i in boxes) for k in range(3)]
    high=[max(i[0][k]+i[2][k] for i in boxes) for k in range(3)]
    print('cut extents',low,high,flush=True)
    check(min(sign*low[0],sign*high[0])>1200,'Wrong side')
    for k,ctr,sz in [(1,'WindowY','WindowHeight'),(2,station,'WindowWidth')]:
        check(abs((high[k]+low[k])/2-params[ctr].Value)<.02 and abs(high[k]-low[k]-params[sz].Value)<.02,'Unexpected dimensions')
    for face in faces:
        links={uf.Modeling.AskFaceType(other.Tag) for edge in face.GetEdges() for other in edge.GetFaces()}
        check({43,65}<=links,'Wall does not connect outer and inner skins')


def center_plane(part):
    b = part.Features.CreateDatumPlaneBuilder(None)
    try:
        b.SetFixedDatumPlane(nx.Features.DatumPlaneBuilder.FixedType.Yz)
        plane = b.CommitFeature().DatumPlane
    finally:
        b.Destroy()
    plane.Blank()
    return plane


def mirror(part, seed, plane, name):
    b = part.Features.CreateMirrorBuilder(None)
    try:
        b.FeatureList.Add([seed])
        service = b.PatternService
        service.PatternType = gu.PatternDefinition.PatternEnum.Mirror
        definition = service.MirrorDefinition
        definition.PlaneOption = gu.MirrorPattern.PlaneOptions.Existing
        definition.ExistingPlane.Value = plane
        feature = b.CommitFeature()
    finally:
        b.Destroy()
    feature.SetName(name)
    return feature


def pattern(part, seed, name, count):
    param = part.Expressions.Create(f'{name}Count={count}')
    b = part.Features.CreatePatternFeatureBuilder(None)
    try:
        b.FeatureList.Add([seed])
        b.PatternMethod = nx.Features.PatternFeatureBuilder.PatternMethodOptions.Variational
        service = b.PatternService
        service.PatternType = gu.PatternDefinition.PatternEnum.Linear
        rect = service.RectangularDefinition
        rect.XDirection = part.Directions.CreateDirection(point(0,0), V(0.,0.,1.),option)
        rect.XSpacing.NCopies.RightHandSide = param.Name
        rect.XSpacing.PitchDistance.RightHandSide = 'WindowPitch'
        rect.YSpacing.NCopies.RightHandSide = '1'
        feature = b.CommitFeature()
    finally:
        b.Destroy()
    feature.SetName(name)
    update()
    print(name, 'faces', len(list(part.Bodies)[0].GetFaces()), flush=True)


def rows(part, params, first):
    plane = center_plane(part)
    for group, station, left, lc, rc in [('Forward','ForwardZ',first,21,21), ('Aft','AftZ',None,32,31)]:
        if left is None:
            sk,curves = profile(part,params,station)
            left = extrude(part,sk,curves,-1,'Left_'+group+'_Seed')
        body, = part.Bodies
        old = {f.Tag for f in body.GetFaces()}
        right = mirror(part,left,plane,'Right_'+group+'_Seed')
        update()
        new = [f for f in body.GetFaces() if f.Tag not in old and uf.Modeling.AskFaceType(f.Tag) in (16,22)]
        verify_cut(right,params,station,1,new)
        pattern(part,left,'Left'+group,lc)
        pattern(part,right,'Right'+group,rc)


def assemble(source, dest):
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
    import build
    folder=dest.parent
    build.path=lambda n: folder/('Concorde_Windows.prt' if n=='All' else 'CW_'+n+'.prt')
    roots=['Fuselage','Left','Right','Fin','L_Nacelle','R_Nacelle']
    for prefix in ('L_','R_'):
        children=[prefix+k for k in ('Intake','Cowling','Nozzle_1','Nozzle_2')]
        for name in children+(['Left','Right','Fin'] if prefix=='L_' else []):
            with (source.parent/('C43_'+name+'.prt')).open('rb') as src,build.path(name).open('xb') as dst:
                shutil.copyfileobj(src,dst)
        build.assembly(prefix+'Nacelle',children)
    build.assembly('All',roots)


def run():
    source,dest=map(lambda a:Path(a).resolve(),sys.argv[1:3])
    check(session.Parts.Work is None and not dest.exists() and source.is_file(),'Expected fresh batch session and output')
    part,st=session.Parts.OpenBaseDisplay(str(source))
    check(st.NumberUnloadedParts==0,'Load failed');st.Dispose()
    params=parameters(part)
    sk,curves=profile(part,params,'ForwardZ')
    first=extrude(part,sk,curves,-1,'Left_Forward_Seed')
    update();verify_cut(first,params,'ForwardZ',-1)
    for width,height,radius in [(132,192,50),(122,180,48)]:
        for k,val in [('WindowWidth',width),('WindowHeight',height),('WindowRadius',radius)]:
            params[k].RightHandSide=str(val)
        update();verify_cut(first,params,'ForwardZ',-1)
    if 'rows' in sys.argv:
        rows(part,params,first)
    part.SaveAs(str(dest)).Dispose()
    print('saved',dest)
    if 'assembly' in sys.argv:
        check(dest.name=='CW_Fuselage.prt' and 'rows' in sys.argv,'Wrong assembly configuration')
        assemble(source,dest)


if __name__=='__main__':run()
