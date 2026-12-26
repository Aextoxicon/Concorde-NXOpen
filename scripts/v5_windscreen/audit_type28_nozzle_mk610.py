"""Independently audit the three static Type 28 dual-nozzle display states."""
import json
from pathlib import Path
import sys
import NXOpen
import NXOpen.UF

repo=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(repo/'experiments/windows'))
from windows import check,session,uf

assembly=Path(sys.argv[1]).resolve();report=Path(sys.argv[2]).resolve()
check(not report.exists(),'Use a fresh Type 28 audit report')
spec=json.loads((repo/'parameters'/'engine_visual_mk610.json').read_text(encoding='utf8'))
data=spec['type28_nozzle'];published=data['published'];proposal=data['proposal']
state_names=('Ground21','Supersonic0','ReverseProposal');results={}
for state in state_names:
    part_path=assembly/f'CM_L_Type28DualNozzle_{state}.prt'
    part,status=session.Parts.OpenBaseDisplay(str(part_path))
    try:check(status.NumberUnloadedParts==0,part_path.name)
    finally:status.Dispose()
    features=list(part.Features);names=[feature.Name for feature in features]
    check(all(not feature.Suppressed and not feature.GetFeatureErrorMessages() for feature in features),
          (state,'feature health'))
    bodies=[body for body in part.Bodies if body.IsSolidBody]
    expected=95 if state=='ReverseProposal' else 94
    check(len(bodies)==expected,(state,len(bodies),expected))
    counts={
        'primary_petals':sum(name.startswith('PrimaryConvergentPetal_') for name in names),
        'primary_support_rings':sum(name.startswith('PrimaryNozzleSupportRing_') for name in names),
        'primary_pins':sum(name.startswith('PrimaryNozzlePin_') for name in names),
        'primary_air_actuators':sum(name.startswith('PrimaryAirActuator_') for name in names),
        'secondary_buckets':sum(name.startswith('SecondaryClamshellBucket_') for name in names),
        'secondary_exit_supports':sum(name.startswith('Type28SecondaryExitSupport_') for name in names),
        'air_motors':sum(name=='Type28SecondaryAirMotor' for name in names),
        'ball_screws':sum(name.startswith('Type28BallScrew_') for name in names),
        'reverse_deflectors':sum(name=='Type28ReverseFlowDeflector' for name in names)
    }
    reverse=1 if state=='ReverseProposal' else 0
    expected_counts={'primary_petals':72,'primary_support_rings':4,'primary_pins':6,
                     'primary_air_actuators':6,'secondary_buckets':2,
                     'secondary_exit_supports':2,'air_motors':1,'ball_screws':1,
                     'reverse_deflectors':reverse}
    check(counts==expected_counts,(state,counts,expected_counts))
    bucket_boxes=[]
    for feature in features:
        if not feature.Name.startswith('SecondaryClamshellBucket_'):continue
        feature_bodies=list(feature.GetBodies() or [])
        check(len(feature_bodies)==1,(state,feature.Name,len(feature_bodies)))
        low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(feature_bodies[0].Tag,0)
        check(all(abs(float(axes[i][i])-1.)<1e-6 for i in range(3)),(state,feature.Name,axes))
        bucket_boxes.append(dict(name=feature.Name,low=[float(x) for x in low],
                                 size=[float(x) for x in size]))
    check(len(bucket_boxes)==2,(state,'bucket feature count',len(bucket_boxes)))
    expected_bucket_length=proposal['module_length_mm']-proposal['bucket_hinge_x']
    check(all(abs(item['size'][0]-expected_bucket_length)<.1 and
              item['size'][1]<=2*proposal['bucket_outer_radius_mm']+.1 and
              item['size'][2]<=2*proposal['bucket_outer_radius_mm']+.1
              for item in bucket_boxes),(state,bucket_boxes,expected_bucket_length))
    support_boxes=[]
    for feature in features:
        if not feature.Name.startswith('Type28SecondaryExitSupport_'):continue
        feature_bodies=list(feature.GetBodies() or [])
        check(len(feature_bodies)==1,(state,feature.Name,len(feature_bodies)))
        low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(feature_bodies[0].Tag,0)
        check(all(abs(float(axes[i][i])-1.)<1e-6 for i in range(3)),(state,feature.Name,axes))
        support_boxes.append(dict(name=feature.Name,low=[float(x) for x in low],
                                  size=[float(x) for x in size]))
    check(len(support_boxes)==2,(state,'support feature count',len(support_boxes)))
    check(all(abs(item['size'][0]-30.)<.1 for item in support_boxes),(state,support_boxes))
    boxes=[]
    for index,body in enumerate(bodies,1):
        low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(body.Tag,0)
        high=[value+length for value,length in zip(low,size)]
        boxes.append((low,high))
    low=[min(box[0][axis] for box in boxes) for axis in range(3)]
    high=[max(box[1][axis] for box in boxes) for axis in range(3)]
    check(abs(low[0])<.05 and abs(high[0]-proposal['module_length_mm'])<.05,(state,low,high))
    check((high[1]-low[1])<=published['dual_secondary_width_mm']+.1,(state,low,high))
    check((high[2]-low[2])<=published['dual_secondary_height_mm']+.1,(state,low,high))
    expected_y_low=proposal['engine_center_spacing_mm']/2-published['dual_secondary_width_mm']/2
    expected_y_high=expected_y_low+published['dual_secondary_width_mm']
    check(low[1]>=expected_y_low-.1 and high[1]<=expected_y_high+.1,(state,low,high))
    manifest=json.loads((assembly/f'CM_L_Type28DualNozzle_{state}-cad-proposal.json').read_text(encoding='utf8'))
    check(manifest['state']==state and manifest['solids']==expected,(state,manifest))
    results[state]=dict(part=part_path.name,solids=len(bodies),feature_count=len(features),
                        state_angle_deg=manifest['bucket_state_angle_deg'],
                        bounds_low=low,bounds_high=high,bounds_size=[b-a for a,b in zip(low,high)],
                        feature_counts=counts,bucket_boxes=bucket_boxes,
                        support_boxes=support_boxes)

report.write_text(json.dumps(dict(coordinate_system='NX WCS local nozzle modules',
                                  source_facts=dict(width_mm=published['dual_secondary_width_mm'],
                                                    height_mm=published['dual_secondary_height_mm'],
                                                    ground_angle_deg=published['ground_bucket_angle_deg'],
                                                    supersonic_angle_deg=published['supersonic_bucket_angle_deg']),
                                  reverse_angle_status='CAD_PROPOSAL; public source states closed buckets, not a numeric angle.',
                                  states=results),indent=2),encoding='utf8')
print('PASS Type 28 static states',[(state,results[state]['solids']) for state in state_names],flush=True)
