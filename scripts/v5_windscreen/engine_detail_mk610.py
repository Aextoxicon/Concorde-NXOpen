"""Build a local NX WCS Mk 610 cutaway module from public topology and proposed dimensions."""
import json
import math
from pathlib import Path
import sys

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(here));sys.path.insert(0,str(repo/'experiments/windows'));sys.path.insert(0,str(repo/'src'))
import NXOpen as nx
import engine_detail
import engine_visual_mk610 as visual
from windows import check,option,session,update


def build_engine_core(out_dir,name='CM_L_EngineCoreMk610',config_path=None):
    out_dir=Path(out_dir).resolve();out_dir.mkdir(parents=True,exist_ok=True)
    path=out_dir/(name+'.prt')
    if path.exists():raise FileExistsError(path)
    config_path=Path(config_path).resolve() if config_path else repo/'parameters'/'engine_visual_mk610.json'
    spec=json.loads(config_path.read_text(encoding='utf8'))
    visual.validate_spec(spec)
    part=session.Parts.NewDisplay(str(path),nx.Part.Units.Millimeters)
    count=0

    def extrude(points,length,label,color,direction=(1.,0.,0.)):
        nonlocal count
        body=engine_detail.extrude_polygon(part,points,length,label,color,direction)
        count+=1
        return body

    def tool(points,length,label,direction=(1.,0.,0.)):
        return engine_detail.extrude_polygon(part,points,length,label,129,direction)

    def subtract_tools(target,tools,label):
        features,_,_=part.Features.CreateSubtractFeature(target,False,tools,False,False)
        check(len(features)==len(tools),(label,len(features),len(tools)))
        for index,feature in enumerate(features,1):
            feature.SetName(f"{label}_Cut_{index:02d}")
            check(not feature.GetFeatureErrorMessages(),feature.Name)
        return features

    core=spec['core']
    cut_arc=core['case_open_arc_degrees']
    spools={row['section']:row for row in spec['spools']}
    material=spec['material_display'];support=spec['support_structures']

    hp_rotors=sorted((row for row in spec['compressor_rotors'] if row['section']=='HP'),
                     key=lambda row:row['x'])
    hp_stators=sorted((row for row in spec['compressor_stators'] if row['section']=='HP'),
                      key=lambda row:row['x'])
    hp_rotor_index={row['x']:index for index,row in enumerate(hp_rotors,1)}
    hp_stator_index={row['x']:index for index,row in enumerate(hp_stators,1)}

    def compressor_color(row,is_stator=False):
        if row['section']=='LP':return material['lp_titanium_color']
        rank=hp_stator_index[row['x']] if is_stator else hp_rotor_index[row['x']]
        return (material['hp_titanium_color'] if rank<=material['hp_front_titanium_rows']
                else material['hp_rear_nimonic90_color'])

    extrude(visual.annular_sector_yz(0.,0.,0.,core['case_inner_radius_mm'],
                                     core['case_outer_radius_mm'],*cut_arc),
            core['flange_length_mm'],'CoreCaseOpenSector',129)
    for spool in spec['spools']:
        points=visual.annular_sector_yz(spool['x'],0.,0.,spool['inner_radius'],spool['outer_radius'],*cut_arc)
        extrude(points,spool['length'],f"{spool['section']}SpoolDrum",216)

    inlet=support['inlet']
    for index in range(inlet['strut_count']):
        angle=360.*index/inlet['strut_count'];radians=math.radians(angle)
        points=visual.radial_vane_profile_yz(inlet['x'],0.,0.,inlet['inner_radius'],angle,
                                              inlet['chord'],inlet['thickness'],inlet['wall'])
        extrude(points,inlet['outer_radius']-inlet['inner_radius'],
                f"InletHollowPreSwirlStrut_{index+1:02d}",material['lp_titanium_color'],
                (0.,math.cos(radians),math.sin(radians)))
    intercase=support['intercase']
    for index in range(intercase['strut_count']):
        angle=360.*index/intercase['strut_count'];radians=math.radians(angle)
        points=visual.radial_vane_profile_yz(intercase['x'],0.,0.,intercase['inner_radius'],angle,
                                              intercase['chord'],intercase['thickness'])
        extrude(points,intercase['outer_radius']-intercase['inner_radius'],
                f"IntermediateCaseAerofoilStrut_{index+1:02d}",material['lp_titanium_color'],
                (0.,math.cos(radians),math.sin(radians)))
    for bearing in support['bearings']:
        spool=spools[bearing['section']]
        points=visual.annular_sector_yz(bearing['x'],0.,0.,spool['outer_radius'],
                                        spool['stator_bore_radius'],*cut_arc)
        extrude(points,bearing['length'],f"BearingStation_{bearing['number']}",186)
    for box in support['gearboxes']:
        points=visual.rectangle_outline_yz(box['x'],box['center_y'],box['center_z'],
                                           box['width_y'],box['height_z'])
        extrude(points,box['length'],f"AccessoryGearbox_{box['side']}",129)
    p3=support['p3_anti_ice_duct']
    points=visual.circle_outline_yz(p3['x'],p3['center_y'],p3['center_z'],p3['radius'],24)
    extrude(points,p3['length'],'P3AntiIceBleedDuct',129)

    for row in spec['compressor_rotors']:
        sweep=5. if row['section']=='LP' else 8.
        points=visual.swept_blade_sector_outline_yz(row['x'],0.,0.,spools[row['section']]['outer_radius'],
                                                    row['root_radius'],row['tip_radius'],row['teeth'],
                                                    *cut_arc,sweep_degrees=sweep)
        extrude(points,row['thickness'],f"Compressor{row['section']}_Rotor_{row['x']:04d}",
                compressor_color(row))
    for row in spec['compressor_stators']:
        sweep=-5. if row['section']=='LP' else -8.
        points=visual.swept_blade_sector_outline_yz(row['x'],0.,0.,spools[row['section']]['stator_bore_radius'],
                                                    row['root_radius'],row['tip_radius'],row['teeth'],
                                                    *cut_arc,phase=.5,sweep_degrees=sweep)
        extrude(points,row['thickness'],f"Compressor{row['section']}_Stator_{row['x']:04d}",
                compressor_color(row,True))

    combustor=spec['combustor']
    for label,key in (('Inner','inner_liner'),('Outer','outer_liner')):
        liner=combustor[key]
        points=visual.annular_sector_yz(combustor['x'],0.,0.,liner['inner_radius'],
                                        liner['outer_radius'],*cut_arc)
        extrude(points,combustor['length'],f"Combustor{label}FlameTube",material['combustor_nickel_alloy_color'])
    for nozzle in range(combustor['nozzle_count']):
        angle=2*math.pi*nozzle/combustor['nozzle_count']
        y=combustor['nozzle_orbit_radius']*math.cos(angle)
        z=combustor['nozzle_orbit_radius']*math.sin(angle)
        points=visual.circle_outline_yz(combustor['nozzle_x']-combustor['evaporator_feed_length'],
                                        y,z,combustor['evaporator_feed_radius'],16)
        extrude(points,combustor['evaporator_feed_length'],
                f"EvaporatorFeedTube_{nozzle+1:02d}",material['combustor_nickel_alloy_color'])
    for nozzle in range(combustor['nozzle_count']):
        angle=2*math.pi*nozzle/combustor['nozzle_count']
        base_y=combustor['nozzle_orbit_radius']*math.cos(angle)
        base_z=combustor['nozzle_orbit_radius']*math.sin(angle)
        tangent_y=-math.sin(angle);tangent_z=math.cos(angle)
        for outlet,sign in enumerate((-1.,1.),1):
            y=base_y+sign*combustor['nozzle_pair_offset']*tangent_y
            z=base_z+sign*combustor['nozzle_pair_offset']*tangent_z
            points=visual.circle_outline_yz(combustor['nozzle_x'],y,z,
                                            combustor['nozzle_outlet_radius'],16)
            extrude(points,combustor['nozzle_outlet_length'],
                    f"Evaporator_{nozzle+1:02d}_Outlet_{outlet}",186)

    turbine_stator_bodies={}
    for row in spec['turbine_stators']:
        points=visual.swept_blade_sector_outline_yz(row['x'],0.,0.,spools[row['section']]['stator_bore_radius'],
                                                    row['root_radius'],row['tip_radius'],row['teeth'],
                                                    *cut_arc,phase=.5,sweep_degrees=-10.)
        turbine_stator_bodies[row['section']]=extrude(
            points,row['thickness'],f"Turbine{row['section']}_Stator_{row['x']:04d}",
            material['turbine_nimonic_cooled_color'])
    turbine_rotor_bodies={}
    for row in spec['turbine_rotors']:
        points=visual.swept_blade_sector_outline_yz(row['x'],0.,0.,spools[row['section']]['outer_radius'],
                                                    row['root_radius'],row['tip_radius'],row['teeth'],
                                                    *cut_arc,sweep_degrees=10.)
        turbine_rotor_bodies[row['section']]=extrude(
            points,row['thickness'],f"Turbine{row['section']}_Rotor_{row['x']:04d}",
            material['turbine_nimonic_cooled_color'])

    cooling=spec['cooling_detail']
    for row in spec['turbine_rotors']:
        count_holes=cooling[f"{row['section'].lower()}_holes_per_representative_blade"]
        step=2*math.pi/row['teeth'];target=math.radians(cooling['sample_blade_angle_degrees'])
        tooth=round(target/step-.35);angle=math.degrees((tooth+.35)*step)
        first=row['root_radius']+10.;last=row['tip_radius']-10.
        tools=[]
        for index in range(count_holes):
            radius=first+(last-first)*(index+.5)/count_holes
            y=radius*math.cos(math.radians(angle));z=radius*math.sin(math.radians(angle))
            points=visual.circle_outline_yz(row['x']-1.,y,z,cooling['hole_radius_mm'],12)
            tools.append(tool(points,row['thickness']+2.,
                              f"{row['section']}TurbineCoolingHoleTool_{index+1:02d}"))
        subtract_tools(turbine_rotor_bodies[row['section']],tools,
                       f"{row['section']}TurbineRepresentativeBladeCoolingHoles_{count_holes}")

    hp_stator=next(row for row in spec['turbine_stators'] if row['section']=='HP')
    stator_phase=.5;hole_angle=math.radians(cooling['sample_blade_angle_degrees'])
    tooth_step=2*math.pi/hp_stator['teeth']
    tooth=round((hole_angle-stator_phase)/tooth_step-.35)
    slot_angle=math.degrees(stator_phase+(tooth+.35)*tooth_step)
    slot_count=cooling['hp_cooling_slots_per_representative_blade']
    tools=[];first=hp_stator['root_radius']+10.;last=hp_stator['tip_radius']-10.
    for index in range(slot_count):
        radius=first+(last-first)*(index+.5)/slot_count
        points=visual.radial_slot_outline_yz(hp_stator['x']-1.,0.,0.,radius,slot_angle,
                                              cooling['slot_radial_length_mm'],
                                              cooling['slot_tangential_width_mm'])
        tools.append(tool(points,hp_stator['thickness']+2.,
                          f"HPTurbineStatorCoolingSlotTool_{index+1:02d}"))
    subtract_tools(turbine_stator_bodies['HP'],tools,
                   f"HPTurbineRepresentativeBladeCoolingSlots_{slot_count}")

    diffuser=spec['diffuser']
    points=visual.annular_sector_yz(diffuser['x'],0.,0.,diffuser['outer_case_inner_radius'],
                                    diffuser['outer_case_outer_radius'],*cut_arc)
    extrude(points,diffuser['length'],'ExhaustDiffuserOuterCase',129)
    cone=diffuser['inner_cone'];segment_length=diffuser['length']/cone['segments']
    for segment in range(cone['segments']):
        fraction=(segment+.5)/cone['segments']
        inner=cone['inner_start_radius']+(cone['inner_end_radius']-cone['inner_start_radius'])*fraction
        outer=cone['outer_start_radius']+(cone['outer_end_radius']-cone['outer_start_radius'])*fraction
        points=visual.annular_sector_yz(diffuser['x']+segment*segment_length,0.,0.,inner,outer,*cut_arc)
        extrude(points,segment_length,f"DiffuserInnerConeSegment_{segment+1:02d}",186)
    for index in range(diffuser['vane_count']):
        angle=360.*index/diffuser['vane_count'];radians=math.radians(angle)
        points=visual.radial_vane_profile_yz(diffuser['vane_x'],0.,0.,diffuser['vane_inner_radius'],
                                              angle,diffuser['vane_chord'],diffuser['vane_thickness'],2.)
        extrude(points,diffuser['vane_outer_radius']-diffuser['vane_inner_radius'],
                f"ExhaustDiffuserHollowVane_{index+1:02d}",129,
                (0.,math.cos(radians),math.sin(radians)))
    lp_spool=spools['LP']
    points=visual.annular_sector_yz(diffuser['shaft_break_detector_x'],0.,0.,lp_spool['outer_radius'],
                                    lp_spool['stator_bore_radius'],*cut_arc)
    extrude(points,diffuser['shaft_break_detector_length'],'LP_ShaftBreakDetector',186)
    after=spec['afterburner']
    points=visual.annular_sector_yz(after['duct_x'],0.,0.,core['case_inner_radius_mm'],
                                    core['case_outer_radius_mm'],*core['case_open_arc_degrees'])
    extrude(points,after['duct_length'],'AfterburnerDuctOpenSector',129)
    flame=after['flameholder']
    points=visual.gear_sector_outline_yz(flame['x'],0.,0.,flame['hub_radius'],flame['root_radius'],
                                         flame['tip_radius'],flame['teeth'],*cut_arc)
    extrude(points,flame['thickness'],'AfterburnerFlameholderRing',216)
    for bar in range(after['spray_bar_count']):
        angle=2*math.pi*bar/after['spray_bar_count']
        y=after['spray_bar_orbit_radius']*math.cos(angle)
        z=after['spray_bar_orbit_radius']*math.sin(angle)
        points=visual.circle_outline_yz(after['spray_bar_x'],y,z,after['spray_bar_radius'],16)
        extrude(points,after['spray_bar_length'],f"AfterburnerSprayBar_{bar+1:02d}",186)

    update()
    solids=[body for body in part.Bodies if body.IsSolidBody]
    check(len(solids)==count==spec['expected_solids'],(len(solids),count,spec['expected_solids']))
    check(all(not feature.Suppressed and not feature.GetFeatureErrorMessages() for feature in part.Features),
          'Mk 610 NX features')
    part.ModelingViews.WorkView.Fit()
    part.Save(nx.BasePart.SaveComponents.FalseValue,nx.BasePart.CloseAfterSave.FalseValue).Dispose()
    manifest=dict(part=path.name,model=spec['model'],evidence='CAD_PROPOSAL',
                  source_facts=spec['source_facts'],coordinate_system=spec['coordinate_system'],
                  core_flange_length_mm=core['flange_length_mm'],
                  display_length_mm=core['display_length_mm'],solid_bodies=count,
                  cooling_detail=dict(hp_holes_per_sample_blade=cooling['hp_holes_per_representative_blade'],
                                      lp_holes_per_sample_blade=cooling['lp_holes_per_representative_blade'],
                                      hp_slots_per_sample_blade=slot_count,
                                      scope='Cooling details are cut into one representative blade per turbine row.'),
                  geometry_status='Station positions, radii, blade profiles and unlocated details are proposed.')
    (out_dir/(name+'-cad-proposal.json')).write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print('Saved',path.name,'with',count,'Mk 610 proposal solids',flush=True)
    return path


if __name__=='__main__':
    check(session.Parts.Work is None and session.Parts.Display is None,'Use a fresh NX batch session')
    build_engine_core(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'CM_L_EngineCoreMk610',
                      sys.argv[3] if len(sys.argv)>3 else None)
