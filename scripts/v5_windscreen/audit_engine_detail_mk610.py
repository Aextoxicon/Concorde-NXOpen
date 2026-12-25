"""Reopen and audit the local NX WCS Mk 610 proposal core in a separate NX session."""
import json
from pathlib import Path
import sys
import NXOpen as nx
import NXOpen.UF

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(here));sys.path.insert(0,str(repo/'experiments/windows'))
from windows import check,session,uf
import engine_visual_mk610 as visual

source=Path(sys.argv[1]).resolve();report=Path(sys.argv[2]).resolve()
check(not report.exists(),'Use a fresh Mk 610 audit report')
spec=json.loads((repo/'parameters'/'engine_visual_mk610.json').read_text(encoding='utf8'))
part,status=session.Parts.OpenBaseDisplay(str(source))
check(status.NumberUnloadedParts==0,'Unloaded Mk 610 core');status.Dispose()
bodies=list(part.Bodies);solids=[body for body in bodies if body.IsSolidBody]
check(len(bodies)==spec['expected_solids'] and len(solids)==spec['expected_solids'],
      ('Mk 610 bodies',len(bodies),len(solids)))
check(all(not feature.Suppressed and not feature.GetFeatureErrorMessages() for feature in part.Features),
      'Mk 610 feature health')
feature_names=[feature.Name for feature in part.Features]
half_width=float(spec['mount']['cutaway_half_width_mm'])
half_height=float(spec['mount']['cutaway_half_height_mm'])
names=feature_names
rotor_cooling_groups={name.split('_Cut_')[0] for name in names
                      if 'TurbineRepresentativeBladeCoolingHoles_' in name and '_Cut_' in name}
stator_cooling_groups={name.split('_Cut_')[0] for name in names
                       if name.startswith('HPTurbineRepresentativeBladeCoolingSlots_') and '_Cut_' in name}
groups={
    'spool_drums':sum(name.endswith('SpoolDrum') for name in names),
    'inlet_hollow_struts':sum(name.startswith('InletHollowPreSwirlStrut_') for name in names),
    'intercase_aerofoil_struts':sum(name.startswith('IntermediateCaseAerofoilStrut_') for name in names),
    'bearing_stations':sum(name.startswith('BearingStation_') for name in names),
    'accessory_gearboxes':sum(name.startswith('AccessoryGearbox_') for name in names),
    'p3_anti_ice_ducts':sum(name=='P3AntiIceBleedDuct' for name in names),
    'lp_compressor_rotors':sum(name.startswith('CompressorLP_Rotor_') for name in names),
    'hp_compressor_rotors':sum(name.startswith('CompressorHP_Rotor_') for name in names),
    'lp_compressor_stators':sum(name.startswith('CompressorLP_Stator_') for name in names),
    'hp_compressor_stators':sum(name.startswith('CompressorHP_Stator_') for name in names),
    'evaporator_outlets':sum(name.startswith('Evaporator_') for name in names),
    'evaporator_feed_tubes':sum(name.startswith('EvaporatorFeedTube_') for name in names),
    'hp_turbine_rotors':sum(name.startswith('TurbineHP_Rotor_') for name in names),
    'lp_turbine_rotors':sum(name.startswith('TurbineLP_Rotor_') for name in names),
    'turbine_stators':sum(name.startswith('Turbine') and '_Stator_' in name for name in names),
    'combustor_liners':sum(name.startswith('Combustor') and name.endswith('FlameTube') for name in names),
    'diffuser_outer_cases':sum(name=='ExhaustDiffuserOuterCase' for name in names),
    'diffuser_inner_cone_segments':sum(name.startswith('DiffuserInnerConeSegment_') for name in names),
    'diffuser_hollow_vanes':sum(name.startswith('ExhaustDiffuserHollowVane_') for name in names),
    'shaft_break_detectors':sum(name=='LP_ShaftBreakDetector' for name in names),
    'turbine_rotor_cooling_patterns':len(rotor_cooling_groups),
    'hp_stator_cooling_slot_patterns':len(stator_cooling_groups),
    'cooling_tool_features':sum('CoolingHoleTool_' in name or 'CoolingSlotTool_' in name for name in names),
    'afterburner_spray_bars':sum(name.startswith('AfterburnerSprayBar_') for name in names)
}
expected={'spool_drums':2,'inlet_hollow_struts':5,'intercase_aerofoil_struts':6,
          'bearing_stations':5,'accessory_gearboxes':2,'p3_anti_ice_ducts':1,
          'lp_compressor_rotors':7,'hp_compressor_rotors':7,'lp_compressor_stators':6,
          'hp_compressor_stators':7,'evaporator_outlets':32,'hp_turbine_rotors':1,
          'lp_turbine_rotors':1,'turbine_stators':2,'combustor_liners':2,
          'evaporator_feed_tubes':16,'diffuser_outer_cases':1,'diffuser_inner_cone_segments':4,
          'diffuser_hollow_vanes':10,'shaft_break_detectors':1,
          'turbine_rotor_cooling_patterns':2,'hp_stator_cooling_slot_patterns':1,
          'cooling_tool_features':47,'afterburner_spray_bars':12}
check(groups==expected,(groups,expected))
boxes=[]
for index,body in enumerate(solids,1):
    name=f'solid_body_{index:03d}'
    low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(body.Tag,0)
    high=[value+length for value,length in zip(low,size)]
    check(all(abs(axes[i][i]-1.)<1e-6 for i in range(3)),axes)
    check(low[0]>=-.02 and high[0]<=spec['core']['display_length_mm']+.02,(name,low,high))
    check(low[1]>=-half_width-.02 and high[1]<=half_width+.02 and
          low[2]>=-half_height-.02 and high[2]<=half_height+.02,(name,low,high))
    boxes.append(dict(feature=name,body_index=index,low=list(low),high=high))
low=[min(item['low'][i] for item in boxes) for i in range(3)]
high=[max(item['high'][i] for item in boxes) for i in range(3)]
check(abs(low[0])<.02 and abs(high[0]-spec['core']['display_length_mm'])<.02,(low,high))
data=dict(part=source.name,model=spec['model'],coordinate_system=spec['coordinate_system'],
          evidence='CAD_PROPOSAL geometry; source_facts are separately identified',
          source_facts=spec['source_facts'],row_counts=groups,
          core_flange_length_mm=spec['core']['flange_length_mm'],
          display_length_mm=spec['core']['display_length_mm'],bounds_low=low,bounds_high=high,
          bounds_size=[b-a for a,b in zip(low,high)],solid_bodies=len(solids),
          feature_count=len(feature_names),unloaded=0,bodies=boxes)
report.write_text(json.dumps(data,indent=2),encoding='utf8')
print('PASS Mk 610 local core',len(solids),'solids',groups,flush=True)
