"""NX occurrence audit: box culling, exact clearance, rays and optional scene export."""
from pathlib import Path
import itertools
import json
import sys
import math

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'windows'),str(here.parents[1]/'src')]
import layout
import verify
from windows import session, uf, nx, check

folder=Path(sys.argv[1]).resolve()
out=folder.parent
door_mode,main_name,prefix=layout.configuration(sys.argv[2:])
glazed='glazed' in sys.argv[2:]
main=folder/main_name
identity=[float(i%5==0) for i in range(16)]


def ray(body,side,z,y):
    hits=uf.Modeling.TraceARay(1,[body.Tag],[0.,float(y),float(z)],[float(side),0.,0.],identity,0)[1]
    return sorted(abs(h.HitPoint[0]) for h in hits)


def measure(body):
    lo,axes,sz=uf.ModlGeneral.AskBoundingBoxExact(body.Tag,0)
    check(all(abs(axes[i][i]-1)<1e-6 for i in range(3)),axes)
    return [list(lo),[v+t for v,t in zip(lo,sz)]]


def close(a,b):
    return all(a[0][i] <= b[1][i]+.05 and b[0][i] <= a[1][i]+.05 for i in range(3))


def mesh(body,name):
    dest=out/'mesh'/(name+'.stl')
    if dest.exists():return
    t=session.DexManager.CreateStlCreator()
    try:
        t.OutputFile=str(dest);t.ChordalTol=.35 if name=='Fuselage' else (.08 if name.endswith(('Glass','Frame','Panel')) else .8)
        t.AdjacencyTol=.015;t.AutoNormalGen=True;t.ErrorMessageDisplay=False;t.OutputType=nx.STLCreator.OutputTypeEnum.Binary
        check(t.ExportSelectionBlock.Add(body),name);t.Commit()
    finally:t.Destroy()
    check(dest.is_file(),dest)


def read(part):
    bodies={};boxes={};prototypes={};files={main.name};scene={}
    top_list=part.ComponentAssembly.RootComponent.GetChildren()
    check(len(top_list)==9+int(glazed),'Unexpected top-level count')
    for top in top_list:
        top.Prototype.LoadThisPartFully()
        check(not top.IsSuppressed and Path(top.Prototype.FullPath).parent==folder,top.Name)
        files.add(Path(top.Prototype.FullPath).name)
        for c in top.GetChildren() or [top]:
            p=c.Prototype;p.LoadThisPartFully();src=Path(p.FullPath)
            check(src.parent==folder and not c.IsSuppressed and src.name.startswith(prefix),src)
            files.add(src.name);name=src.stem[3:]
            tag=name if not top.Name.endswith('WINDOWS') else top.Name[0]+'_'+c.Name.upper()
            check(tag not in bodies,tag)
            if name not in prototypes:
                check(all(not f.GetFeatureErrorMessages() and not f.Suppressed for f in p.Features),name)
                prototypes[name]=p
            b,=p.Bodies;occ=c.FindOccurrence(b)
            check(occ.IsOccurrence and b.IsSolidBody and bool(b.GetFaces()),tag)
            bodies[tag]=occ;boxes[tag]=measure(occ)
            pos,m=c.GetPosition()
            check(abs(m.Xx-1)+abs(m.Yy-1)+abs(m.Zz-1)<1e-6 and abs(pos.X)+abs(pos.Y)<1e-6,tag)
            scene[tag]=[name,pos.Z]
    extra=0
    if glazed:
        import cockpit
        extra=len(cockpit.names())
        check(set(cockpit.names())<=bodies.keys(),'Missing cockpit parts')
    print('Read',len(files),'parts',len(bodies),'solids',flush=True)
    check(len(bodies)==234+extra and len(files)==34+extra+int(glazed) and len(prototypes)==28+extra,
          (len(files),len(bodies),len(prototypes)))
    return bodies,boxes,files,scene


def seats(bodies,boxes):
    shell=bodies['Fuselage'];results=[]
    for side in ('L','R','doors'):
        doors=side=='doors'
        seq=layout.doors(door_mode) if doors else (w for w in layout.windows() if w.label==side)
        for i,spec in enumerate(seq,1):
            frame=spec.label+'Frame' if doors else f'{side}_FRAME_{i:02d}'
            pane=spec.label+'Panel' if doors else f'{side}_GLASS_{i:02d}'
            outer,inner,panel=layout.fittings(spec)
            for key,shape in [(frame,outer),(pane,panel)]:
                lo,hi=boxes[key]
                check(lo[0]*spec.side>0 and hi[0]*spec.side>0,key)
                for k,center,span in [(1,shape.y,shape.height),(2,shape.z,shape.width)]:
                    check(abs((hi[k]+lo[k])/2-center)<.04 and abs(hi[k]-lo[k]-span)<.04,(key,lo,hi))
            for j,delta in enumerate((0,(outer.width+inner.width)/4,outer.width/2+8)):
                x=ray(shell,spec.side,spec.z+delta,spec.y)
                y=ray(bodies[frame],spec.side,spec.z+delta,spec.y)
                z=ray(bodies[pane],spec.side,spec.z+delta,spec.y)
                check([len(x),len(y),len(z)]==[[0,0,2],[0,2,0],[2,0,0]][j],(frame,pane,j,x,y,z))
                if j==0:thickness=z[-1]-z[0]
            check(abs(thickness-(20 if doors else 6))<.03,(pane,thickness))
            results.append(dict(frame=frame,insert=pane,station=spec.z,y=spec.y,x_depth_mm=thickness))
        print('Ray samples',side,len(results),flush=True)
    return results


def run():
    check(session.Parts.Work is None, 'Batch only')
    p,st=session.Parts.OpenBaseDisplay(str(main));check(st.NumberUnloadedParts==0,'Missing part');st.Dispose()
    bodies,boxes,files,scene=read(p)
    if glazed:
        import cockpit
        glazing=cockpit.inspect(bodies,boxes)
    hosts={n:bodies[n] for n in verify.baseline['parts']}
    contacts=verify.check_pairs(p,hosts)
    print('Baseline contacts',len(contacts),flush=True)
    rows=seats(bodies,boxes)
    clearances={};skipped=0
    for a,b in itertools.combinations(bodies,2):
        if a in hosts and b in hosts:continue
        if not close(boxes[a],boxes[b]):
            skipped+=1
            continue
        gap=session.Measurement.GetMinimumDistance(bodies[a],bodies[b])[0]
        check(math.isfinite(gap) and gap>.1,(a,b,gap))
        clearances[a+' / '+b]=gap
    total=math.comb(len(bodies),2)
    check(66+len(clearances)+skipped==total,total)
    print('Pairs',total,'culled',skipped,'exact new',len(clearances),'minimum',min(clearances.values()),flush=True)
    data=dict(files=sorted(files),scene=scene,solid_count=len(bodies),bounds=boxes,base_contacts=contacts,seats=rows,clearance_mm=clearances,box_disjoint=skipped,total_pairs=total)
    if glazed:data['cockpit']=glazing
    data['door_mode']=door_mode
    if door_mode=='port-fit':
        data['port_rise_mm']=layout.PORT_FIT_HEIGHT
        data['wing_clearance_mm']={}
        for name in ('PortMiddlePanel','PortMiddleFrame'):
            gap=session.Measurement.GetMinimumDistance(bodies[name],bodies['Left'])[0]
            check(gap>.1,(name,gap))
            data['wing_clearance_mm'][name]=gap
        for name in layout.PORT_FIT_LABELS:
            spec=next(d for d in layout.doors(door_mode) if d.label==name)
            for y in (1420,1500,1550):
                check(len(ray(bodies['Fuselage'],-1,spec.z,y))==2,('Missing restored skin',name,y))
                check(not ray(bodies[name+'Frame'],-1,spec.z,y) and not ray(bodies[name+'Panel'],-1,spec.z,y),name)
        print('Port fit, wing clearance',data['wing_clearance_mm'],flush=True)
    elif door_mode=='copy-right':
        data['mirrored_door_profile_checks']={}
        for key in ('Front','Middle','Exit'):
            for role in ('Frame','Panel'):
                port=boxes['Port'+key+role];stbd=boxes['Stbd'+key+role]
                delta=max(abs(port[0][0]+stbd[1][0]),abs(port[1][0]+stbd[0][0]),
                          *(abs(port[i][j]-stbd[i][j]) for i in (0,1) for j in (1,2)))
                check(delta<.05,('Copied door does not mirror',key,role,delta))
                data['mirrored_door_profile_checks']['Port'+key+role]=delta
        data['wing_clearance_mm']={}
        for name in ('PortMiddlePanel','PortMiddleFrame'):
            gap=session.Measurement.GetMinimumDistance(bodies[name],bodies['Left'])[0]
            check(gap>.1,(name,gap))
            data['wing_clearance_mm'][name]=gap
        for name in ('PortFront','PortMiddle'):
            spec=next(d for d in layout.doors(door_mode) if d.label==name)
            y=spec.y+(spec.height+48)/2+1
            check(len(ray(bodies['Fuselage'],-1,spec.z,y))==2,('Missing restored skin',name,y))
            check(not ray(bodies[name+'Frame'],-1,spec.z,y) and not ray(bodies[name+'Panel'],-1,spec.z,y),name)
        print('Copied right-side profiles; wing clearance',data['wing_clearance_mm'],flush=True)
    (out/'audit.json').write_text(json.dumps(data,indent=2))
    if 'mesh' in sys.argv:
        (out/'mesh').mkdir(exist_ok=True)
        for tag,(key,dz) in scene.items():
            if not dz:mesh(bodies[tag],key)
    print('DONE')


if __name__=='__main__':run()
