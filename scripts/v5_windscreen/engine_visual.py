"""Pure geometry helpers for the approximate V5 engine cutaway."""
import math


def circle_outline(cx,cy,radius,z,count=48,phase=0.):
    return [(cx+radius*math.cos(phase+i*2*math.pi/count),
             cy+radius*math.sin(phase+i*2*math.pi/count),z)
            for i in range(count)]


def gear_outline(cx,cy,root_radius,tip_radius,teeth,z,phase=0.):
    if teeth<3 or not 0<root_radius<tip_radius:
        raise ValueError((root_radius,tip_radius,teeth))
    points=[];step=2*math.pi/teeth
    for i in range(teeth):
        a=phase+i*step
        for fraction,radius in ((0.,root_radius),(.18,tip_radius),(.52,tip_radius),(.72,root_radius)):
            angle=a+fraction*step
            points.append((cx+radius*math.cos(angle),cy+radius*math.sin(angle),z))
    return points


def sector_outline(cx,cy,inner_radius,outer_radius,start_degrees,end_degrees,z,count=48):
    if not 0<inner_radius<outer_radius or end_degrees<=start_degrees:
        raise ValueError((inner_radius,outer_radius,start_degrees,end_degrees))
    angles=[math.radians(start_degrees+(end_degrees-start_degrees)*i/count) for i in range(count+1)]
    outer=[(cx+outer_radius*math.cos(a),cy+outer_radius*math.sin(a),z) for a in angles]
    inner=[(cx+inner_radius*math.cos(a),cy+inner_radius*math.sin(a),z) for a in reversed(angles)]
    return outer+inner


def center_from_aircraft(data,visual):
    mount=visual['mount'];first=data['bores'][0]
    center_y=(first[2]+first[3])/2
    center_x=mount['sign']*(mount['pod_center_x']+mount['side']*mount['engine_offset_x'])
    return center_x,center_y


def cutout_contains_core(visual):
    mount=visual['mount'];core=visual['core']
    return (core['case_outer_radius']<mount['cutaway_half_width'] and
            core['case_outer_radius']<mount['cutaway_half_height'] and
            core['length']<mount['cutaway_z_end']-mount['cutaway_z_start'])


def solid_intervals(visual):
    rows=[]
    for key in ('compressor_rotors','compressor_stators','turbine_rotors','turbine_stators'):
        rows.extend((r['z'],r['z']+r['thickness'],key) for r in visual[key])
    combustor=visual['combustor'];rows.append((combustor['z'],combustor['z']+combustor['length'],'combustor'))
    after=visual['afterburner'];ring=after['ring'];rows.append((ring['z'],ring['z']+ring['thickness'],'afterburner-ring'))
    bars=after['spray_bar_z'],after['spray_bar_z']+after['spray_bar_length']
    rows.append((bars[0],bars[1],'afterburner-bars'))
    return sorted(rows)
