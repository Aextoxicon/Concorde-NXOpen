"""Read-only NXOpen batch inventory. Arguments: absolute input PRT, new output JSON."""
import json
import sys
from pathlib import Path


def main(args):
    if len(args) != 2:
        raise ValueError('Expected an absolute PRT path and a new JSON path')
    src, dst = map(Path, args)
    if not src.is_absolute() or src.suffix.lower() != '.prt' or not src.is_file():
        raise ValueError('Expected an existing absolute PRT path')
    if not dst.is_absolute() or dst.suffix.lower() != '.json' or dst.exists():
        raise ValueError('Expected a new absolute JSON path')
    import NXOpen as nx
    import NXOpen.UF
    session = nx.Session.GetSession()
    if session.Parts.Work is not None or session.Parts.Display is not None:
        raise RuntimeError('Use an empty batch session, not an interactive document')
    uf = nx.UF.UFSession.GetUFSession()
    part, status = session.Parts.OpenBaseDisplay(str(src))
    try:
        unloaded = status.NumberUnloadedParts
    finally:
        status.Dispose()
    if unloaded or Path(part.FullPath).resolve() != src.resolve():
        raise RuntimeError('Incomplete load or wrong file: %s' % unloaded)
    rows = []

    def inspect_component(obj, component, key):
        load = obj.LoadThisPartFully()
        if load is not None:
            try:
                if load.NumberUnloadedParts:
                    raise RuntimeError('Incomplete load: ' + key)
            finally:
                load.Dispose()
        bodies = []
        for source in obj.Bodies:
            body = component.FindOccurrence(source) if component is not None else source
            if body is None:
                raise RuntimeError('Unresolved occurrence: ' + key)
            low, axes, size = uf.ModlGeneral.AskBoundingBoxExact(body.Tag, 0)
            bodies.append(dict(solid=bool(body.IsSolidBody), faces=len(body.GetFaces()),
                               corner=low, directions=axes, size=size))
        rows.append(dict(instance=key, file=obj.FullPath, units=str(obj.PartUnits),
                         bodies=bodies, features=[dict(type=f.FeatureType, suppressed=bool(f.Suppressed)) for f in obj.Features]))
        root = obj.ComponentAssembly.RootComponent if component is None else component
        for index, child in enumerate(root.GetChildren() if root is not None else []):
            child_key = f'{key}/{index}:{child.Name}'
            if child.IsSuppressed:
                rows.append(dict(instance=child_key, suppressed=True))
            else:
                inspect_component(child.Prototype, child, child_key)

    inspect_component(part, None, src.stem)
    report = dict(scope='inventory only; no rebuild or interference test', source=str(src),
                  unloaded=unloaded, bounds_frame='display part WCS', items=rows)
    with dst.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
    print('Inventory:', len(rows), 'entries;', sum(len(r.get('bodies', [])) for r in rows), 'bodies')


if __name__ == '__main__':
    main(sys.argv[1:])
