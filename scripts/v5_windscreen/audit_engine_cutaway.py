"""Audit the integrated planar V5 engine cutaway in a separate NX session."""
import json
from pathlib import Path
import sys
import NXOpen as nx
import NXOpen.UF

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(repo/'experiments/windows'));sys.path.insert(0,str(repo/'src'))
from windows import check,session,uf

assembly=Path(sys.argv[1]).resolve();report=Path(sys.argv[2]).resolve()
check(not report.exists(),'Use a fresh audit path')
root,status=session.Parts.OpenBaseDisplay(str(assembly))
check(status.NumberUnloadedParts==0,'Main assembly load');status.Dispose()
occurrences=[];files=set()

def walk(parent,parent_path=''):
    for comp in parent.GetChildren() or []:
        part=comp.Prototype;load=part.LoadThisPartFully()
        if load is not None:
            try:check(load.NumberUnloadedParts==0,part.FullPath)
            finally:load.Dispose()
        path=parent_path+'/'+comp.Name if parent_path else comp.Name
        files.add(Path(part.FullPath).resolve())
        occurrences.append((comp,part,path))
        if comp.GetChildren():walk(comp,path)

walk(root.ComponentAssembly.RootComponent)
out=assembly.parent
check(all(p.parent==out for p in files),[str(p) for p in files if p.parent!=out])

def locate(stem):
    matches=[(c,p,path) for c,p,path in occurrences if Path(p.FullPath).stem==stem]
    check(len(matches)==1,(stem,len(matches)))
    return matches[0]

cut_comp,cut_part,cut_path=locate('CM_L_Cowling_Cutaway')
core_comp,core_part,core_path=locate('CM_L_EngineCoreCutaway')
cut_solids=[body for body in cut_part.Bodies if body.IsSolidBody]
core_solids=[body for body in core_part.Bodies if body.IsSolidBody]
check(len(cut_solids)==1 and len(core_solids)==37,(len(cut_solids),len(core_solids)))
cut_occ=cut_comp.FindOccurrence(cut_solids[0])
manager=root.AnalysisManager;distances=[];states=[]
for i,body in enumerate(core_solids,1):
    occurrence=core_comp.FindOccurrence(body)
    check(occurrence is not None and occurrence.IsOccurrence,(core_path,i))
    distance=float(session.Measurement.GetMinimumDistance(cut_occ,occurrence)[0])
    check(distance>0.,(i,distance))
    test=manager.CreateSimpleInterferenceObject()
    try:
        test.InterferenceType=test.InterferenceMethod.InterferenceSolid
        test.FirstBody.SetValue(cut_occ,None,nx.Point3d(0.,0.,0.))
        test.SecondBody.SetValue(occurrence,None,nx.Point3d(0.,0.,0.))
        result=test.PerformCheck()
        check(result==test.Result.NoInterference,(i,str(result),distance))
        states.append(str(result));distances.append(distance)
    finally:test.Destroy()

root_children=root.ComponentAssembly.RootComponent.GetChildren()
check(len(root_children)==9,len(root_children))
data=dict(assembly=assembly.name,root_components=len(root_children),instances=len(occurrences),
          unique_parts=len(files),engine_core_solids=len(core_solids),cutaway_cowl_solids=len(cut_solids),
          engine_core_vs_cutaway_cowl='NoInterference',minimum_clearance_mm=min(distances),
          individual_clearance_mm=distances,source_files=[p.name for p in sorted(files)])
report.write_text(json.dumps(data,indent=2),encoding='utf8')
print('PASS engine cutaway',len(core_solids),'solids; min gap',min(distances),flush=True)
