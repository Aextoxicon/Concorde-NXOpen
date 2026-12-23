"""Add separate curved inserts to a private copy of the optional window build."""
from pathlib import Path
import sys
import shutil

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'windows'),str(HERE.parents[1]/'src')]
import windows as w
import build
import layout
from windows import session, nx, uf, check

source=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]).resolve()
dest.mkdir(parents=True, exist_ok=True)
door_mode,assembly_name,prefix=layout.configuration(sys.argv[3:])
glazed='glazed' in sys.argv[3:]


def path(key):
    assembly=assembly_name
    return dest/(assembly if key=='All' else prefix+key+'.prt')


build.path=path


def trim(p, spec, label, keep=False):
    mm=p.UnitCollection.FindObject('MilliMeter')
    values={'Width':spec.width, 'Height':spec.height, 'Radius':spec.radius, 'Y':spec.y, 'Z':spec.z}
    if door_mode=='port-fit' and spec.label in layout.PORT_FIT_LABELS:
        if not any(e.Name=='PortRise' for e in p.Expressions):
            p.Expressions.CreateWithUnits('PortRise='+str(layout.PORT_FIT_HEIGHT),mm)
            p.Expressions.CreateWithUnits('PortSill=-105',mm)
        values['Y']='PortSill+PortRise/2'
        values['Height']=f'PortRise{spec.height-layout.PORT_FIT_HEIGHT:+g}'
    params={('Window'+k if k!='Z' else label+'Z'):p.Expressions.CreateWithUnits(label+k+'='+str(v),mm)
            for k,v in values.items()}
    sketch,curves=w.profile(p,params,label+'Z',label)
    result=w.extrude(p,sketch,curves,spec.side,label+'_Profile',intersect=keep)
    w.update()
    return result


def envelope(p, dx, label):
    if not dx:
        return build.hull(p)
    def shift(row):
        section=build.geo.fuselage(row)
        for pt in section[0]:
            pt[0]+=dx
        return section
    return build.loft(p,map(shift,build.data['stations']),label)


def color(body,index,alpha):
    mod=session.DisplayManager.NewDisplayModification()
    try:
        mod.ApplyToAllFaces=True
        mod.NewColor=index
        mod.NewTranslucency=alpha
        mod.Apply([body])
    finally:
        mod.Dispose()


def insert(spec,frame):
    window=spec.label in ('L','R')
    role='Frame' if frame else ('Glass' if window else 'Panel')
    name=spec.label+role
    outer,inner,panel=layout.fittings(spec)
    p=build.new(name)
    depth=(10 if frame else 6) if window else (26 if frame else 20)
    inset=0 if frame else (1.5 if window else .8)
    envelope(p,-spec.side*inset,'InsetSkin')
    trim(p,outer if frame else panel,'Outer',True)
    plug,=p.Bodies
    core=envelope(p,-spec.side*(depth+inset),'InnerSkin')
    body=build.cut(p,plug,core,'TrimDepth')
    if frame:
        trim(p,inner,'Inner')
    body,=p.Bodies
    lo,_,size=uf.ModlGeneral.AskBoundingBoxExact(body.Tag,0)
    target=outer if frame else panel
    check(abs(size[2]-target.width)<.03 and abs(size[1]-target.height)<.03,(name,size))
    print(name,'extent',lo,size,flush=True)
    color(body,216 if frame else (211 if window else 130),45 if role=='Glass' else 0)
    check(all(not f.GetFeatureErrorMessages() for f in p.Features), name)
    build.save(p)


def shell():
    check(not path('Fuselage').exists(),'Existing output')
    part,st=session.Parts.OpenBaseDisplay(str(source/'CW_Fuselage.prt'))
    check(st.NumberUnloadedParts==0,'Incomplete window shell');st.Dispose()
    for spec in layout.doors(door_mode):
        trim(part,spec.enlarge(24),spec.label)
        print('door opened',spec.label,len(list(part.Bodies)[0].GetFaces()),flush=True)
    body,=part.Bodies
    check(len(body.GetFaces())==846+6*8 and body.IsSolidBody,'Door topology')
    if glazed:
        import cockpit
        cockpit.openings(part)
    part.ModelingViews.WorkView.Fit()
    part.SaveAs(str(path('Fuselage'))).Dispose()


def add(p,key,label,shift=0.):
    m=nx.Matrix3x3();m.Xx=m.Yy=m.Zz=1.
    c,st=p.ComponentAssembly.AddComponent(str(path(key)),'Entire Part',label,nx.Point3d(0.,0.,float(shift)),m,-1)
    try:
        check(c and not st.NumberUnloadedParts,label)
    finally:st.Dispose()


def make_rows():
    for side in ('L','R'):
        p=build.new(side+'Windows')
        for i,spec in enumerate(r for r in layout.windows() if r.label==side):
            for role in ('Frame','Glass'):
                add(p,side+role,role+'_%02d'%(i+1),spec.z-16000)
        build.save(p,False)


def assemble():
    fixed=['Left','Right','Fin']
    for prefix in ('L_','R_'):
        children=[prefix+k for k in ('Intake','Cowling','Nozzle_1','Nozzle_2')]
        for k in children+(fixed if prefix=='L_' else []):
            with (source/('CW_'+k+'.prt')).open('rb') as src,path(k).open('xb') as dst:
                shutil.copyfileobj(src,dst)
        build.assembly(prefix+'Nacelle',children)
    build.assembly('Doors',[d.label+r for d in layout.doors(door_mode) for r in ('Frame','Panel')])
    roots=['Fuselage',*fixed,'L_Nacelle','R_Nacelle','LWindows','RWindows','Doors']
    if glazed:
        import cockpit
        build.assembly('Cockpit',cockpit.names())
        roots.append('Cockpit')
    build.assembly('All',roots)


if __name__=='__main__':
    check(session.Parts.Work is None and source!=dest,'Expected independent output')
    for mode in sys.argv[3:]:
        if mode in ('copy-right','port-fit','original','glazed'):continue
        if mode in ('L','R'):
            seed=next(a for a in layout.windows() if a.label==mode)
            for frame in (True,False):insert(seed,frame)
        elif mode=='doors':
            for d in layout.doors(door_mode):
                for frame in (True,False):
                    if not path(d.label+('Frame' if frame else 'Panel')).exists():insert(d,frame)
        elif mode=='shell':shell()
        elif mode=='rows':make_rows()
        elif mode=='windscreen' and glazed:
            import cockpit
            cockpit.make(color)
        elif mode=='assembly':assemble()
        else:raise ValueError(mode)
