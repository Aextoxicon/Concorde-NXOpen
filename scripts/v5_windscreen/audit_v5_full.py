"""Independently audit a full V5 assembly and its cockpit interfaces."""
import itertools
import json
import math
from pathlib import Path
import sys

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(here));sys.path.insert(0,str(repo/'experiments/cabin'))
sys.path.insert(0,str(repo/'experiments/windows'));sys.path.insert(0,str(repo/'src'))
import NXOpen as nx
import build,layout,cockpit,shape,profiles
from windows import check,session,uf


def run():
    assembly_path=Path(sys.argv[1]).resolve()
    variant=sys.argv[2]
    out=assembly_path.parent
    report=out/(sys.argv[3] if len(sys.argv)>3 else 'v5-audit.json')
    check(not report.exists(),'Fresh audit report required')
    check(session.Parts.Work is None and session.Parts.Display is None,'Use an independent NX session')
    root,status=session.Parts.OpenBaseDisplay(str(assembly_path))
    check(status.NumberUnloadedParts==0,'Unloaded main assembly')
    status.Dispose()
    occurrences=[]
    def walk(component,depth=0,parent_path=''):
        for child in component.GetChildren() or []:
            part=child.Prototype;load=part.LoadThisPartFully()
            if load is not None:
                try:check(load.NumberUnloadedParts==0,part.FullPath)
                finally:load.Dispose()
            check(not child.IsSuppressed,child.Name)
            check(all(not f.Suppressed and not f.GetFeatureErrorMessages() for f in part.Features),part.FullPath)
            path=parent_path+'/'+child.Name if parent_path else child.Name
            occurrences.append((child,part,depth+1,path))
            if child.GetChildren():walk(child,depth+1,path)
    walk(root.ComponentAssembly.RootComponent)
    files={Path(part.FullPath).resolve() for _,part,_,_ in occurrences}
    check(all(path.parent==out for path in files),sorted(str(p) for p in files if p.parent!=out))
    names=[Path(part.FullPath).stem for _,part,_,_ in occurrences]
    prefix='V5_' if variant=='planar' else 'V51_'
    check('CM_Fuselage' not in names and 'CM_Cockpit' not in names,names)
    check(names.count('V5_AftFuselage')==1 and names.count(prefix+'Droop')==1,names)
    check(sum(1 for n in names if n.startswith(('V5_','V51_')))>=15,names)
    root_children=root.ComponentAssembly.RootComponent.GetChildren()
    check(len(root_children)==9,len(root_children))
    items=[];solid_count=0;sheet_count=0
    for comp,part,depth,path in occurrences:
        bodies=list(part.Bodies)
        for body in bodies:
            if body.IsSolidBody:solid_count+=1
            else:sheet_count+=1
        items.append(dict(instance=path,file=Path(part.FullPath).name,depth=depth,
                          bodies=len(bodies),solids=sum(1 for b in bodies if b.IsSolidBody),
                          sheets=sum(1 for b in bodies if not b.IsSolidBody)))
    def locate(name):
        matches=[c for c,p,_,_ in occurrences if Path(p.FullPath).stem==name]
        check(len(matches)==1,(name,len(matches)))
        comp=matches[0];part=comp.Prototype
        solids=[body for body in part.Bodies if body.IsSolidBody]
        check(len(solids)==1,(name,len(solids)))
        body=solids[0]
        return comp,body
    aft_comp,aft_body=locate('V5_AftFuselage')
    droop_comp,droop_body=locate(prefix+'Droop')
    deck_comp,deck_body=locate(prefix+'Deck')
    rows=profiles.load()['stations']
    main={}
    def trace(body,x,z):
        return sorted((h.HitPoint[1] for h in uf.Modeling.TraceARay(
            1,[body.Tag],[float(x),2500.,float(z)],[0.,-1.,0.],
            [float(i%5==0) for i in range(16)],0)[1]),reverse=True)
    for side,label in ((-1,'Port'),(1,'Stbd')):
        points=shape.front5(side,rows,profiles.fuselage)
        centre=(sum(p[0] for p in points)/len(points),sum(p[1] for p in points)/len(points))
        deck_hits=trace(deck_body,centre[0],centre[1])
        check(len(deck_hits)==2 and abs(deck_hits[0]-cockpit.CUT_Y)<.03,
              (label,'five-edge recessed pane seat',deck_hits))
        key=prefix+label+'MainGlass'
        glass_comp,glass_body=locate(key)
        glass_hits=trace(glass_body,centre[0],centre[1])
        check(len(glass_hits)==2,(label,key,glass_hits))
        thickness=glass_hits[0]-glass_hits[1]
        check(abs(thickness-10.)<.2,(label,key,thickness))
        main[label]=dict(centre_xz=list(centre),deck_seat_hits=deck_hits,
                         glass_hits=glass_hits,glass_thickness_y_mm=thickness)
    # The uncut skin just outboard of each main pane must still be present.
    controls={}
    for side,label in ((-1,'Port'),(1,'Stbd')):
        x=side*1100.;z=7440.
        hits=trace(deck_body,x,z)
        check(any(y>0 for y in hits),(label,'control point lost upper skin',hits))
        controls[label]=hits
    manager=root.AnalysisManager
    v5_parts=[Path(part.FullPath).stem for _,part,_,_ in occurrences
              if Path(part.FullPath).stem.startswith(('V5_','V51_')) and
              Path(part.FullPath).stem not in ('V5_Nose','V5_Fuselage','V5_AftFuselage','V5_Deck','V51_Deck','V5_Droop','V51_Droop')]
    interference={};minimum_clearance={}
    pairs=[(prefix+'Deck','V5_AftFuselage'),(prefix+'Deck',prefix+'Droop')]
    pairs.extend((prefix+'Deck',name) for name in v5_parts)
    for a_name,b_name in pairs:
        a_comp,a_body=locate(a_name);b_comp,b_body=locate(b_name)
        a_occ=a_comp.FindOccurrence(a_body);b_occ=b_comp.FindOccurrence(b_body)
        test=manager.CreateSimpleInterferenceObject()
        try:
            test.InterferenceType=test.InterferenceMethod.InterferenceSolid
            test.FirstBody.SetValue(a_occ,None,nx.Point3d(0.,0.,0.))
            test.SecondBody.SetValue(b_occ,None,nx.Point3d(0.,0.,0.))
            result=test.PerformCheck()
            check(result in (test.Result.NoInterference,test.Result.OnlyEdgesOrFacesInterfere),
                  (a_name,b_name,str(result)))
            state='NoInterference' if result==test.Result.NoInterference else 'OnlyEdgesOrFacesInterfere'
            interference[a_name+' / '+b_name]=state
            minimum_clearance[a_name+' / '+b_name]=float(session.Measurement.GetMinimumDistance(a_occ,b_occ)[0])
        finally:test.Destroy()
    data=dict(variant=variant,assembly=assembly_path.name,root_components=len(root_children),
              instances=len(occurrences),unique_parts=len(files),solid_bodies=solid_count,
              sheet_bodies=sheet_count,unloaded=0,main_windows=main,control_rays=controls,
              cockpit_opening_mode='five-edge recessed seats; deck interior is a solid exterior mock-up',
              interference=interference,minimum_clearance_mm=minimum_clearance,instances_detail=items)
    report.write_text(json.dumps(data,indent=2),encoding='utf8')
    print('PASS',variant,'instances',len(occurrences),'solids',solid_count,
          'main thicknesses',[round(x['glass_thickness_y_mm'],3) for x in main.values()],flush=True)


if __name__=='__main__':run()
