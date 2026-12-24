"""NXOpen batch journal: regenerate all V4.3 parts in an empty directory."""
import sys
from pathlib import Path

import NXOpen as nx
import NXOpen.Features
import NXOpen.UF

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profiles as geo

session = nx.Session.GetSession()
uf = nx.UF.UFSession.GetUFSession()
data = geo.load()
output = Path(sys.argv[1]).resolve()
main_name = 'Concorde_V4_3'


def path(name):
    return output / ((name if name == main_name else 'C43_' + name) + '.prt')


def new(name):
    if path(name).exists():
        raise FileExistsError(path(name))
    return session.Parts.NewDisplay(str(path(name)), nx.Part.Units.Millimeters)


def save(part, solid=True):
    if solid:
        bodies = [body for body in part.Bodies if body.IsSolidBody]
        if len(bodies) != 1:
            raise ValueError((part.FullPath, len(bodies)))
    part.ModelingViews.WorkView.Fit()
    part.Save(nx.BasePart.SaveComponents.FalseValue, nx.BasePart.CloseAfterSave.FalseValue).Dispose()
    print('Saved', Path(part.FullPath).name, flush=True)


def spline(part, points, periodic):
    constraints = []
    for point in points:
        item = nx.UF.Curve.PtSlopeCrvatr()
        item.Point = list(map(float, point))
        item.SlopeType = item.CrvatrType = -1
        constraints.append(item)
    tag = uf.Curve.CreateSplineThruPts(3, int(periodic), len(points), constraints, None, 1)
    return next(c for c in part.Curves if c.Tag == tag)


def loft(part, rows, label):
    builder = part.Features.CreateThroughCurvesBuilder(nx.Features.ThroughCurves.Null)
    curves, sections = [], []
    try:
        builder.BodyPreference = builder.BodyPreferenceTypes.Solid
        for row in rows:
            group = [spline(part, pts, len(row) == 1) for pts in row]
            curves.extend(group)
            sec = part.Sections.CreateSection(.01, .0095, .5)
            sec.SetAllowedEntityTypes(nx.Section.AllowTypes.OnlyCurves)
            rule = part.ScRuleFactory.CreateRuleBaseCurveDumb(group)
            start = nx.Point3d(*map(float, row[0][0]))
            sec.AddToSection([rule], group[0], None, None, start, nx.Section.Mode.Create, False)
            builder.SectionsList.Append(sec)
            sections.append(sec)
        builder.Alignment.SetSections(sections)
        feature = builder.CommitFeature()
    finally:
        builder.Destroy()
    feature.SetName(label)
    for curve in curves:
        curve.Blank()
    body, = feature.GetBodies()
    if not body.IsSolidBody:
        raise ValueError(label)
    return body


def cut(part, body, tool, label):
    features, _, _ = part.Features.CreateSubtractFeature(body, False, [tool], False, False)
    feature, = features
    feature.SetName(label)
    solids = [candidate for candidate in part.Bodies if candidate.IsSolidBody]
    if len(solids) != 1:
        raise ValueError((label, len(solids)))
    result = solids[0]
    if not result.IsSolidBody:
        raise ValueError(label)
    return result


def hull(part):
    return loft(part, map(geo.fuselage, data['stations']), 'ContinuousOuterMouldLine')


def wing(part, sign, label):
    return loft(part, (geo.wing(r, sign) for r in data['wing']), label)


def airframe():
    part = new('Fuselage')
    body = hull(part)
    shell = part.Features.CreateShellBuilder(nx.Features.Feature.Null)
    try:
        shell.Tolerance = .01
        shell.Body = body
        shell.DefaultThickness.RightHandSide = str(data['shell_mm'])
        shell.CommitFeature().SetName('One_cavity_1_4mm')
    finally:
        shell.Destroy()
    save(part)
    for name, sign in [('Left', -1), ('Right', 1), ('Fin', None)]:
        part = new(name)
        body = (loft(part, map(geo.fin, data['fin']), 'Ogive') if sign is None
                else wing(part, sign, name))
        cut(part, body, hull(part), 'Trim_to_continuous_hull')
        save(part)


def pod(part, sign, intake):
    rows = ([geo.half(sign, 1, r), geo.half(sign, -1, r)[::-1]] for r in data['pods'])
    body = loft(part, rows, 'Common_pod')
    block = part.Features.CreateBlockFeatureBuilder(nx.Features.Block.Null)
    try:
        origin = nx.Point3d(-12000., -6000., 39000. if intake else 13000.)
        block.SetOriginAndLengths(origin, '24000', '12000', '26000')
        tool = block.CommitFeature()
    finally:
        block.Destroy()
    tool.SetName('Station_39000')
    body = cut(part, body, tool.GetBodies()[0], 'Split_at_39000')
    if intake:
        for side in (1, -1):
            duct = [geo.ring(sign*(5000+side*dx), [z,w,b,t,k]) for z,dx,w,b,t,k in data['ducts']]
            body = cut(part, body, loft(part, duct, 'Duct'), 'Intake_bore')
    return body


def nozzle(part, sign, side):
    stations = (45100,45130,45165,45230,45400,45750,46200,46700,47150,47550)
    rows = (geo.tailpipe(sign, side, z) for z in stations)
    body = loft(part, rows, 'Half_cowl_to_circle')
    liner = (geo.ring(sign*(5000+side*665), row) for row in data['bores'])
    return cut(part, body, loft(part, liner, 'Inner_liner'), 'Exit')


def assembly(name, children):
    part = new(name)
    rotation = nx.Matrix3x3()
    rotation.Xx = rotation.Yy = rotation.Zz = 1.
    for child in children:
        c, status = part.ComponentAssembly.AddComponent(
            str(path(child)), 'Entire Part', child, nx.Point3d(0., 0., 0.), rotation, -1)
        try:
            if not c or status.NumberUnloadedParts:
                raise RuntimeError('Could not load ' + child)
        finally:
            status.Dispose()
    save(part, solid=False)


def build():
    if session.Parts.Work is not None or session.Parts.Display is not None:
        raise RuntimeError('Start a separate NX batch session')
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise FileExistsError('Output directory must be empty')
    airframe()
    for prefix, sign in [('L_', -1), ('R_', 1)]:
        children = []
        for kind in ('Intake', 'Cowling', 'Nozzle_1', 'Nozzle_2'):
            children.append(prefix + kind)
            part = new(children[-1])
            if kind.startswith('Nozzle'):
                body = nozzle(part, sign, 1 if kind == 'Nozzle_1' else -1)
            else:
                body = pod(part, sign, kind == 'Intake')
            cut(part, body, wing(part, sign, 'Wing_envelope'), 'Saddle')
            save(part)
        assembly(prefix + 'Nacelle', children)
    assembly(main_name, ['Fuselage', 'Left', 'Right', 'Fin', 'L_Nacelle', 'R_Nacelle'])


if __name__ == '__main__':
    build()
