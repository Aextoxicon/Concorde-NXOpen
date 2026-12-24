"""Build a self-contained full-aircraft V5 variant from fresh source outputs."""
import json
import shutil
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
repo=here.parents[1]
sys.path.insert(0,str(here))
sys.path.insert(0,str(repo/'experiments/cabin'))
sys.path.insert(0,str(repo/'experiments/windows'))
sys.path.insert(0,str(repo/'src'))
import NXOpen as nx
import build
import layout
import cockpit
import shape
from windows import uf,check,session


base=Path(sys.argv[1]).resolve()
nose=Path(sys.argv[2]).resolve()
out=Path(sys.argv[3]).resolve()
variant=sys.argv[4]
if variant not in ('planar','curved'):raise ValueError(variant)
prefix='V5_' if variant=='planar' else 'V51_'
if not (base/'CM_Fuselage.prt').exists():raise FileNotFoundError(base/'CM_Fuselage.prt')
if not (nose/(prefix+'Droop.prt')).exists():raise FileNotFoundError(nose/(prefix+'Droop.prt'))
if out.exists() and any(out.iterdir()):raise FileExistsError(out)
out.mkdir(parents=True,exist_ok=True)
build.path=lambda name:out/(name+'.prt')


def copy_part(name,source):
    src=source/(name+'.prt');dest=build.path(name)
    if not src.is_file():raise FileNotFoundError(src)
    if dest.exists():raise FileExistsError(dest)
    shutil.copyfile(src,dest)


def add_component(part,name,position=(0.,0.,0.)):
    rot=nx.Matrix3x3();rot.Xx=rot.Yy=rot.Zz=1.
    component,status=part.ComponentAssembly.AddComponent(str(build.path(name)),'Entire Part',name,
                                                         nx.Point3d(*map(float,position)),rot,-1)
    try:check(component is not None and status.NumberUnloadedParts==0,name)
    finally:status.Dispose()


def windows_assembly(side):
    name='CM_'+side+'Windows';part=build.new(name)
    specs=[w for w in layout.windows() if w.label==side]
    for i,spec in enumerate(specs,1):
        for role in ('Frame','Glass'):
            add_component(part,'CM_'+side+role,(0.,0.,float(spec.z-16000)))
    build.save(part,False)
    return len(specs)


def trim_fuselage():
    part,status=session.Parts.OpenBaseDisplay(str(base/'CM_Fuselage.prt'))
    try:check(status.NumberUnloadedParts==0,'Fuselage load')
    finally:status.Dispose()
    body,=part.Bodies
    block=part.Features.CreateBlockFeatureBuilder(nx.Features.Block.Null)
    try:
        block.SetOriginAndLengths(nx.Point3d(-3000.,-3000.,-1000.),'6000','6000','11600')
        tool=block.CommitFeature().GetBodies()[0]
    finally:block.Destroy()
    build.cut(part,body,tool,'RemoveDroopNose')
    body,=part.Bodies
    low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(body.Tag,0)
    check(body.IsSolidBody and low[2]>=10599.9 and size[2]>50000,(low,size))
    body,=part.Bodies
    check(body.IsSolidBody and all(not f.Suppressed and not f.GetFeatureErrorMessages() for f in part.Features),
          'V5_AftFuselage features')
    path=build.path('V5_AftFuselage')
    if path.exists():raise FileExistsError(path)
    save_status=part.SaveAs(str(path))
    save_status.Dispose()
    return dict(bounds_low=list(low),bounds_size=list(size),features=len(list(part.Features)))


def build_variant():
    check(session.Parts.Work is None and session.Parts.Display is None,'Use a fresh NX batch process')
    leaf=[]
    for name in ('CM_Left','CM_Right','CM_Fin'):
        copy_part(name,base);leaf.append(name)
    for side in ('L','R'):
        for item in ('Intake','Cowling','Nozzle_1','Nozzle_2'):
            name='CM_'+side+'_'+item;copy_part(name,base);leaf.append(name)
        for role in ('Frame','Glass'):
            name='CM_'+side+role;copy_part(name,base);leaf.append(name)
    doors=list(layout.doors('copy-right'))
    for spec in doors:
        for role in ('Frame','Panel'):
            name='CM_'+spec.label+role;copy_part(name,base);leaf.append(name)
    nose_keys=['Droop','Deck']
    pane_keys=['PortMain','StbdMain','PortDirect','StbdDirect','PortQuarter','StbdQuarter']
    for key in nose_keys+[k+r for k in pane_keys for r in ('Frame','Glass')]:
        name=prefix+key;copy_part(name,nose);leaf.append(name)
    fuselage=trim_fuselage()
    build.assembly('CM_L_Nacelle',['CM_L_Intake','CM_L_Cowling','CM_L_Nozzle_1','CM_L_Nozzle_2'])
    build.assembly('CM_R_Nacelle',['CM_R_Intake','CM_R_Cowling','CM_R_Nozzle_1','CM_R_Nozzle_2'])
    left_count=windows_assembly('L');right_count=windows_assembly('R')
    build.assembly('CM_Doors',['CM_'+spec.label+role for spec in doors for role in ('Frame','Panel')])
    build.assembly('V5_Nose',[prefix+'Droop',prefix+'Deck']+
                   [prefix+k+r for k in pane_keys for r in ('Frame','Glass')])
    build.assembly('V5_Fuselage',['V5_Nose','V5_AftFuselage'])
    root='Concorde_V5_Planar' if variant=='planar' else 'Concorde_V5_Curved5'
    build.assembly(root,['CM_Left','CM_Right','CM_Fin','CM_L_Nacelle','CM_R_Nacelle',
                         'CM_LWindows','CM_RWindows','CM_Doors','V5_Fuselage'])
    data=dict(variant=variant,root=root,leaf_parts=leaf,door_count=len(doors),
              left_window_count=left_count,right_window_count=right_count,
              aft_fuselage=fuselage,glass_thickness_mm=10,deck_body='solid exterior mock-up with pane seats',
              curved_direct_window_z_shift_mm=-115 if variant=='curved' else 0,
              notes='CAD_PROPOSAL; V5_Deck replaces the source nose through Z=10600; cockpit interior remains a solid mock-up; centre strip is integral with Deck')
    (out/(root+'-integration.json')).write_text(json.dumps(data,indent=2),encoding='utf8')
    print('Built',root,'with',len(leaf),'leaf parts and',left_count+right_count,'cabin windows',flush=True)


if __name__=='__main__':build_variant()
