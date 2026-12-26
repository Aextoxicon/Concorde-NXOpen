"""Build one complete Type 28 nozzle module for a single Mk 610 engine."""
import json
import math
from pathlib import Path
import sys

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(here));sys.path.insert(0,str(repo/'experiments/windows'))
import NXOpen as nx
import engine_detail
import engine_visual_mk610 as visual
from type28_nozzle_mk610 import STATES
from windows import check,session,update


def single_state_solid_count(state):
    if state not in STATES:raise ValueError(state)
    return visual.single_type28_solid_count(STATES[state][1])


def build_single_engine_nozzle_state(out_dir,state,name=None,config_path=None):
    if state not in STATES:raise ValueError(state)
    out_dir=Path(out_dir).resolve();out_dir.mkdir(parents=True,exist_ok=True)
    spec_path=Path(config_path).resolve() if config_path else repo/'parameters'/'engine_visual_mk610.json'
    spec=json.loads(spec_path.read_text(encoding='utf8'))
    data=spec['type28_nozzle'];published=data['published'];proposal=data['proposal']
    state_key,is_reverse=STATES[state]
    angle=float(published[state_key]) if not is_reverse else float(proposal[state_key])
    name=name or f"CM_L_Type28SingleNozzle_{state}"
    path=out_dir/(name+'.prt')
    if path.exists():raise FileExistsError(path)
    part=session.Parts.NewDisplay(str(path),nx.Part.Units.Millimeters)
    count=0;center_y=0.;petal_count=int(proposal['petal_count'])
    gap=float(proposal['petal_edge_gap_deg'])

    def extrude(points,length,label,color,direction=(1.,0.,0.)):
        nonlocal count
        engine_detail.extrude_polygon(part,points,length,label,color,direction);count+=1

    for stage_index,stage in enumerate(proposal['primary_stages'],1):
        step=360./petal_count
        for petal in range(petal_count):
            start=petal*step+gap/2;end=(petal+1)*step-gap/2
            points=visual.annular_sector_yz(stage['x'],center_y,0.,stage['inner_radius'],
                                            stage['outer_radius'],start,end,12)
            extrude(points,stage['length'],
                    f"PrimaryConvergentPetal_{stage_index}_{petal+1:02d}",180)
    for ring_index,(x,inner,outer) in enumerate((
            (0.,proposal['primary_stages'][0]['outer_radius'],
             proposal['primary_stages'][0]['outer_radius']+15.),
            (sum(stage['length'] for stage in proposal['primary_stages'])-20.,
             proposal['primary_stages'][-1]['outer_radius'],
             proposal['primary_stages'][-1]['outer_radius']+15.)),1):
        points=visual.annular_sector_yz(x,center_y,0.,inner,outer,
                                        *spec['core']['case_open_arc_degrees'])
        extrude(points,20.,f"PrimaryNozzleSupportRing_{ring_index}",129)
    for pin in range(int(published['primary_pins_per_engine'])):
        pin_angle=2*math.pi*pin/published['primary_pins_per_engine']
        y=430.*math.cos(pin_angle);z=430.*math.sin(pin_angle)
        extrude(visual.circle_outline_yz(0.,y,z,8.,16),35.,
                f"PrimaryNozzlePin_{pin+1}",164)
    for actuator in range(int(proposal['primary_actuators_per_engine'])):
        actuator_angle=2*math.pi*actuator/proposal['primary_actuators_per_engine']
        y=470.*math.cos(actuator_angle);z=470.*math.sin(actuator_angle)
        extrude(visual.circle_outline_yz(150.+abs(angle)*.8,y,z,12.,16),180.,
                f"PrimaryAirActuator_{actuator+1}",201)
    hinge_x=float(proposal['bucket_hinge_x']);inner=float(proposal['bucket_inner_radius_mm'])
    outer=float(proposal['bucket_outer_radius_mm'])
    bucket_length=float(proposal['module_length_mm'])-hinge_x
    points=visual.annular_sector_yz(hinge_x,center_y,0.,inner,outer,
                                    *spec['core']['case_open_arc_degrees'])
    extrude(points,bucket_length,'SecondaryNozzleBodyOpenSector',186,(1.,0.,0.))

    motor_x=hinge_x-140.;motor_y=-65.
    extrude(visual.rectangle_outline_yz(motor_x,motor_y,-520.,130.,90.),220.,
            'Type28SecondaryAirMotor',129)
    for screw in range(int(proposal['ball_screw_count'])):
        extrude(visual.circle_outline_yz(motor_x+220.,motor_y,-520.+screw*70.,9.,16),330.,
                f"Type28BallScrew_{screw+1}",216)
    if is_reverse:
        single_width=2*outer
        points=[(proposal['module_length_mm']-250.,-single_width/2,-outer),
                (proposal['module_length_mm']-210.,-single_width/2,-outer),
                (proposal['module_length_mm']-210.,-single_width/2,outer),
                (proposal['module_length_mm']-250.,-single_width/2,outer)]
        extrude(points,single_width,'Type28ReverseFlowDeflector',190,(0.,1.,0.))

    update()
    solids=[body for body in part.Bodies if body.IsSolidBody]
    check(len(solids)==count==single_state_solid_count(state),
          (state,len(solids),count,single_state_solid_count(state)))
    check(all(not feature.Suppressed and not feature.GetFeatureErrorMessages()
              for feature in part.Features),f'{state} feature health')
    part.ModelingViews.WorkView.Fit()
    part.Save(nx.BasePart.SaveComponents.FalseValue,nx.BasePart.CloseAfterSave.FalseValue).Dispose()
    manifest=dict(part=path.name,state=state,engine_count=1,bucket_state_angle_deg=angle,
                  coordinate_system='NX WCS local single engine, X axial, Y lateral, Z vertical',
                  solids=count,axial_chain=dict(nozzle_start_x=0.,bucket_hinge_x=hinge_x,
                                                module_end_x=proposal['module_length_mm'],
                                                bucket_extrusion_length=bucket_length),
                  geometry='Single-engine static Type 28 display; all local radii and actuator details are CAD_PROPOSAL.')
    (out_dir/(name+'-cad-proposal.json')).write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print('Saved',path.name,'with',count,'single-engine Type 28 solids',flush=True)
    return path,count


if __name__=='__main__':
    check(session.Parts.Work is None and session.Parts.Display is None,'Use a fresh NX batch session')
    build_single_engine_nozzle_state(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'Ground21',
                                     sys.argv[3] if len(sys.argv)>3 else None,
                                     sys.argv[4] if len(sys.argv)>4 else None)
