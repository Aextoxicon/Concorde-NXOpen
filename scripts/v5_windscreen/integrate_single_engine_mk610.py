"""Build a standalone single Mk 610 engine chain from inlet through Type 28 nozzle."""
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
import type28_single_engine_mk610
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
legacy_position=tuple(map(float,spec['mount']['legacy_position_mm']))
nozzle_axial=float(spec['type28_nozzle']['proposal']['legacy_axial_start_mm'])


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


def build_variant():
    check(session.Parts.Work is None and session.Parts.Display is None,'Use a fresh NX batch session')
    copy_part('CM_L_Intake')
    core_path=engine_detail_mk610.build_engine_core(out,'CM_L_EngineCoreMk610',config_path)
    nozzle_path,nozzle_solids=type28_single_engine_mk610.build_single_engine_nozzle_state(
        out,'Ground21','CM_L_Type28SingleNozzle_Ground21',config_path)
    check(core_path==build.path('CM_L_EngineCoreMk610'),str(core_path))
    check(nozzle_path==build.path('CM_L_Type28SingleNozzle_Ground21'),str(nozzle_path))

    legacy_root='Concorde_Mk610_SingleEngine_LegacySource'
    assembly(legacy_root,[
        ('CM_L_Intake',(0.,0.,0.)),
        ('CM_L_EngineCoreMk610',legacy_position,CORE_TO_LEGACY_FIELDS),
        ('CM_L_Type28SingleNozzle_Ground21',(legacy_position[0],legacy_position[1],nozzle_axial),
         CORE_TO_LEGACY_FIELDS)
    ])
    nx_root='Concorde_Mk610_SingleEngine_NXWCS'
    wrapper=build.new(nx_root)
    add_component(wrapper,legacy_root,(0.,0.,0.),NX_ROOT_FIELDS)
    build.save(wrapper,False)
    result=dict(variant='single Mk 610 engine from inlet to Type 28 nozzle',
                root=nx_root,legacy_source_root=legacy_root,
                components=['CM_L_Intake','CM_L_EngineCoreMk610',
                            'CM_L_Type28SingleNozzle_Ground21'],
                engine_core_solids=spec['expected_solids'],
                type28_single_solids=nozzle_solids,
                legacy_core_position_mm=list(legacy_position),
                legacy_nozzle_position_mm=[legacy_position[0],legacy_position[1],nozzle_axial],
                axial_chain=dict(inlet_end_x=39000.,core_start_x=39100.,
                                 core_end_x=45000.,nozzle_start_x=45100.),
                coordinate_system='NX WCS wrapper; local core/nozzle X axial',
                evidence='Single-engine display chain; station gaps and nozzle detail are CAD_PROPOSAL.')
    (out/(nx_root+'-integration.json')).write_text(json.dumps(result,indent=2),encoding='utf8')
    print('Built',nx_root,'with',nozzle_solids,'single-nozzle solids',flush=True)


if __name__=='__main__':build_variant()
