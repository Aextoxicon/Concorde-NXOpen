"""Build static Type 28 TRA display states from public topology and proposed detail geometry."""
import json
import math
from pathlib import Path
import sys

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(here));sys.path.insert(0,str(repo/'experiments/windows'))
import NXOpen as nx
import engine_detail
import engine_visual_mk610 as visual
from windows import check,session,update

STATES={
    'Ground21':('ground_bucket_angle_deg',False),
    'Supersonic0':('supersonic_bucket_angle_deg',False),
    'ReverseProposal':('reverse_linkage_angle_deg',True)
}


def rectangle_xz(y,x0,x1,z0,z1):
    return [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]


def build_type28_nozzle_state(out_dir,state,name=None,config_path=None):
    if state not in STATES:raise ValueError(state)
    out_dir=Path(out_dir).resolve();out_dir.mkdir(parents=True,exist_ok=True)
    spec_path=Path(config_path).resolve() if config_path else repo/'parameters'/'engine_visual_mk610.json'
    spec=json.loads(spec_path.read_text(encoding='utf8'))
    data=spec['type28_nozzle'];published=data['published'];proposal=data['proposal']
    state_key,is_reverse=STATES[state]
    angle=float(published[state_key]) if not is_reverse else float(proposal[state_key])
    name=name or f"CM_L_Type28DualNozzle_{state}"
    path=out_dir/(name+'.prt')
    if path.exists():raise FileExistsError(path)
    part=session.Parts.NewDisplay(str(path),nx.Part.Units.Millimeters)
    count=0;engines=(0.,float(proposal['engine_center_spacing_mm']))
    petal_count=int(proposal['petal_count']);gap=float(proposal['petal_edge_gap_deg'])

    def extrude(points,length,label,color,direction=(1.,0.,0.)):
        nonlocal count
        engine_detail.extrude_polygon(part,points,length,label,color,direction);count+=1

    for engine_index,center_y in enumerate(engines,1):
        for stage_index,stage in enumerate(proposal['primary_stages'],1):
            step=360./petal_count
            for petal in range(petal_count):
                start=petal*step+gap/2;end=(petal+1)*step-gap/2
                points=visual.annular_sector_yz(stage['x'],center_y,0.,stage['inner_radius'],
                                                stage['outer_radius'],start,end,12)
                extrude(points,stage['length'],
                        f"PrimaryConvergentPetal_E{engine_index}_{stage_index}_{petal+1:02d}",180)
        for ring_index,(x,inner,outer) in enumerate((
                (0.,proposal['primary_stages'][0]['outer_radius'],
                 proposal['primary_stages'][0]['outer_radius']+15.),
                (sum(stage['length'] for stage in proposal['primary_stages'])-20.,
                 proposal['primary_stages'][-1]['outer_radius'],
                 proposal['primary_stages'][-1]['outer_radius']+15.)),1):
            points=visual.annular_sector_yz(x,center_y,0.,inner,outer,
                                            *spec['core']['case_open_arc_degrees'])
            extrude(points,20.,f"PrimaryNozzleSupportRing_E{engine_index}_{ring_index}",129)
        for pin in range(int(published['primary_pins_per_engine'])):
            pin_angle=2*math.pi*pin/published['primary_pins_per_engine']
            y=center_y+430.*math.cos(pin_angle)
            z=430.*math.sin(pin_angle)
            points=visual.circle_outline_yz(0.,y,z,8.,16)
            extrude(points,35.,f"PrimaryNozzlePin_E{engine_index}_{pin+1}",164)
        for actuator in range(int(proposal['primary_actuators_per_engine'])):
            actuator_angle=2*math.pi*actuator/proposal['primary_actuators_per_engine']
            y=center_y+470.*math.cos(actuator_angle)
            z=470.*math.sin(actuator_angle)
            stroke=abs(angle)*.8
            points=visual.circle_outline_yz(150.+stroke,y,z,12.,16)
            extrude(points,180.,f"PrimaryAirActuator_E{engine_index}_{actuator+1}",201)
        points=visual.annular_sector_yz(proposal['module_length_mm']-30.,center_y,0.,
                                        proposal['bucket_inner_radius_mm'],
                                        proposal['exit_support_outer_radius_mm'],
                                        *spec['core']['case_open_arc_degrees'])
        extrude(points,30.,f"Type28SecondaryExitSupport_E{engine_index}",129)

    hinge_x=float(proposal['bucket_hinge_x']);inner=float(proposal['bucket_inner_radius_mm'])
    outer=float(proposal['bucket_outer_radius_mm']);dual_center=engines[0]+engines[1]/2
    bucket_length=float(proposal['module_length_mm'])-hinge_x
    bucket_span=float(proposal['bucket_arc_span_degrees'])
    for bucket in range(2):
        center_angle=(90. if bucket==0 else 270.)+angle
        start,end=center_angle-bucket_span/2,center_angle+bucket_span/2
        points=visual.annular_sector_yz(hinge_x,dual_center,0.,inner,outer,start,end)
        extrude(points,bucket_length,f"SecondaryClamshellBucket_{bucket+1}",186,(1.,0.,0.))

    motor_x=hinge_x-140.
    motor_y=dual_center-65.
    points=visual.rectangle_outline_yz(motor_x,motor_y,-520.,130.,90.)
    extrude(points,220.,'Type28SecondaryAirMotor',129)
    for screw in range(int(proposal['ball_screw_count'])):
        points=visual.circle_outline_yz(motor_x+220.,motor_y,-520.+screw*70.,9.,16)
        extrude(points,330.,f"Type28BallScrew_{screw+1}",216)

    if is_reverse:
        points=rectangle_xz(dual_center-published['dual_secondary_width_mm']/2,
                            proposal['module_length_mm']-250.,
                            proposal['module_length_mm']-210.,-outer,outer)
        extrude(points,published['dual_secondary_width_mm'],
                'Type28ReverseFlowDeflector',190,(0.,1.,0.))

    update()
    solids=[body for body in part.Bodies if body.IsSolidBody]
    check(len(solids)==count and all(not feature.Suppressed and not feature.GetFeatureErrorMessages()
                                     for feature in part.Features),(len(solids),count))
    part.ModelingViews.WorkView.Fit()
    part.Save(nx.BasePart.SaveComponents.FalseValue,nx.BasePart.CloseAfterSave.FalseValue).Dispose()
    manifest=dict(part=path.name,state=state,bucket_state_angle_deg=angle,
                  state_evidence='Published ground/supersonic angles; reverse linkage angle is CAD_PROPOSAL.',
                  source_dimensions=dict(width_mm=published['dual_secondary_width_mm'],
                                         height_mm=published['dual_secondary_height_mm']),
                  proposed_center_spacing_mm=proposal['engine_center_spacing_mm'],
                  published_dual_envelope_mm=[published['dual_secondary_width_mm'],
                                               published['dual_secondary_height_mm']],
                  proposed_axial_module_length_mm=proposal['module_length_mm'],
                  solids=count,geometry='Static display parts; not a motion or flow model.')
    (out_dir/(name+'-cad-proposal.json')).write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print('Saved',path.name,'with',count,'Type 28 display solids',flush=True)
    return path,count


if __name__=='__main__':
    check(session.Parts.Work is None and session.Parts.Display is None,'Use a fresh NX batch session')
    out=sys.argv[1];state=sys.argv[2] if len(sys.argv)>2 else 'Ground21'
    build_type28_nozzle_state(out,state,sys.argv[3] if len(sys.argv)>3 else None,
                              sys.argv[4] if len(sys.argv)>4 else None)
