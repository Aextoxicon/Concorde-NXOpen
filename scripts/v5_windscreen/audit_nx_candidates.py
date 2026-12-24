"""Independently reopen the NX candidate assembly and measure its surface families."""
import itertools
import json
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
sys.path.insert(0,str(here.parents[1]/'src'))
import NXOpen as nx
import NXOpen.UF
import pane_geometry as geometry


def check(condition,message):
    if not condition:raise RuntimeError(str(message))


def run():
    assembly_path=Path(sys.argv[1]).resolve()
    manifest=json.loads((assembly_path.parent/'manifest.json').read_text(encoding='utf8'))
    specs={name:(sx,sz) for name,sx,sz in geometry.CANDIDATES}
    expected={row['name'] for row in manifest}
    sheet_only=bool(manifest and manifest[0].get('sheet_only'))
    session=nx.Session.GetSession();uf=nx.UF.UFSession.GetUFSession()
    check(session.Parts.Work is None and session.Parts.Display is None,'Use a clean NX batch session')
    assembly,status=session.Parts.OpenBaseDisplay(str(assembly_path))
    check(status.NumberUnloadedParts==0,'Unloaded assembly parts');status.Dispose()
    identity=[float(i%5==0) for i in range(16)]
    rows={}
    def trace(body,x,z):
        return sorted((hit.HitPoint[1] for hit in uf.Modeling.TraceARay(
            1,[body.Tag],[float(x),1000.,float(z)],[0.,-1.,0.],identity,0)[1]),reverse=True)
    for comp in assembly.ComponentAssembly.RootComponent.GetChildren():
        part=comp.Prototype
        load=part.LoadThisPartFully()
        if load is not None:
            try:check(load.NumberUnloadedParts==0,part.FullPath)
            finally:load.Dispose()
        name=Path(part.FullPath).stem
        check(not comp.IsSuppressed,name)
        check(all(not f.Suppressed and not f.GetFeatureErrorMessages() for f in part.Features),name)
        bodies=list(part.Bodies)
        solids=[body for body in bodies if body.IsSolidBody]
        sheets=[body for body in bodies if not body.IsSolidBody]
        check(len(sheets)==1 and len(solids)==(0 if sheet_only else 1),name)
        sheet=sheets[0];body=sheet if sheet_only else solids[0]
        check(len(sheet.GetFaces())>=1 and (sheet_only or len(body.GetFaces())>=3),name)
        low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(sheet.Tag,0)
        check(name in expected,name)
        sx,sz=specs[name]
        u=(.25,.5,.75);v=-.4
        front=[trace(body,x*geometry.WIDTH_MM,-v*geometry.WIDTH_MM) for x in u]
        check(all(len(h)==1 if sheet_only else len(h)==2 for h in front),(name,front))
        if not sheet_only:check(all(abs((h[0]-h[1])-10)<.2 for h in front),(name,front))
        y=[h[0] for h in front]
        sag_x=4*(y[1]-(y[0]+y[2])/2)
        v0=min(p[1] for p in geometry.VERTICES);v1=max(p[1] for p in geometry.VERTICES)
        vz=[v0+.25*(v1-v0),v0+.5*(v1-v0),v0+.75*(v1-v0)]
        depth=[trace(body,.5*geometry.WIDTH_MM,-z*geometry.WIDTH_MM) for z in vz]
        check(all(len(h)==1 if sheet_only else len(h)==2 for h in depth),(name,depth))
        sag_z=4*(depth[1][0]-(depth[0][0]+depth[2][0])/2)
        check(abs(sag_x-sx)<.5 and abs(sag_z-sz)<.5,(name,sag_x,sag_z,sx,sz))
        rows[name]=dict(sag_x_mm=sag_x,sag_z_mm=sag_z,low=list(low),size=list(size),
                        sheet_faces=len(sheet.GetFaces()),solid_faces=0 if sheet_only else len(body.GetFaces()),
                        feature_count=len(list(part.Features)))
    check(set(rows)==expected,(set(rows),expected))
    items=list(rows.items())
    projection_delta=0.
    for (_,a),(_,b) in itertools.combinations(items,2):
        projection_delta=max(projection_delta,*(abs(a['size'][i]-b['size'][i]) for i in (0,2)))
    check(projection_delta<.2,projection_delta)
    report=assembly_path.parent/'nx-audit.json'
    check(not report.exists(),report)
    report.write_text(json.dumps(dict(candidates=rows,projection='same X/Z polygon',
                                      projection_size_delta_mm=projection_delta,
                                      thickness_mm=None if sheet_only else 10.,sheet_only=sheet_only),indent=2))
    print('PASS',len(rows),'NX candidates; common X/Z projection; sag and sheet/solid status read back',flush=True)


if __name__=='__main__':run()
