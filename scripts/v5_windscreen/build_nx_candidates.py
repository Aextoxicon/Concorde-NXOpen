"""Build same-outline NX solids for the planar and shallow-curved pane candidates."""
import json
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
sys.path.insert(0,str(here.parents[1]/'src'))
import build
from pane_geometry import CANDIDATES,surface_sections
from NXOpen import Matrix3x3,Point3d


out=Path(sys.argv[1]).resolve()
if out.exists() and any(out.iterdir()):raise FileExistsError(out)
out.mkdir(parents=True,exist_ok=True)
build.path=lambda name:out/(name+'.prt')


def color(part,body,index):
    mod=build.session.DisplayManager.NewDisplayModification()
    try:
        mod.ApplyToAllFaces=True
        mod.NewColor=index
        mod.Apply([body])
    finally:mod.Dispose()


def loft_sheet(part,profiles,name):
    nx=build.nx
    builder=part.Features.CreateThroughCurvesBuilder(nx.Features.ThroughCurves.Null)
    curves=[];sections=[]
    try:
        builder.BodyPreference=builder.BodyPreferenceTypes.Sheet
        for points in profiles:
            curve=build.spline(part,points,False);curves.append(curve)
            section=part.Sections.CreateSection(.01,.0095,.5)
            section.SetAllowedEntityTypes(nx.Section.AllowTypes.OnlyCurves)
            rule=part.ScRuleFactory.CreateRuleBaseCurveDumb([curve])
            start=nx.Point3d(*map(float,points[0]))
            section.AddToSection([rule],curve,None,None,start,nx.Section.Mode.Create,False)
            builder.SectionsList.Append(section);sections.append(section)
        builder.Alignment.SetSections(sections)
        feature=builder.CommitFeature()
    finally:builder.Destroy()
    feature.SetName(name)
    for curve in curves:curve.Blank()
    sheet,=feature.GetBodies()
    if sheet.IsSolidBody:raise ValueError('Expected a sheet: '+name)
    return sheet


def thicken(part,sheet,thickness,name):
    nx=build.nx
    builder=part.Features.CreateThickenBuilder(nx.Features.Feature.Null)
    try:
        builder.Tolerance=.01
        builder.FirstOffset.RightHandSide='0'
        builder.SecondOffset.RightHandSide=str(thickness)
        builder.ReverseDirection=True
        rule=part.ScRuleFactory.CreateRuleFaceDumb(sheet.GetFaces())
        builder.FaceCollector.AddRules([rule])
        feature=builder.CommitFeature()
    finally:builder.Destroy()
    feature.SetName(name)
    solids=[body for body in part.Bodies if body.IsSolidBody]
    if len(solids)!=1:raise ValueError((name,len(solids)))
    sheet.Blank()
    return solids[0]


def run():
    if build.session.Parts.Work is not None or build.session.Parts.Display is not None:
        raise RuntimeError('Use an independent batch NX process')
    args=set(sys.argv[2:]);sheet_only='sheet-only' in args
    selected=args-{'sheet-only'}
    specs=[c for c in CANDIDATES if not selected or c[0] in selected]
    if selected and selected!={c[0] for c in specs}:raise ValueError('Unknown candidate: '+str(selected-{c[0] for c in specs}))
    names=[];manifest=[]
    for index,(name,sag_x,sag_z) in enumerate(specs):
        part=build.new(name)
        sheet=loft_sheet(part,surface_sections(sag_x,sag_z),'FiveEdgeSurface')
        body=sheet if sheet_only else thicken(part,sheet,10.,'SymmetricThickness10mm')
        color(part,body,211+index)
        build.save(part,False)
        names.append(name)
        manifest.append(dict(name=name,sag_x_mm=sag_x,sag_z_mm=sag_z,
                             section_count=len(surface_sections(sag_x,sag_z)),
                             sheet_only=sheet_only,thickness_mm=None if sheet_only else 10.))
    assembly=build.new('SurfaceCandidateComparison')
    rotation=Matrix3x3();rotation.Xx=rotation.Yy=rotation.Zz=1.
    for i,name in enumerate(names):
        position=Point3d(float((i%3)*1700),0.,float((i//3)*1400))
        c,status=assembly.ComponentAssembly.AddComponent(str(build.path(name)),'Entire Part',name,position,rotation,-1)
        try:
            if not c or status.NumberUnloadedParts:raise RuntimeError(name)
        finally:status.Dispose()
    build.save(assembly,False)
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print('Built',len(names),'sheet candidates' if sheet_only else 'solid candidates','in',out,flush=True)


if __name__=='__main__':run()
