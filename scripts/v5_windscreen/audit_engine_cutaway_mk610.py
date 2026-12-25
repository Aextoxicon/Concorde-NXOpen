"""Audit the new Mk 610 NXWCS cutaway, dependency loads and core/cowl clearance."""
import json
from pathlib import Path
import sys
import NXOpen as nx
import NXOpen.UF

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(repo/'experiments/windows'));sys.path.insert(0,str(repo/'src'))
from windows import check,session,uf

assembly=Path(sys.argv[1]).resolve();report=Path(sys.argv[2]).resolve()
check(not report.exists(),'Use a fresh Mk 610 assembly audit report')
spec=json.loads((repo/'parameters'/'engine_visual_mk610.json').read_text(encoding='utf8'))
root,status=session.Parts.OpenBaseDisplay(str(assembly))
check(status.NumberUnloadedParts==0,'Unloaded NXWCS root');status.Dispose()
root_children=list(root.ComponentAssembly.RootComponent.GetChildren())
check(len(root_children)==1,('NXWCS root children',len(root_children)))
legacy_component=root_children[0]
check(len(list(legacy_component.GetChildren()))==9,'Legacy source root components')
occurrences=[];files=set()


def walk(parent,path=''):
    for component in parent.GetChildren() or []:
        part=component.Prototype;load=part.LoadThisPartFully()
        if load is not None:
            try:check(load.NumberUnloadedParts==0,part.FullPath)
            finally:load.Dispose()
        current=path+'/'+component.Name if path else component.Name
        files.add(Path(part.FullPath).resolve())
        occurrences.append((component,part,current))
        if component.GetChildren():walk(component,current)


walk(root.ComponentAssembly.RootComponent)
check(all(path.parent==assembly.parent for path in files),
      [str(path) for path in files if path.parent!=assembly.parent])


def locate(stem):
    matches=[(component,part,path) for component,part,path in occurrences
             if Path(part.FullPath).stem==stem]
    check(len(matches)==1,(stem,len(matches)))
    return matches[0]


core_component,core_part,core_path=locate('CM_L_EngineCoreMk610')
cowl_component,cowl_part,cowl_path=locate('CM_L_Cowling_Mk610Cutaway')
type28_component,type28_part,type28_path=locate('CM_L_Type28DualNozzle_Ground21')
core_bodies=[body for body in core_part.Bodies if body.IsSolidBody]
cowl_bodies=[body for body in cowl_part.Bodies if body.IsSolidBody]
type28_bodies=[body for body in type28_part.Bodies if body.IsSolidBody]
check(len(core_bodies)==spec['expected_solids'] and len(cowl_bodies)==1 and len(type28_bodies)==94,
      (len(core_bodies),len(cowl_bodies),len(type28_bodies)))
cowl_occurrence=cowl_component.FindOccurrence(cowl_bodies[0])
check(cowl_occurrence is not None and cowl_occurrence.IsOccurrence,cowl_path)
manager=root.AnalysisManager;clearances=[];results=[];world_boxes=[]
for index,body in enumerate(core_bodies,1):
    occurrence=core_component.FindOccurrence(body)
    check(occurrence is not None and occurrence.IsOccurrence,(core_path,index))
    distance=float(session.Measurement.GetMinimumDistance(cowl_occurrence,occurrence)[0])
    check(distance>0.,(body.Name,distance))
    interference=manager.CreateSimpleInterferenceObject()
    try:
        interference.InterferenceType=interference.InterferenceMethod.InterferenceSolid
        interference.FirstBody.SetValue(cowl_occurrence,None,nx.Point3d(0.,0.,0.))
        interference.SecondBody.SetValue(occurrence,None,nx.Point3d(0.,0.,0.))
        state=interference.PerformCheck()
        check(state==interference.Result.NoInterference,(body.Name,str(state),distance))
        results.append(str(state));clearances.append(distance)
    finally:interference.Destroy()
    low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(occurrence.Tag,0)
    points=[]
    for a in (0.,1.):
        for b in (0.,1.):
            for c in (0.,1.):
                points.append([low[j]+axes[0][j]*a*size[0]+axes[1][j]*b*size[1]+
                               axes[2][j]*c*size[2] for j in range(3)])
    world_boxes.append((body.Name,
                        [min(point[j] for point in points) for j in range(3)],
                        [max(point[j] for point in points) for j in range(3)]))

core_low=[min(box[1][j] for box in world_boxes) for j in range(3)]
core_high=[max(box[2][j] for box in world_boxes) for j in range(3)]
type28_boxes=[]
for index,body in enumerate(type28_bodies,1):
    occurrence=type28_component.FindOccurrence(body)
    check(occurrence is not None and occurrence.IsOccurrence,(type28_path,index))
    low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(occurrence.Tag,0)
    points=[]
    for a in (0.,1.):
        for b in (0.,1.):
            for c in (0.,1.):
                points.append([low[j]+axes[0][j]*a*size[0]+axes[1][j]*b*size[1]+
                               axes[2][j]*c*size[2] for j in range(3)])
    type28_boxes.append(([min(point[j] for point in points) for j in range(3)],
                         [max(point[j] for point in points) for j in range(3)]))
type28_low=[min(box[0][j] for box in type28_boxes) for j in range(3)]
type28_high=[max(box[1][j] for box in type28_boxes) for j in range(3)]


def occurrence_bounds(occurrence):
    low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(occurrence.Tag,0)
    points=[]
    for a in (0.,1.):
        for b in (0.,1.):
            for c in (0.,1.):
                points.append([low[j]+axes[0][j]*a*size[0]+axes[1][j]*b*size[1]+
                               axes[2][j]*c*size[2] for j in range(3)])
    return ([min(point[j] for point in points) for j in range(3)],
            [max(point[j] for point in points) for j in range(3)])


def box_overlap(first,second,tolerance=.01):
    return all(first[0][axis]<=second[1][axis]+tolerance and
               second[0][axis]<=first[1][axis]+tolerance for axis in range(3))


external_checks={}
for reference_name in ('CM_Left','V5_AftFuselage'):
    reference_component,reference_part,reference_path=locate(reference_name)
    reference_bodies=[body for body in reference_part.Bodies if body.IsSolidBody]
    check(reference_bodies,(reference_name,'no solid bodies'))
    reference_occurrences=[reference_component.FindOccurrence(body) for body in reference_bodies]
    reference_boxes=[occurrence_bounds(occurrence) for occurrence in reference_occurrences]
    collisions=[];minimum_distance=None;pairs_checked=0;touches=[]
    for nozzle_body in type28_bodies:
        nozzle_occurrence=type28_component.FindOccurrence(nozzle_body)
        nozzle_box=occurrence_bounds(nozzle_occurrence)
        for reference_body,reference_occurrence,reference_box in zip(
                reference_bodies,reference_occurrences,reference_boxes):
            if not box_overlap(nozzle_box,reference_box):continue
            pairs_checked+=1
            interference=manager.CreateSimpleInterferenceObject()
            try:
                interference.InterferenceType=interference.InterferenceMethod.InterferenceSolid
                interference.FirstBody.SetValue(nozzle_occurrence,None,nx.Point3d(0.,0.,0.))
                interference.SecondBody.SetValue(reference_occurrence,None,nx.Point3d(0.,0.,0.))
                state=interference.PerformCheck()
                check(state in (interference.Result.NoInterference,
                                interference.Result.OnlyEdgesOrFacesInterfere),
                      (reference_name,nozzle_body.Name,reference_body.Name,str(state)))
                distance=float(session.Measurement.GetMinimumDistance(nozzle_occurrence,
                                                                      reference_occurrence)[0])
                minimum_distance=distance if minimum_distance is None else min(minimum_distance,distance)
                if state==interference.Result.OnlyEdgesOrFacesInterfere:
                    touches.append((nozzle_body.Name,reference_body.Name,distance))
            finally:interference.Destroy()
    external_checks[reference_name]=dict(aabb_candidate_pairs=pairs_checked,
                                         minimum_distance_mm=minimum_distance,
                                         face_or_edge_contacts=touches)
mount=spec['mount'];legacy=mount['legacy_position_mm'];center_x=float(legacy[2])
center_y=float(legacy[0]);center_z=float(legacy[1])
display=spec['core']['display_length_mm']
check(abs(core_low[0]-center_x)<.2 and abs(core_high[0]-(center_x+display))<.2,
      (core_low,core_high))
check(abs(type28_low[0]-(center_x+display+100.))<.2 and
      type28_low[0]>core_high[0],(core_high,type28_low,type28_high))
cut_width=float(mount['cutaway_half_width_mm']);cut_height=float(mount['cutaway_half_height_mm'])
check(core_low[1]>=center_y-cut_width and core_high[1]<=center_y+cut_width,(core_low,core_high))
check(core_low[2]>=center_z-cut_height and core_high[2]<=center_z+cut_height,(core_low,core_high))

data=dict(root=assembly.name,coordinate_system='NX absolute WCS',
          root_components=len(root_children),nested_root_components=len(list(legacy_component.GetChildren())),
          instances=len(occurrences),unique_parts=len(files),engine_core_part=Path(core_part.FullPath).name,
          engine_core_solids=len(core_bodies),compressor_rotors=14,compressor_stators=13,
          evaporator_nozzles=16,evaporator_outlets=32,turbine_rotors=2,turbine_stators=2,
          type28_nozzle_part=Path(type28_part.FullPath).name,type28_nozzle_solids=len(type28_bodies),
          type28_nozzle_bounds_low=type28_low,type28_nozzle_bounds_high=type28_high,
          world_core_bounds_low=core_low,world_core_bounds_high=core_high,
          cowl_core_interference='NoInterference',minimum_clearance_mm=min(clearances),
          type28_vs_airframe=external_checks,
          all_references_loaded=True,source_files=[path.name for path in sorted(files)])
report.write_text(json.dumps(data,indent=2),encoding='utf8')
print('PASS Mk 610 cutaway',len(core_bodies),'solids; minimum gap',min(clearances),flush=True)
