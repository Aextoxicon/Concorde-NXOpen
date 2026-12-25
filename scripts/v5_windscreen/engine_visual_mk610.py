"""NX WCS section outlines and topology checks for the Mk 610 display proposal."""
import math


def circle_outline_yz(x,center_y,center_z,radius,count=48,phase=0.):
    if radius<=0 or count<3:raise ValueError((radius,count))
    return [(x,center_y+radius*math.cos(phase+i*2*math.pi/count),
             center_z+radius*math.sin(phase+i*2*math.pi/count)) for i in range(count)]


def gear_outline_yz(x,center_y,center_z,root_radius,tip_radius,teeth,phase=0.):
    if teeth<3 or not 0<root_radius<tip_radius:raise ValueError((root_radius,tip_radius,teeth))
    points=[];step=2*math.pi/teeth
    for i in range(teeth):
        angle=phase+i*step
        for fraction,radius in ((0.,root_radius),(.18,tip_radius),(.52,tip_radius),(.72,root_radius)):
            a=angle+fraction*step
            points.append((x,center_y+radius*math.cos(a),center_z+radius*math.sin(a)))
    return points


def annular_sector_yz(x,center_y,center_z,inner_radius,outer_radius,start_degrees,end_degrees,count=64):
    if not 0<inner_radius<outer_radius or end_degrees<=start_degrees or count<2:
        raise ValueError((inner_radius,outer_radius,start_degrees,end_degrees,count))
    angles=[math.radians(start_degrees+(end_degrees-start_degrees)*i/count) for i in range(count+1)]
    outer=[(x,center_y+outer_radius*math.cos(a),center_z+outer_radius*math.sin(a)) for a in angles]
    inner=[(x,center_y+inner_radius*math.cos(a),center_z+inner_radius*math.sin(a)) for a in reversed(angles)]
    return outer+inner


def source_rotor_counts(spec):
    return {section:sum(row['section']==section for row in spec['compressor_rotors'])
            for section in ('LP','HP')}


def solid_count(spec):
    combustor=spec['combustor'];after=spec['afterburner']
    return (5+len(spec['compressor_rotors'])+len(spec['compressor_stators'])+
            combustor['nozzle_count']*combustor['outlets_per_nozzle']+
            len(spec['turbine_rotors'])+len(spec['turbine_stators'])+
            after['spray_bar_count'])


def solid_intervals(spec):
    core=spec['core'];items=[(0.,core['flange_length_mm'],'core-case')]
    for key in ('compressor_rotors','compressor_stators','turbine_rotors','turbine_stators'):
        items.extend((row['x'],row['x']+row['thickness'],f'{key}:{i}') for i,row in enumerate(spec[key],1))
    combustor=spec['combustor'];items.append((combustor['x'],combustor['x']+combustor['length'],'combustor'))
    nozzles=combustor['nozzle_x'];items.append((nozzles,nozzles+combustor['nozzle_outlet_length'],'evaporators'))
    diffuser=spec['diffuser'];items.append((diffuser['x'],diffuser['x']+diffuser['length'],'diffuser'))
    after=spec['afterburner'];items.append((after['duct_x'],after['duct_x']+after['duct_length'],'afterburner-duct'))
    flame=after['flameholder'];items.append((flame['x'],flame['x']+flame['thickness'],'flameholder'))
    items.extend((after['spray_bar_x'],after['spray_bar_x']+after['spray_bar_length'],f'spray-bar:{i}')
                 for i in range(after['spray_bar_count']))
    return items


def validate_spec(spec):
    facts=spec['source_facts'];core=spec['core'];combustor=spec['combustor']
    rotors=source_rotor_counts(spec)
    if rotors!={'LP':facts['lp_compressor_rotor_rows'],'HP':facts['hp_compressor_rotor_rows']}:
        raise ValueError(('compressor rotor count',rotors))
    stator_counts={section:sum(row['section']==section for row in spec['compressor_stators'])
                   for section in ('LP','HP')}
    if stator_counts!={'LP':facts['lp_compressor_stator_rows'],'HP':7}:
        raise ValueError(('stator rows; HP seven rows are visual proposal',stator_counts))
    if len(spec['turbine_rotors'])!=2 or len(spec['turbine_stators'])!=2:
        raise ValueError('Mk 610 turbine should be one HP and one LP stage')
    if combustor['nozzle_count']!=facts['combustor_evaporator_nozzles']:
        raise ValueError(('evaporator nozzle count',combustor['nozzle_count']))
    if solid_count(spec)!=spec['expected_solids']:
        raise ValueError(('body count',solid_count(spec),spec['expected_solids']))
    if any(start<0 or end>core['display_length_mm'] or end<=start for start,end,_ in solid_intervals(spec)):
        raise ValueError('Module element falls outside the display envelope')
    if max(row['x']+row['thickness'] for row in
           spec['compressor_rotors']+spec['compressor_stators']+
           spec['turbine_rotors']+spec['turbine_stators'])>core['flange_length_mm']:
        raise ValueError('Core row exceeds the public flange-to-flange envelope')
    return True
