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


def gear_sector_outline_yz(x,center_y,center_z,hub_radius,root_radius,tip_radius,teeth,
                           start_degrees,end_degrees,phase=0.):
    if teeth<3 or not 0<hub_radius<root_radius<tip_radius or end_degrees<=start_degrees:
        raise ValueError((hub_radius,root_radius,tip_radius,teeth,start_degrees,end_degrees))
    step=2*math.pi/teeth;start=math.radians(start_degrees);end=math.radians(end_degrees)
    first=math.floor((start-phase)/step)-1;last=math.ceil((end-phase)/step)+1
    outer=[(start,root_radius)]
    for tooth in range(first,last+1):
        for fraction,radius in ((0.,root_radius),(.18,tip_radius),(.52,tip_radius),(.72,root_radius)):
            angle=phase+(tooth+fraction)*step
            if start<angle<end:outer.append((angle,radius))
    outer.append((end,root_radius))
    inner_steps=max(12,math.ceil((end-start)/step*2))
    inner=[(end-(end-start)*index/inner_steps,hub_radius)
           for index in range(inner_steps+1)]
    return [(x,center_y+radius*math.cos(angle),center_z+radius*math.sin(angle))
            for angle,radius in outer+inner]


def swept_blade_sector_outline_yz(x,center_y,center_z,hub_radius,root_radius,tip_radius,teeth,
                                 start_degrees,end_degrees,phase=0.,sweep_degrees=6.):
    if teeth<3 or not 0<hub_radius<root_radius<tip_radius or end_degrees<=start_degrees:
        raise ValueError((hub_radius,root_radius,tip_radius,teeth,start_degrees,end_degrees))
    step=2*math.pi/teeth;start=math.radians(start_degrees);end=math.radians(end_degrees)
    first=math.floor((start-phase)/step)-1;last=math.ceil((end-phase)/step)+1
    outer=[(start,root_radius)]
    root_span=.24*step;tip_span=.12*step
    sweep=min(abs(math.radians(sweep_degrees)),.24*step)
    for tooth in range(first,last+1):
        center=phase+(tooth+.5)*step
        if not start<center<end:continue
        leading=center-sweep/2;trailing=center+sweep/2
        for angle,radius in ((leading-root_span/2,root_radius),
                             (leading-tip_span/2,tip_radius),
                             (trailing+tip_span/2,tip_radius),
                             (trailing+root_span/2,root_radius)):
            if start<angle<end:outer.append((angle,radius))
    outer.append((end,root_radius))
    inner_steps=max(12,math.ceil((end-start)/step*2))
    inner=[(end-(end-start)*index/inner_steps,hub_radius)
           for index in range(inner_steps+1)]
    return [(x,center_y+radius*math.cos(angle),center_z+radius*math.sin(angle))
            for angle,radius in outer+inner]


def annular_sector_yz(x,center_y,center_z,inner_radius,outer_radius,start_degrees,end_degrees,count=64):
    if not 0<inner_radius<outer_radius or end_degrees<=start_degrees or count<2:
        raise ValueError((inner_radius,outer_radius,start_degrees,end_degrees,count))
    angles=[math.radians(start_degrees+(end_degrees-start_degrees)*i/count) for i in range(count+1)]
    outer=[(x,center_y+outer_radius*math.cos(a),center_z+outer_radius*math.sin(a)) for a in angles]
    inner=[(x,center_y+inner_radius*math.cos(a),center_z+inner_radius*math.sin(a)) for a in reversed(angles)]
    return outer+inner


def annular_sector_xz(y,center_x,center_z,inner_radius,outer_radius,start_degrees,end_degrees,count=64):
    if not 0<inner_radius<outer_radius or end_degrees<=start_degrees or count<2:
        raise ValueError((inner_radius,outer_radius,start_degrees,end_degrees,count))
    angles=[math.radians(start_degrees+(end_degrees-start_degrees)*index/count)
            for index in range(count+1)]
    outer=[(center_x+outer_radius*math.cos(angle),y,center_z+outer_radius*math.sin(angle))
           for angle in angles]
    inner=[(center_x+inner_radius*math.cos(angle),y,center_z+inner_radius*math.sin(angle))
           for angle in reversed(angles)]
    return outer+inner


def radial_vane_profile_yz(x,center_y,center_z,radius,angle_degrees,chord,width,wall=0.):
    if chord<=0 or width<=0 or wall<0 or 2*wall>=width:
        raise ValueError((chord,width,wall))
    angle=math.radians(angle_degrees);radial_y=math.cos(angle);radial_z=math.sin(angle)
    tangent_y=-radial_z;tangent_z=radial_y
    if wall:
        profile=((0.,-width/2),(chord,-width/2),(chord-wall,-width/2+wall),
                 (wall,-width/2+wall),(wall,width/2-wall),(chord-wall,width/2-wall),
                 (chord,width/2),(0.,width/2))
    else:
        profile=((0.,-.36*width),(.18*chord,-.5*width),(.78*chord,-.22*width),
                 (chord,0.),(.78*chord,.22*width),(.18*chord,.5*width),(0.,.36*width))
    return [(x+axial,center_y+radius*radial_y+tangent*tangent_y,
             center_z+radius*radial_z+tangent*tangent_z) for axial,tangent in profile]


def rectangle_outline_yz(x,center_y,center_z,width,height):
    if width<=0 or height<=0:raise ValueError((width,height))
    return [(x,center_y-width/2,center_z-height/2),(x,center_y+width/2,center_z-height/2),
            (x,center_y+width/2,center_z+height/2),(x,center_y-width/2,center_z+height/2)]


def radial_slot_outline_yz(x,center_y,center_z,radius,angle_degrees,radial_length,tangential_width):
    if radius<=0 or radial_length<=0 or tangential_width<=0:
        raise ValueError((radius,radial_length,tangential_width))
    angle=math.radians(angle_degrees);radial_y=math.cos(angle);radial_z=math.sin(angle)
    tangent_y=-radial_z;tangent_z=radial_y
    points=[]
    for r_offset,t_offset in ((-radial_length/2,-tangential_width/2),
                              (radial_length/2,-tangential_width/2),
                              (radial_length/2,tangential_width/2),
                              (-radial_length/2,tangential_width/2)):
        r=radius+r_offset
        points.append((x,center_y+r*radial_y+t_offset*tangent_y,
                       center_z+r*radial_z+t_offset*tangent_z))
    return points


def source_rotor_counts(spec):
    return {section:sum(row['section']==section for row in spec['compressor_rotors'])
            for section in ('LP','HP')}


def solid_count(spec):
    combustor=spec['combustor'];after=spec['afterburner'];support=spec['support_structures']
    diffuser=spec['diffuser']
    return (5+len(spec['spools'])+len(spec['compressor_rotors'])+len(spec['compressor_stators'])+
            combustor['nozzle_count']*combustor['outlets_per_nozzle']+
            len(spec['turbine_rotors'])+len(spec['turbine_stators'])+
            after['spray_bar_count']+
            support['inlet']['strut_count']+support['intercase']['strut_count']+
            len(support['bearings'])+len(support['gearboxes'])+1+
            1+combustor['nozzle_count']+diffuser['inner_cone']['segments']+
             diffuser['vane_count']+1)


def single_type28_solid_count(reverse=False):
    return 48 if reverse else 47


def solid_intervals(spec):
    core=spec['core'];items=[(0.,core['flange_length_mm'],'core-case')]
    items.extend((row['x'],row['x']+row['length'],f"{row['section']}-spool") for row in spec['spools'])
    support=spec['support_structures']
    for key in ('inlet','intercase'):
        row=support[key]
        items.extend((row['x'],row['x']+row['chord'],f'{key}-strut:{i}')
                     for i in range(row['strut_count']))
    items.extend((row['x'],row['x']+row['length'],f"bearing:{row['number']}")
                 for row in support['bearings'])
    items.extend((row['x'],row['x']+row['length'],f"gearbox:{row['side']}")
                 for row in support['gearboxes'])
    p3=support['p3_anti_ice_duct'];items.append((p3['x'],p3['x']+p3['length'],'P3-anti-ice-duct'))
    for key in ('compressor_rotors','compressor_stators','turbine_rotors','turbine_stators'):
        items.extend((row['x'],row['x']+row['thickness'],f'{key}:{i}') for i,row in enumerate(spec[key],1))
    combustor=spec['combustor'];items.append((combustor['x'],combustor['x']+combustor['length'],'combustor-inner-liner'))
    items.append((combustor['x'],combustor['x']+combustor['length'],'combustor-outer-liner'))
    items.extend((combustor['nozzle_x']-combustor['evaporator_feed_length'],combustor['nozzle_x'],
                  f'evaporator-feed:{i}') for i in range(combustor['nozzle_count']))
    nozzles=combustor['nozzle_x'];items.append((nozzles,nozzles+combustor['nozzle_outlet_length'],'evaporators'))
    diffuser=spec['diffuser'];items.append((diffuser['x'],diffuser['x']+diffuser['length'],'diffuser-outer-case'))
    segments=diffuser['inner_cone']['segments'];segment_length=diffuser['length']/segments
    items.extend((diffuser['x']+i*segment_length,diffuser['x']+(i+1)*segment_length,
                  f'diffuser-inner-cone:{i+1}') for i in range(segments))
    items.append((diffuser['vane_x'],diffuser['vane_x']+diffuser['vane_chord'],'diffuser-vanes'))
    items.append((diffuser['shaft_break_detector_x'],
                  diffuser['shaft_break_detector_x']+diffuser['shaft_break_detector_length'],
                  'LP-shaft-break-detector'))
    after=spec['afterburner'];items.append((after['duct_x'],after['duct_x']+after['duct_length'],'afterburner-duct'))
    flame=after['flameholder'];items.append((flame['x'],flame['x']+flame['thickness'],'flameholder'))
    items.extend((after['spray_bar_x'],after['spray_bar_x']+after['spray_bar_length'],f'spray-bar:{i}')
                 for i in range(after['spray_bar_count']))
    return items


def validate_spec(spec):
    facts=spec['source_facts'];core=spec['core'];combustor=spec['combustor']
    support=spec['support_structures'];diffuser=spec['diffuser'];cooling=spec['cooling_detail']
    rotors=source_rotor_counts(spec)
    if rotors!={'LP':facts['lp_compressor_rotor_rows'],'HP':facts['hp_compressor_rotor_rows']}:
        raise ValueError(('compressor rotor count',rotors))
    stator_counts={section:sum(row['section']==section for row in spec['compressor_stators'])
                   for section in ('LP','HP')}
    if stator_counts!={'LP':facts['lp_compressor_stator_rows'],'HP':7}:
        raise ValueError(('stator rows; HP seven rows are visual proposal',stator_counts))
    if len(spec['turbine_rotors'])!=2 or len(spec['turbine_stators'])!=2:
        raise ValueError('Mk 610 turbine should be one HP and one LP stage')
    spools={row['section']:row for row in spec['spools']}
    if set(spools)!=set(('LP','HP')) or len(spools)!=len(spec['spools']):
        raise ValueError(('spool sections',list(spools)))
    lp=spools['LP'];hp=spools['HP']
    if not 0<hp['outer_radius']<lp['inner_radius']<lp['outer_radius']:
        raise ValueError(('nested spool clearance',hp,lp))
    if any(row['x']+row['length']>core['flange_length_mm'] for row in spec['spools']):
        raise ValueError('Spool drum exceeds the core flange-to-flange envelope')
    if any(row['root_radius']<=spools[row['section']]['outer_radius'] for row in
           spec['compressor_rotors']+spec['turbine_rotors']):
        raise ValueError('Rotor root must sit outside its spool hub')
    if any(row['root_radius']<=spools[row['section']]['stator_bore_radius'] or
           spools[row['section']]['stator_bore_radius']<=spools[row['section']]['outer_radius']
           for row in spec['compressor_stators']+spec['turbine_stators']):
        raise ValueError('Stator bore must clear the rotating spool')
    if (support['inlet']['strut_count']!=facts['inlet_hollow_struts'] or
        support['intercase']['strut_count']!=facts['intercase_support_struts'] or
        len(support['bearings'])!=facts['bearing_count'] or
        diffuser['vane_count']!=facts['diffuser_hollow_vanes']):
        raise ValueError('Support, bearing or diffuser-vane count differs from the source register')
    if (cooling['hp_stator_segments']!=facts['hp_turbine_stator_segments'] or
        cooling['hp_blades_per_segment']!=2 or
        cooling['hp_cooling_slots_per_representative_blade']!=21 or
        cooling['hp_holes_per_representative_blade']!=18 or
        cooling['lp_holes_per_representative_blade']!=8):
        raise ValueError('Turbine cooling detail counts differ from the source register')
    nozzle=spec['type28_nozzle'];published=nozzle['published'];proposal=nozzle['proposal']
    if (published['dual_secondary_width_mm']!=facts['type28_dual_secondary_width_mm'] or
        published['dual_secondary_height_mm']!=facts['type28_dual_secondary_height_mm'] or
        published['primary_pins_per_engine']!=facts['type28_primary_pins_per_engine']):
        raise ValueError('Type 28 source dimensions or pin count differ from the source register')
    if (proposal['engine_center_spacing_mm']+2*proposal['exit_support_outer_radius_mm']!=
        published['dual_secondary_width_mm'] or
        2*proposal['bucket_width_per_bucket_mm']!=published['dual_secondary_width_mm'] or
        2*proposal['bucket_outer_radius_mm']!=published['dual_secondary_height_mm']):
        raise ValueError('Type 28 proposal does not fit the published dual-nozzle envelope')
    if proposal['bucket_hinge_x']+proposal['bucket_outer_radius_mm']>proposal['module_length_mm']:
        raise ValueError('Type 28 bucket envelope exceeds the module length')
    if any(stage['x']+stage['length']>proposal['module_length_mm']
           for stage in proposal['primary_stages']):
        raise ValueError('Type 28 primary nozzle exceeds the module length')
    if any(row['inner_radius']>=row['outer_radius'] for row in
           (combustor['inner_liner'],combustor['outer_liner'])):
        raise ValueError('Combustor liner section is invalid')
    if combustor['inner_liner']['outer_radius']>=combustor['outer_liner']['inner_radius']:
        raise ValueError('Combustor liners need an annular gap')
    if diffuser['inner_cone']['outer_end_radius']>=diffuser['vane_outer_radius']:
        raise ValueError('Diffuser cone exceeds vane/case envelope')
    half_z=spec['mount']['cutaway_half_height_mm'];half_y=spec['mount']['cutaway_half_width_mm']
    if any(abs(row['center_y'])+row['width_y']/2>half_y or
           abs(row['center_z'])+row['height_z']/2>half_z for row in support['gearboxes']):
        raise ValueError('Gearbox proposal falls outside the cutaway envelope')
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
