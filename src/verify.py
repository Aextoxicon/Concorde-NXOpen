"""Reopen the assembly in a second NX process and compare to frozen measurements."""
import csv
import itertools
import json
import math
import sys
from pathlib import Path

import NXOpen as nx
import NXOpen.UF

tests = Path(__file__).resolve().parents[1] / 'tests'
baseline = json.loads((tests / 'baseline.json').read_text(encoding='utf-8'))
output = Path(sys.argv[1]).resolve()
session = nx.Session.GetSession()
uf = nx.UF.UFSession.GetUFSession()
model = uf.Modeling


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def points(edge, count):
    ev = uf.Eval
    handle = ev.Initialize(edge.Tag)
    try:
        a, b = ev.AskLimits(handle)
        return [list(ev.EvaluateUnitVectors(handle, a+(b-a)*i/count)[0]) for i in range(count+1)]
    finally:
        if hasattr(ev, 'Free'):
            ev.Free(handle)


def collect(part):
    expected = baseline['parts']
    bodies, metrics = {}, {}
    children = part.ComponentAssembly.RootComponent.GetChildren()
    require({c.Name for c in children} == {'LEFT','RIGHT','FIN','FUSELAGE','L_NACELLE','R_NACELLE'}, 'Unexpected root')
    require(len(children) == 6, 'Incorrect root count')
    for top in children:
        top.Prototype.LoadThisPartFully()
        branch = top.GetChildren()
        if top.Name.endswith('_NACELLE'):
            require(len(branch) == 4, top.Name)
            require(Path(top.Prototype.FullPath).resolve() == output / ('C43_' + top.Name + '.prt'), top.Name)
        else:
            require(not branch, top.Name)
        for c in branch or [top]:
            obj = c.Prototype
            obj.LoadThisPartFully()
            path = Path(obj.FullPath).resolve()
            name = path.stem[4:]
            ref = expected[name]
            require(path == output / ref['file'] and name not in bodies, str(path))
            require(not c.IsSuppressed and not top.IsSuppressed, name)
            if branch:
                require(name.startswith(top.Name[:2]), name)
            solid, = obj.Bodies
            require(solid.IsSolidBody and all(not f.Suppressed for f in obj.Features), name)
            body = c.FindOccurrence(solid)
            require(body is not None and body.IsOccurrence, name)
            bodies[name] = body
            low, _, size = uf.ModlGeneral.AskBoundingBoxExact(body.Tag, 0)
            types = sorted(model.AskFaceType(f.Tag) for f in body.GetFaces())
            features = [f.FeatureType for f in obj.Features]
            require(types == sorted(ref['faces']) and features == ref['features'], name + ': topology')
            delta = max(abs(a-b) for a,b in zip(list(low)+list(size), ref['min_mm']+ref['size_mm']))
            require(delta < .05, f'{name}: box deviation {delta} mm')
            metrics[name] = dict(min_mm=low, size_mm=size, box_error_mm=delta, faces=types, features=features)
    require(bodies.keys() == expected.keys(), 'Incomplete assembly')
    return bodies, metrics


def check_pairs(part, bodies):
    contacts = []
    for a, b in itertools.combinations(sorted(bodies), 2):
        check = part.AnalysisManager.CreateSimpleInterferenceObject()
        try:
            check.InterferenceType = check.InterferenceMethod.InterferenceSolid
            for selector, key in [(check.FirstBody, a), (check.SecondBody, b)]:
                selector.SetValue(bodies[key], None, nx.Point3d(0., 0., 0.))
            result = check.PerformCheck()
            if result == check.Result.OnlyEdgesOrFacesInterfere:
                contacts.append([a, b])
            else:
                require(result == check.Result.NoInterference, f'{a}/{b}: clash or unknown {result}')
        finally:
            check.Destroy()
    require(contacts == baseline['contacts'], f'Contact graph changed: {contacts}')
    return contacts


def root_samples(body, fin):
    edges = []
    for edge in body.GetEdges():
        xyz = points(edge, 10)
        if max(abs(x[0]) for x in xyz) < 1500 and (not fin or max(x[1] for x in xyz) < 1700):
            edges.append(edge)
    a, b = edges
    face, = [f for f in a.GetFaces() if f.Tag in {g.Tag for g in b.GetFaces()}]
    for e in edges:
        yield from points(e, math.ceil(e.GetLength()/20))
    u, v, w, h = model.AskFaceUvMinmax(face.Tag)
    for i, j in itertools.product(range(42), repeat=2):
        uv = [u+(v-u)*(i+.5)/42, w+(h-w)*(j+.5)/42]
        x = list(model.AskFaceProps(face.Tag, uv)[0])
        if model.AskPointContainment(x, face.Tag) != 2:
            yield x


def check_skin(bodies):
    outer, = [f for f in bodies['Fuselage'].GetFaces() if model.AskFaceType(f.Tag) == 43]
    rings = [[x[2] for x in points(e, 32)] for e in outer.GetEdges()]
    require(sorted(round(min(z)) for z in rings) == [0, 61660] and
            all(max(z)-min(z) < .01 for z in rings), 'Unexpected skin edges')

    def measure(samples):
        values = [abs(model.AskMinimumDist(outer.Tag, 0, 0, [0., 0., 0.], 1, x)[0]) for x in samples]
        require(values and all(d < .05 for d in values), 'Skin distance out of tolerance')
        return dict(count=len(values), max_mm=max(values))

    report = {n: measure(root_samples(bodies[n], n == 'Fin')) for n in ('Left', 'Right', 'Fin')}
    with (tests / 'rings.csv').open(encoding='utf-8') as f:
        rows = csv.DictReader(f)
        report['reference_rings'] = measure([float(r[k]) for k in 'xyz'] for r in rows)
    require(report['reference_rings']['count'] == 2168, 'Incomplete contour reference')
    return report


def verify():
    require(session.Parts.Work is None and session.Parts.Display is None, 'Use an empty session')
    main = output / 'Concorde_V4_3.prt'
    part, status = session.Parts.OpenBaseDisplay(str(main))
    try:
        require(not status.NumberUnloadedParts and Path(part.FullPath).resolve() == main, 'Load failed')
    finally:
        status.Dispose()
    bodies, parts = collect(part)
    contacts = check_pairs(part, bodies)
    samples = check_skin(bodies)
    report = dict(version='4.3', parts=parts, contacts=contacts, pairs=math.comb(len(parts), 2), samples=samples)
    with (output / 'verification.json').open('x', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2)
    print('Verified', len(parts), 'parts;', report['pairs'], 'pairs;', len(contacts), 'contacts;', samples)


if __name__ == '__main__':
    verify()
