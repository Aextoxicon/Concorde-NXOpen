"""Audit the standalone single-engine Mk 610 chain in an independent NX session."""
import json
from pathlib import Path
import sys
import NXOpen as nx
import NXOpen.UF

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(here));sys.path.insert(0,str(repo/'experiments/windows'))
from windows import check,session,uf

assembly=Path(sys.argv[1]).resolve();report=Path(sys.argv[2]).resolve()
check(not report.exists(),'Use a fresh single-engine audit report')
spec=json.loads((repo/'parameters'/'engine_visual_mk610.json').read_text(encoding='utf8'))
root,status=session.Parts.OpenBaseDisplay(str(assembly))
check(status.NumberUnloadedParts==0,'Unloaded single-engine NXWCS root');status.Dispose()
root_children=list(root.ComponentAssembly.RootComponent.GetChildren())
check(len(root_children)==1,('root components',len(root_children)))
legacy=root_children[0];legacy_children=list(legacy.GetChildren())
check(len(legacy_children)==3,('single-engine components',len(legacy_children)))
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


def body_box(component,body):
    occurrence=component.FindOccurrence(body)
    check(occurrence is not None and occurrence.IsOccurrence,(component.Name,body.Name))
    low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(occurrence.Tag,0)
    high=[float(low[index]+size[index]) for index in range(3)]
    return [float(value) for value in low],high,occurrence


intake_component,intake_part,intake_path=locate('CM_L_Intake')
core_component,core_part,core_path=locate('CM_L_EngineCoreMk610')
nozzle_component,nozzle_part,nozzle_path=locate('CM_L_Type28SingleNozzle_Ground21')
intake_bodies=[body for body in intake_part.Bodies if body.IsSolidBody]
core_bodies=[body for body in core_part.Bodies if body.IsSolidBody]
nozzle_bodies=[body for body in nozzle_part.Bodies if body.IsSolidBody]
check(len(intake_bodies)==1 and len(core_bodies)==spec['expected_solids'] and len(nozzle_bodies)==47,
      (len(intake_bodies),len(core_bodies),len(nozzle_bodies)))
intake_low,intake_high,intake_occ=body_box(intake_component,intake_bodies[0])
core_boxes=[body_box(core_component,body)[:2] for body in core_bodies]
nozzle_boxes=[body_box(nozzle_component,body)[:2] for body in nozzle_bodies]
core_low=[min(box[0][axis] for box in core_boxes) for axis in range(3)]
core_high=[max(box[1][axis] for box in core_boxes) for axis in range(3)]
nozzle_low=[min(box[0][axis] for box in nozzle_boxes) for axis in range(3)]
nozzle_high=[max(box[1][axis] for box in nozzle_boxes) for axis in range(3)]
check(intake_high[0]<=39000.1 and core_low[0]>=39100.-.1 and
      core_high[0]<=45000.1 and nozzle_low[0]>=45100.-.1,
      (intake_low,intake_high,core_low,core_high,nozzle_low,nozzle_high))
check(core_low[0]>intake_high[0] and nozzle_low[0]>core_high[0],
      ('axial chain overlap',intake_high,core_low,core_high,nozzle_low))

feature_names=[feature.Name for feature in nozzle_part.Features]
nozzle_body_boxes=[]
for feature in nozzle_part.Features:
    if feature.Name=='SecondaryNozzleBodyOpenSector':
        bodies=list(feature.GetBodies() or []);check(len(bodies)==1,feature.Name)
        low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(bodies[0].Tag,0)
        nozzle_body_boxes.append(dict(name=feature.Name,size=[float(value) for value in size]))
check(len(nozzle_body_boxes)==1 and abs(nozzle_body_boxes[0]['size'][0]-1050.)<.1,
      nozzle_body_boxes)

data=dict(root=assembly.name,coordinate_system='NX absolute WCS',root_components=1,
          single_engine_components=3,unique_parts=len(files),all_references_loaded=True,
          intake_part=Path(intake_part.FullPath).name,core_part=Path(core_part.FullPath).name,
          nozzle_part=Path(nozzle_part.FullPath).name,intake_bounds_low=intake_low,
          intake_bounds_high=intake_high,core_bounds_low=core_low,core_bounds_high=core_high,
          nozzle_bounds_low=nozzle_low,nozzle_bounds_high=nozzle_high,
          engine_core_solids=len(core_bodies),single_nozzle_solids=len(nozzle_bodies),
          nozzle_body_boxes=nozzle_body_boxes,
          axial_gaps_mm=dict(intake_to_core=core_low[0]-intake_high[0],
                             core_to_nozzle=nozzle_low[0]-core_high[0]))
report.write_text(json.dumps(data,indent=2),encoding='utf8')
print('PASS single Mk 610 chain',len(core_bodies),'core solids',len(nozzle_bodies),
      'nozzle solids; axial gaps',data['axial_gaps_mm'],flush=True)
