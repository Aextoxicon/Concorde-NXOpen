"""Integrate a local NX WCS Mk 610 module into a new planar V5 cutaway root."""
import json
from pathlib import Path
import shutil
import sys

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(here));sys.path.insert(0,str(repo/'experiments/cabin'))
sys.path.insert(0,str(repo/'experiments/windows'));sys.path.insert(0,str(repo/'src'))
import NXOpen as nx
import build
import engine_detail_mk610
import type28_nozzle_mk610
import layout
from windows import check,session

source=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
config_path=repo/'parameters'/'engine_visual_mk610.json'
manifest_path=source/'Concorde_V5_Planar-integration.json'
check(manifest_path.is_file() and (source/'Concorde_V5_Planar.prt').is_file(),str(source))
check(not out.exists() or not any(out.iterdir()),str(out))
out.mkdir(parents=True,exist_ok=True)
build.output=out
build.path=lambda name:out/(name+'.prt')
spec=json.loads(config_path.read_text(encoding='utf8'))
mount=spec['mount'];legacy_position=tuple(map(float,mount['legacy_position_mm']))


def rotation(fields):
    result=nx.Matrix3x3()
    result.Xx,result.Xy,result.Xz=fields[0]
    result.Yx,result.Yy,result.Yz=fields[1]
    result.Zx,result.Zy,result.Zz=fields[2]
    return result


IDENTITY=rotation(((1.,0.,0.),(0.,1.,0.),(0.,0.,1.)))
NX_ROOT_FIELDS=rotation(((0.,1.,0.),(0.,0.,1.),(1.,0.,0.)))
CORE_TO_LEGACY_FIELDS=rotation(((0.,0.,1.),(1.,0.,0.),(0.,1.,0.)))


def copy_part(name):
    src=source/(name+'.prt');dest=build.path(name)
    check(src.is_file(),str(src))
    if dest.exists():raise FileExistsError(dest)
    shutil.copyfile(src,dest)


def add_component(part,name,position=(0.,0.,0.),matrix=None):
    component,status=part.ComponentAssembly.AddComponent(str(build.path(name)),'Entire Part',name,
                                                         nx.Point3d(*map(float,position)),
                                                         matrix if matrix is not None else IDENTITY,-1)
    try:check(component is not None and status.NumberUnloadedParts==0,name)
    finally:status.Dispose()


def assembly(name,children):
    part=build.new(name)
    for item in children:
        if len(item)==2:child,position=item;matrix=IDENTITY
        else:child,position,matrix=item
        add_component(part,child,position,matrix)
    build.save(part,False)
    return part


def make_cutaway_cowl(source_cowl):
    dest=build.path('CM_L_Cowling_Mk610Cutaway')
    shutil.copyfile(source_cowl,dest)
    part,status=session.Parts.OpenBaseDisplay(str(dest))
    try:check(status.NumberUnloadedParts==0,'Mk 610 cutaway cowling load')
    finally:status.Dispose()
    bodies=[body for body in part.Bodies if body.IsSolidBody]
    check(len(bodies)==1,('Cowling target bodies',len(bodies)))
    hx=float(mount['cutaway_half_width_mm']);hy=float(mount['cutaway_half_height_mm'])
    x,y,_=legacy_position
    block=part.Features.CreateBlockFeatureBuilder(nx.Features.Block.Null)
    try:
        origin=nx.Point3d(x-hx,y-hy,float(mount['cutaway_axial_start_mm']))
        block.SetOriginAndLengths(origin,str(2*hx),str(2*hy),
                                  str(mount['cutaway_axial_end_mm']-mount['cutaway_axial_start_mm']))
        tool=block.CommitFeature().GetBodies()[0]
    finally:block.Destroy()
    body=build.cut(part,bodies[0],tool,'OpenPortOutboardMk610Cutaway')
    check(body.IsSolidBody and all(not f.GetFeatureErrorMessages() for f in part.Features),
          'Mk 610 cutaway cowl feature health')
    build.save(part)
    return dest


def build_variant():
    check(session.Parts.Work is None and session.Parts.Display is None,'Use a fresh NX batch session')
    manifest=json.loads(manifest_path.read_text(encoding='utf8'))
    leaves=list(manifest['leaf_parts']);leaves.remove('CM_L_Cowling')
    for name in leaves:copy_part(name)
    copy_part('V5_AftFuselage')
    make_cutaway_cowl(source/'CM_L_Cowling.prt')
    core_path=engine_detail_mk610.build_engine_core(out,'CM_L_EngineCoreMk610',config_path)
    check(core_path==build.path('CM_L_EngineCoreMk610'),str(core_path))
    type28_parts={}
    for state in type28_nozzle_mk610.STATES:
        path,count=type28_nozzle_mk610.build_type28_nozzle_state(out,state,config_path=config_path)
        type28_parts[state]=dict(path=path,count=count)

    type28_position=(legacy_position[0],legacy_position[1],
                     float(spec['type28_nozzle']['proposal']['legacy_axial_start_mm']))
    ground_nozzle=type28_parts['Ground21']['path'].stem
    left_children=[('CM_L_Intake',(0.,0.,0.)),('CM_L_Cowling_Mk610Cutaway',(0.,0.,0.)),
                   (ground_nozzle,type28_position,CORE_TO_LEGACY_FIELDS),
                   ('CM_L_EngineCoreMk610',legacy_position,CORE_TO_LEGACY_FIELDS)]
    assembly('CM_L_Nacelle_Mk610Cutaway',left_children)
    assembly('CM_R_Nacelle',[(name,(0.,0.,0.)) for name in
                             ('CM_R_Intake','CM_R_Cowling','CM_R_Nozzle_1','CM_R_Nozzle_2')])
    windows={}
    for side in ('L','R'):
        part=build.new('CM_'+side+'Windows')
        specs=[window for window in layout.windows() if window.label==side]
        for window in specs:
            for role in ('Frame','Glass'):
                add_component(part,'CM_'+side+role,(0.,0.,float(window.z-16000)))
        build.save(part,False);windows[side]=len(specs)
    doors=list(layout.doors('copy-right'))
    assembly('CM_Doors',[('CM_'+door.label+role,(0.,0.,0.))
                         for door in doors for role in ('Frame','Panel')])
    pane_keys=['PortMain','StbdMain','PortDirect','StbdDirect','PortQuarter','StbdQuarter']
    assembly('V5_Nose',[('V5_Droop',(0.,0.,0.)),('V5_Deck',(0.,0.,0.))]+
             [('V5_'+key+role,(0.,0.,0.)) for key in pane_keys for role in ('Frame','Glass')])
    assembly('V5_Fuselage',[('V5_Nose',(0.,0.,0.)),('V5_AftFuselage',(0.,0.,0.))])
    legacy_root='Concorde_V5_Planar_EngineCutaway_Mk610_LegacySource'
    top=[('CM_Left',(0.,0.,0.)),('CM_Right',(0.,0.,0.)),('CM_Fin',(0.,0.,0.)),
         ('CM_L_Nacelle_Mk610Cutaway',(0.,0.,0.)),('CM_R_Nacelle',(0.,0.,0.)),
         ('CM_LWindows',(0.,0.,0.)),('CM_RWindows',(0.,0.,0.)),('CM_Doors',(0.,0.,0.)),
         ('V5_Fuselage',(0.,0.,0.))]
    assembly(legacy_root,top)

    nx_root='Concorde_V5_Planar_EngineCutaway_Mk610_NXWCS'
    wrapper=build.new(nx_root)
    add_component(wrapper,legacy_root,(0.,0.,0.),NX_ROOT_FIELDS)
    build.save(wrapper,False)

    result=dict(variant='Mk 610 public-topology display proposal',root=nx_root,
                legacy_source_root=legacy_root,root_components=len(top),
                left_engine='port outboard',engine_core_part=core_path.name,
                engine_center_nx_wcs_mm=[legacy_position[2],legacy_position[0],legacy_position[1]],
                published_core_flange_length_mm=spec['source_facts']['core_flange_to_flange_mm'],
                published_overall_installation_length_mm=spec['source_facts']['overall_installation_length_mm'],
                display_module_length_mm=spec['core']['display_length_mm'],
                engine_core_solids=spec['expected_solids'],
                type28_nozzle_state='Ground21',type28_state_files={state:item['path'].name
                                                                    for state,item in type28_parts.items()},
                type28_state_solids={state:item['count'] for state,item in type28_parts.items()},
                topology=dict(lp_compressor_rotors=7,hp_compressor_rotors=7,
                              lp_stators_documented=6,hp_stators_visual_proposal=7,
                              evaporator_nozzles=16,outlets_per_nozzle=2,
                              turbine_stages='single HP and single LP',
                              turbine_rotor_blades=[87,70]),
                evidence='Public row counts where stated; station positions and radii are CAD_PROPOSAL.',
                coordinate_system='NX WCS; new engine core PRT is local X-axial geometry')
    (out/(nx_root+'-integration.json')).write_text(json.dumps(result,indent=2),encoding='utf8')
    print('Built',nx_root,'with one Mk 610 topology display cutaway',flush=True)


if __name__=='__main__':build_variant()
