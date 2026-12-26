"""Audit the full-aircraft variant that retains the original external nozzle silhouette."""
import json
from pathlib import Path
import sys
import NXOpen as nx
import NXOpen.UF

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(repo/'experiments/windows'))
from windows import check,session,uf

assembly=Path(sys.argv[1]).resolve();report=Path(sys.argv[2]).resolve()
check(not report.exists(),'Use a fresh original-tail audit report')
spec=json.loads((repo/'parameters'/'engine_visual_mk610.json').read_text(encoding='utf8'))
root,status=session.Parts.OpenBaseDisplay(str(assembly))
check(status.NumberUnloadedParts==0,'Unloaded original-tail root');status.Dispose()
root_children=list(root.ComponentAssembly.RootComponent.GetChildren())
check(len(root_children)==1,'NXWCS wrapper root')
legacy=root_children[0];legacy_children=list(legacy.GetChildren())
check(len(legacy_children)==9,('full root components',len(legacy_children)))
occurrences=[];files=set()


def walk(parent,path=''):
    for component in parent.GetChildren() or []:
        part=component.Prototype;load=part.LoadThisPartFully()
        if load is not None:
            try:check(load.NumberUnloadedParts==0,part.FullPath)
            finally:load.Dispose()
        current=path+'/'+component.Name if path else component.Name
        occurrences.append((component,part,current));files.add(Path(part.FullPath).resolve())
        if component.GetChildren():walk(component,current)


walk(root.ComponentAssembly.RootComponent)
check(all(path.parent==assembly.parent for path in files),
      [str(path) for path in files if path.parent!=assembly.parent])


def locate(stem):
    matches=[item for item in occurrences if Path(item[1].FullPath).stem==stem]
    check(len(matches)==1,(stem,len(matches)))
    return matches[0]


def body_occurrence(component,body):
    occurrence=component.FindOccurrence(body)
    check(occurrence is not None and occurrence.IsOccurrence,(component.Name,body.Name))
    return occurrence


def bounds(occurrence):
    low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(occurrence.Tag,0)
    return [float(value) for value in low],[float(low[index]+size[index]) for index in range(3)]


core_component,core_part,core_path=locate('CM_L_EngineCoreMk610')
cowl_component,cowl_part,cowl_path=locate('CM_L_Cowling_Mk610OriginalTailCutaway')
left_nozzle1_component,left_nozzle1_part,left_nozzle1_path=locate('CM_L_Nozzle_1')
left_nozzle2_component,left_nozzle2_part,left_nozzle2_path=locate('CM_L_Nozzle_2')
right_nozzle1_component,right_nozzle1_part,right_nozzle1_path=locate('CM_R_Nozzle_1')
right_nozzle2_component,right_nozzle2_part,right_nozzle2_path=locate('CM_R_Nozzle_2')
core_bodies=[body for body in core_part.Bodies if body.IsSolidBody]
cowl_bodies=[body for body in cowl_part.Bodies if body.IsSolidBody]
original_nozzles=[(left_nozzle1_component,left_nozzle1_part,left_nozzle1_path),
                  (left_nozzle2_component,left_nozzle2_part,left_nozzle2_path),
                  (right_nozzle1_component,right_nozzle1_part,right_nozzle1_path),
                  (right_nozzle2_component,right_nozzle2_part,right_nozzle2_path)]
nozzle_body_counts=[sum(body.IsSolidBody for body in part.Bodies) for _,part,_ in original_nozzles]
check(len(core_bodies)==spec['expected_solids'] and len(cowl_bodies)==1 and
      nozzle_body_counts==[1,1,1,1],(len(core_bodies),len(cowl_bodies),nozzle_body_counts))
core_occurrences=[body_occurrence(core_component,body) for body in core_bodies]
cowl_occurrence=body_occurrence(cowl_component,cowl_bodies[0])
core_boxes=[bounds(occurrence) for occurrence in core_occurrences]
core_low=[min(box[0][axis] for box in core_boxes) for axis in range(3)]
core_high=[max(box[1][axis] for box in core_boxes) for axis in range(3)]
check(core_low[0]>=39100.-.2 and core_high[0]<=45000.+.2,(core_low,core_high))
manager=root.AnalysisManager


def check_pair(first,second,label):
    test=manager.CreateSimpleInterferenceObject()
    try:
        test.InterferenceType=test.InterferenceMethod.InterferenceSolid
        test.FirstBody.SetValue(first,None,nx.Point3d(0.,0.,0.))
        test.SecondBody.SetValue(second,None,nx.Point3d(0.,0.,0.))
        state=test.PerformCheck()
        check(state in (test.Result.NoInterference,test.Result.OnlyEdgesOrFacesInterfere),
              (label,str(state)))
        return dict(state=str(state),distance_mm=float(session.Measurement.GetMinimumDistance(first,second)[0]))
    finally:test.Destroy()


core_cowl=check_pair(core_occurrences[0],cowl_occurrence,'core/cowl sample')
for occurrence in core_occurrences[1:]:
    check_pair(occurrence,cowl_occurrence,'core/cowl')
original_nozzle_boxes=[]
for component,part,path in original_nozzles:
    body=next(body for body in part.Bodies if body.IsSolidBody)
    occurrence=body_occurrence(component,body);low,high=bounds(occurrence)
    original_nozzle_boxes.append(dict(part=Path(part.FullPath).name,low=low,high=high))

expected_unchanged={name.upper() for name in
                    ('CM_Left','CM_Right','CM_Fin','CM_LWindows','CM_RWindows','CM_Doors',
                     'V5_Fuselage','CM_R_Nacelle')}
present={component.Name.upper() for component in legacy_children}
check(expected_unchanged.issubset(present),sorted(present))
data=dict(root=assembly.name,coordinate_system='NX absolute WCS',root_components=1,
          nested_root_components=len(legacy_children),instances=len(occurrences),
          unique_parts=len(files),all_references_loaded=True,
          changed_engine_subassembly='CM_L_Nacelle_Mk610OriginalTailCutaway',
          engine_core_part=Path(core_part.FullPath).name,engine_core_solids=len(core_bodies),
          retained_original_nozzle_parts=[Path(part.FullPath).name for _,part,_ in original_nozzles],
          original_nozzle_boxes=original_nozzle_boxes,core_bounds_low=core_low,
          core_bounds_high=core_high,core_cowl_check=core_cowl,
          unchanged_top_level_components=sorted(expected_unchanged),
          source_files=[path.name for path in sorted(files)])
report.write_text(json.dumps(data,indent=2),encoding='utf8')
print('PASS original-tail full aircraft',len(core_bodies),'core solids; original nozzle parts',
      [item['part'] for item in original_nozzle_boxes],flush=True)
