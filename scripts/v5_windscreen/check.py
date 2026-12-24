"""Reopen only in a clean NX session, verify interfaces, export measured occurrences."""
import itertools
import json
import math
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from nose import build,session,check,panes,shape,out,cockpit,prefix,curved,five,SEAT_OUTSET
import inspect_cabin as audit
from windows import nx,uf


def run():
    report=out.parent/'audit.json'
    check(session.Parts.Work is None and not report.exists() and not (out.parent/'mesh').exists(),'Fresh inspection required')
    p,st=session.Parts.OpenBaseDisplay(str(build.path('Nose5')))
    check(st.NumberUnloadedParts==0,'Unloaded parts');st.Dispose()
    bodies={};boxes={}
    ignore_mullion='no-mullion' in sys.argv[2:]
    for c in p.ComponentAssembly.RootComponent.GetChildren():
        part=c.Prototype;part.LoadThisPartFully()
        key=Path(part.FullPath).stem[len(prefix):]
        if ignore_mullion and key=='Mullion':continue
        check(not c.IsSuppressed and Path(part.FullPath).resolve()==build.path(key) and key not in bodies,key)
        check(all(not f.Suppressed and not f.GetFeatureErrorMessages() for f in part.Features),key)
        solids=[body for body in part.Bodies if body.IsSolidBody]
        check(len(solids)==1,(key,len(solids)))
        b=solids[0];occ=c.FindOccurrence(b)
        check(occ.IsOccurrence,key)
        bodies[key]=occ;boxes[key]=audit.measure(occ)
    expected={'Droop','Deck'}|({'Mullion'} if not ignore_mullion else set())|{k+r for k,_ in panes() for r in ('Glass','Frame')}
    expected_count=14 if ignore_mullion else 15
    check(set(bodies)==expected and len(bodies)==expected_count,'Wrong set')
    seam=boxes['Deck'][0][2]-boxes['Droop'][1][2]
    check(abs(seam-shape.SEAM)<.03,seam)
    gaps={}
    contacts=[]
    for a,b in itertools.combinations(sorted(bodies),2):
        gap=session.Measurement.GetMinimumDistance(bodies[a],bodies[b])[0]
        check(math.isfinite(gap) and gap>=0,(a,b,gap))
        if gap<=.1:
            test=p.AnalysisManager.CreateSimpleInterferenceObject()
            try:
                test.InterferenceType=test.InterferenceMethod.InterferenceSolid
                test.FirstBody.SetValue(bodies[a],None,nx.Point3d(0.,0.,0.))
                test.SecondBody.SetValue(bodies[b],None,nx.Point3d(0.,0.,0.))
                result=test.PerformCheck()
                check(result in (test.Result.NoInterference,test.Result.OnlyEdgesOrFacesInterfere),(a,b,gap,str(result)))
                contacts.append([a,b,str(result)])
            finally:test.Destroy()
        gaps[a+' / '+b]=gap
    def hits(key,x,z):
        values=uf.Modeling.TraceARay(1,[bodies[key].Tag],[float(x),2000.,float(z)],[0.,-1.,0.],audit.identity,0)[1]
        return sorted((h.HitPoint[1] for h in values),reverse=True)
    bows={}
    plane_residuals={}
    for k,loop in panes():
        plane=shape.window_plane(loop,build.data['stations'],build.geo.fuselage,True) if k.endswith('Main') else None
        if not curved and plane:plane_residuals[k]=plane[3]
        outside=-(SEAT_OUTSET+5) if five else -3
        for offset,order in [(None,0),(10,1),(outside,2)]:
            poly=cockpit.inset(loop,offset) if offset is not None else []
            samples=[tuple((a+b)/2 for a,b in zip(v,w)) for v,w in zip(poly,poly[1:]+poly[:1])]
            for x,z in samples or [tuple(sum(axis)/len(loop) for axis in zip(*loop))]:
                glass,frame,deck=[hits(key,x,z) for key in (k+'Glass',k+'Frame','Deck')]
                expected=[[2,0,2],[0,2,2],[0,0,2]]
                check([len(glass),len(frame),len(deck)]==expected[order],(k,x,z,glass,frame,deck))
                if order<2 and deck:check(abs(deck[0]-cockpit.CUT_Y)<.03,(k,deck))
                if order==0:
                    thickness=10 if k.endswith('Main') else 8
                    check(abs(glass[0]-glass[1]-thickness)<.03,(k,glass,thickness))
                    if k.endswith('Main'):
                        if not curved:
                            a,b,c,_=plane
                            check(abs(glass[0]-(a*x+b*z+c-1))<.03,k)
                        def height(s):
                            pair=hits(k+'Glass',s,z)
                            check(len(pair)==2 and abs(pair[0]-pair[1]-10)<.03,(k,pair))
                            return pair[0]
                        bow=glass[0]-(height(x-220)+height(x+220))/2
                        check(.2<bow<45 if curved else abs(bow)<.03,(k,bow))
                        bows[k]=bow
    check(abs(bows['PortMain']-bows['StbdMain'])<.1,bows)
    (out.parent/'mesh').mkdir()
    for key,b in bodies.items():audit.mesh(b,key)
    data=dict(bounds=boxes,scene={k:[k,0] for k in bodies},gap_mm=gaps,seam_mm=seam,angle_deg=shape.ANGLE)
    data.update(curved=curved,bow_y_mm=bows)
    data.update(plane_fit_residual_mm=plane_residuals,contacts=contacts)
    report.write_text(json.dumps(data,indent=2))
    print('PASS',len(bodies),'solids;',len(gaps),'pairs; min',min(gaps.values()),'seam',seam)


if __name__=='__main__':run()
