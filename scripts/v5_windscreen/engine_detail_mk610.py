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

    def extrude(points,length,label,color):
        nonlocal count
        engine_detail.extrude_polygon(part,points,length,label,color,(1.,0.,0.))
        count+=1

    core=spec['core']
    extrude(visual.annular_sector_yz(0.,0.,0.,core['case_inner_radius_mm'],
                                     core['case_outer_radius_mm'],*core['case_open_arc_degrees']),
            core['flange_length_mm'],'CoreCaseOpenSector',129)
    for row in spec['compressor_rotors']:
        points=visual.gear_outline_yz(row['x'],0.,0.,row['root_radius'],row['tip_radius'],row['teeth'])
        extrude(points,row['thickness'],f"Compressor{row['section']}_Rotor_{row['x']:04d}",216)
    for row in spec['compressor_stators']:
        points=visual.gear_outline_yz(row['x'],0.,0.,row['root_radius'],row['tip_radius'],row['teeth'],.5)
        extrude(points,row['thickness'],f"Compressor{row['section']}_Stator_{row['x']:04d}",129)

    combustor=spec['combustor']
    points=visual.annular_sector_yz(combustor['x'],0.,0.,combustor['inner_radius'],
                                    combustor['outer_radius'],*combustor['open_arc_degrees'])
    extrude(points,combustor['length'],'AnnularCombustorOpenSector',129)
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

    for row in spec['turbine_stators']:
        points=visual.gear_outline_yz(row['x'],0.,0.,row['root_radius'],row['tip_radius'],row['teeth'],.5)
        extrude(points,row['thickness'],f"Turbine{row['section']}_Stator_{row['x']:04d}",129)
    for row in spec['turbine_rotors']:
        points=visual.gear_outline_yz(row['x'],0.,0.,row['root_radius'],row['tip_radius'],row['teeth'])
        extrude(points,row['thickness'],f"Turbine{row['section']}_Rotor_{row['x']:04d}",216)

    diffuser=spec['diffuser']
    points=visual.annular_sector_yz(diffuser['x'],0.,0.,diffuser['inner_radius'],
                                    diffuser['outer_radius'],*diffuser['open_arc_degrees'])
    extrude(points,diffuser['length'],'ExhaustDiffuserOpenSector',129)
    after=spec['afterburner']
    points=visual.annular_sector_yz(after['duct_x'],0.,0.,core['case_inner_radius_mm'],
                                    core['case_outer_radius_mm'],*core['case_open_arc_degrees'])
    extrude(points,after['duct_length'],'AfterburnerDuctOpenSector',129)
    flame=after['flameholder']
    points=visual.gear_outline_yz(flame['x'],0.,0.,flame['root_radius'],flame['tip_radius'],flame['teeth'])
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
                  geometry_status='Station positions, radii and compressor stator outline counts are proposed.')
    (out_dir/(name+'-cad-proposal.json')).write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print('Saved',path.name,'with',count,'Mk 610 proposal solids',flush=True)
    return path


if __name__=='__main__':
    check(session.Parts.Work is None and session.Parts.Display is None,'Use a fresh NX batch session')
    build_engine_core(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'CM_L_EngineCoreMk610',
                      sys.argv[3] if len(sys.argv)>3 else None)
