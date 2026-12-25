"""Build a separate V5 planar root with one visual-only engine cutaway."""
import json
from pathlib import Path
import shutil
import sys

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(here));sys.path.insert(0,str(repo/'experiments/cabin'))
sys.path.insert(0,str(repo/'experiments/windows'));sys.path.insert(0,str(repo/'src'))
import NXOpen as nx
import build
import engine_detail
import engine_visual
import layout
import profiles
from windows import check,session


source=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
manifest_path=source/'Concorde_V5_Planar-integration.json'
check(manifest_path.is_file() and (source/'Concorde_V5_Planar.prt').is_file(),str(source))
check(not out.exists() or not any(out.iterdir()),str(out))
out.mkdir(parents=True,exist_ok=True)
build.output=out
build.path=lambda name:out/(name+'.prt')


def copy_part(name):
    src=source/(name+'.prt');dest=build.path(name)
    check(src.is_file(),str(src))
    if dest.exists():raise FileExistsError(dest)
    shutil.copyfile(src,dest)


def add_component(part,name,position=(0.,0.,0.)):
    rotation=nx.Matrix3x3();rotation.Xx=rotation.Yy=rotation.Zz=1.
    component,status=part.ComponentAssembly.AddComponent(str(build.path(name)),'Entire Part',name,
                                                         nx.Point3d(*map(float,position)),rotation,-1)
    try:check(component is not None and status.NumberUnloadedParts==0,name)
    finally:status.Dispose()


def assembly(name,children):
    part=build.new(name)
    for item,position in children:add_component(part,item,position)
    build.save(part,False)


def make_cutaway_cowl(source_cowl):
    dest=build.path('CM_L_Cowling_Cutaway')
    shutil.copyfile(source_cowl,dest)
    part,status=session.Parts.OpenBaseDisplay(str(dest))
    try:check(status.NumberUnloadedParts==0,'Cutaway cowling load')
    finally:status.Dispose()
    bodies=[body for body in part.Bodies if body.IsSolidBody]
    check(len(bodies)==1,('Cowling target bodies',len(bodies)))
    spec=json.loads((repo/'parameters'/'engine_visual.json').read_text(encoding='utf8'))
    cx,cy=engine_visual.center_from_aircraft(profiles.load(),spec)
    mount=spec['mount'];half_x=mount['cutaway_half_width'];half_y=mount['cutaway_half_height']
    block=part.Features.CreateBlockFeatureBuilder(nx.Features.Block.Null)
    try:
        block.SetOriginAndLengths(nx.Point3d(float(cx-half_x),float(cy-half_y),float(mount['cutaway_z_start'])),
                                  str(2*half_x),str(2*half_y),
                                  str(mount['cutaway_z_end']-mount['cutaway_z_start']))
        tool=block.CommitFeature().GetBodies()[0]
    finally:block.Destroy()
    body=build.cut(part,bodies[0],tool,'OpenPortOutboardEngineCutaway')
    check(body.IsSolidBody and all(not f.GetFeatureErrorMessages() for f in part.Features),
          'Cutaway cowl feature health')
    build.save(part)
    return dest


def build_variant():
    check(session.Parts.Work is None and session.Parts.Display is None,'Use a fresh NX batch session')
    manifest=json.loads(manifest_path.read_text(encoding='utf8'))
    leaves=list(manifest['leaf_parts'])
    leaves.remove('CM_L_Cowling')
    for name in leaves:copy_part(name)
    copy_part('V5_AftFuselage')
    source_cowl=source/'CM_L_Cowling.prt'
    check(source_cowl.is_file(),str(source_cowl))
    make_cutaway_cowl(source_cowl)
    core_path=engine_detail.build_engine_core(out,'CM_L_EngineCoreCutaway')
    check(core_path==build.path('CM_L_EngineCoreCutaway'),str(core_path))

    spec=json.loads((repo/'parameters'/'engine_visual.json').read_text(encoding='utf8'))
    center=engine_visual.center_from_aircraft(profiles.load(),spec)
    mount=spec['mount']
    left_children=[('CM_L_Intake',(0.,0.,0.)),('CM_L_Cowling_Cutaway',(0.,0.,0.)),
                   ('CM_L_Nozzle_1',(0.,0.,0.)),('CM_L_Nozzle_2',(0.,0.,0.)),
                   ('CM_L_EngineCoreCutaway',(0.,0.,0.))]
    assembly('CM_L_Nacelle_EngineCutaway',left_children)
    assembly('CM_R_Nacelle',[(name,(0.,0.,0.)) for name in
                             ('CM_R_Intake','CM_R_Cowling','CM_R_Nozzle_1','CM_R_Nozzle_2')])
    windows={}
    for side in ('L','R'):
        part=build.new('CM_'+side+'Windows')
        specs=[window for window in layout.windows() if window.label==side]
        for i,window in enumerate(specs,1):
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
    root_name='Concorde_V5_Planar_EngineCutaway'
    top=[('CM_Left',(0.,0.,0.)),('CM_Right',(0.,0.,0.)),('CM_Fin',(0.,0.,0.)),
         ('CM_L_Nacelle_EngineCutaway',(0.,0.,0.)),('CM_R_Nacelle',(0.,0.,0.)),
         ('CM_LWindows',(0.,0.,0.)),('CM_RWindows',(0.,0.,0.)),('CM_Doors',(0.,0.,0.)),
         ('V5_Fuselage',(0.,0.,0.))]
    assembly(root_name,top)
    result=dict(variant='planar-engine-cutaway',root=root_name,source_assembly='Concorde_V5_Planar.prt',
                root_components=len(top),door_count=len(doors),left_window_count=windows['L'],
                right_window_count=windows['R'],engine_cutaway='port outboard engine',
                engine_center_x_mm=center[0],engine_center_y_mm=center[1],engine_base_z_mm=mount['base_z'],
                engine_core_solids=37,evidence=spec['evidence'],
                note='Illustrative generic internal modules; stage count and dimensions are CAD_PROPOSAL, not an as-built Olympus 593 model.')
    (out/(root_name+'-integration.json')).write_text(json.dumps(result,indent=2),encoding='utf8')
    print('Built',root_name,'with one port outboard visual engine cutaway',flush=True)


if __name__=='__main__':build_variant()
