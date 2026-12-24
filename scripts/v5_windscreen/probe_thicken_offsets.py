"""Test NX Thicken offset conventions on identical shallow sheet surfaces."""
import json
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here));sys.path.insert(0,str(here.parents[1]/'src'))
import NXOpen as nx
import build
from pane_geometry import surface_sections


out=Path(sys.argv[1]).resolve()
if out.exists() and any(out.iterdir()):raise FileExistsError(out)
out.mkdir(parents=True,exist_ok=True)
build.path=lambda key:out/(key+'.prt')
tests=[('one_sided_second',0.,10.,False),('one_sided_first',10.,0.,False),
       ('one_sided_second_reverse',0.,10.,True),
       ('symmetric_plus_minus',5.,-5.,False),('both_positive_reverse',5.,5.,True)]


def sheet_part(part):
    builder=part.Features.CreateThroughCurvesBuilder(nx.Features.ThroughCurves.Null)
    curves=[];sections=[]
    try:
        builder.BodyPreference=builder.BodyPreferenceTypes.Sheet
        for points in surface_sections(5.,0.):
            curve=build.spline(part,points,False);curves.append(curve)
            section=part.Sections.CreateSection(.01,.0095,.5)
            section.SetAllowedEntityTypes(nx.Section.AllowTypes.OnlyCurves)
            rule=part.ScRuleFactory.CreateRuleBaseCurveDumb([curve])
            section.AddToSection([rule],curve,None,None,nx.Point3d(*map(float,points[0])),nx.Section.Mode.Create,False)
            builder.SectionsList.Append(section);sections.append(section)
        builder.Alignment.SetSections(sections)
        feature=builder.CommitFeature();feature.SetName('FiveEdgeSurface')
    finally:builder.Destroy()
    for curve in curves:curve.Blank()
    body,=feature.GetBodies()
    return body


def run():
    if build.session.Parts.Work is not None or build.session.Parts.Display is not None:
        raise RuntimeError('Use a clean NX batch process')
    report=[]
    for name,a,b,reverse in tests:
        part=build.new(name);sheet=sheet_part(part)
        thick=part.Features.CreateThickenBuilder(nx.Features.Feature.Null)
        result=dict(name=name,first_mm=a,second_mm=b,reverse=reverse,ok=False)
        try:
            thick.Tolerance=.01;thick.ApproximateOffset=True
            thick.FirstOffset.RightHandSide=str(a);thick.SecondOffset.RightHandSide=str(b)
            thick.ReverseDirection=reverse
            rule=part.ScRuleFactory.CreateRuleFaceDumb(sheet.GetFaces())
            thick.FaceCollector.AddRules([rule])
            feature=thick.CommitFeature();result['feature']=feature.FeatureType
            solids=[x for x in part.Bodies if x.IsSolidBody]
            result.update(ok=len(solids)==1,solid_count=len(solids),body_count=len(list(part.Bodies)))
            if result['ok']:build.save(part,False)
        except Exception as exc:result['error']=str(exc)
        finally:thick.Destroy()
        report.append(result);print(result,flush=True)
    (out/'offset-report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':run()
