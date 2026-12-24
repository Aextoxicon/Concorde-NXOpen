"""Inspect NX surface-builder enums without committing geometry."""
from pathlib import Path
import sys
import NXOpen as nx
import NXOpen.Features


session=nx.Session.GetSession()
if session.Parts.Work is not None or session.Parts.Display is not None:raise RuntimeError('Use a clean NX batch session')
part_path=Path(sys.argv[1]).resolve()/'probe.prt'
if part_path.exists():raise FileExistsError(part_path)
part=session.Parts.NewDisplay(str(part_path),nx.Part.Units.Millimeters)
through=part.Features.CreateThroughCurvesBuilder(nx.Features.ThroughCurves.Null)
try:
    print('BodyPreferenceTypes',[(n,getattr(through.BodyPreferenceTypes,n)) for n in dir(through.BodyPreferenceTypes) if not n.startswith('_')],flush=True)
finally:through.Destroy()
print('CreateThickenBuilder',hasattr(part.Features,'CreateThickenBuilder'),flush=True)
if hasattr(part.Features,'CreateThickenBuilder'):
    thick=part.Features.CreateThickenBuilder(nx.Features.Feature.Null)
    try:
        print('ThickenMembers',[n for n in dir(thick) if not n.startswith('_')],flush=True)
        print('FaceRules',[n for n in dir(part.ScRuleFactory) if 'Face' in n],flush=True)
        for name in ('FaceCollector','FirstOffset','SecondOffset','BooleanOperation'):
            item=getattr(thick,name)
            print(name,type(item),[n for n in dir(item) if not n.startswith('_')],flush=True)
        print('AddRulesDoc',thick.FaceCollector.AddRules.__doc__,flush=True)
        print('FirstOffset',thick.FirstOffset.RightHandSide,flush=True)
        print('SecondOffset',thick.SecondOffset.RightHandSide,'Tolerance',thick.Tolerance,'ApproximateOffset',thick.ApproximateOffset,flush=True)
    finally:thick.Destroy()
shell=part.Features.CreateShellBuilder(nx.Features.Feature.Null)
try:
    print('ShellMembers',[n for n in dir(shell) if any(k in n.lower() for k in ('face','remov','thickness','collector','tolerance'))],flush=True)
    for name in dir(shell):
        if 'face' in name.lower() or 'remov' in name.lower():
            try:
                item=getattr(shell,name)
                if not callable(item):print('ShellAttr',name,type(item),[n for n in dir(item) if not n.startswith('_')],flush=True)
            except Exception:pass
finally:shell.Destroy()
