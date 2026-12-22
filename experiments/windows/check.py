"""Measure actual window walls, rays and assembly contacts after reopening."""
from pathlib import Path
import sys
import json
from collections import Counter

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parents[1]/'src')]
from windows import session,uf,nx,update,check
import verify

model=uf.Modeling
identity=[float(i%5==0) for i in range(16)]


def hits(body,sign,z,y):
    count,points=model.TraceARay(1,[body.Tag],[0.,float(y),float(z)],[float(sign),0.,0.],identity,0)
    check(count==len(points),'Ray query incomplete')
    return [abs(p.HitPoint[0]) for p in points]


def verify_rows(part,width,height,radius,pitch):
    body,=part.Bodies
    check(body.IsSolidBody and len(body.GetFaces())==846,'Unexpected solid or face count')
    features=list(part.Features)
    errors=[f.Name for f in features if f.GetFeatureErrorMessages() or f.Suppressed]
    check(not errors,errors)
    counts=Counter(f.FeatureType for f in features)
    check(counts['Pattern Feature']==4 and counts['Mirror Feature']==2 and counts['SKETCH']==2,counts)
    result=[]
    for sign,side in [(-1,'Left'),(1,'Right')]:
        for group,z0,n in [('Forward',16000,21),('Aft',29200,32 if sign<0 else 31)]:
            for i in range(n):
                result.append(dict(side=side,group=group,index=i+1,sign=sign,z=z0+pitch*i,y=580,walls=[]))
    for f in body.GetFaces():
        kind=model.AskFaceType(f.Tag)
        if kind not in (16,22):continue
        lo,_,size=uf.ModlGeneral.AskBoundingBoxExact(f.Tag,0)
        if lo[2]<100 or lo[2]>61000:continue
        rec=min((a for a in result if a['sign']*lo[0]>0),key=lambda a:abs(a['z']-lo[2]-size[2]/2))
        adjacent={model.AskFaceType(g.Tag) for e in f.GetEdges() for g in e.GetFaces()}
        check({43,65}<=adjacent,('Incomplete wall',rec['z']))
        if kind==16:check(abs(model.AskFaceData(f.Tag)[4]-radius)<.005,'Radius mismatch')
        rec['walls'].append((kind,lo,size))
    for rec in result:
        walls=rec.pop('walls');z,y,sign=rec['z'],rec['y'],rec['sign']
        check(Counter(t[0] for t in walls)=={16:4,22:4},('Invalid wall group',rec))
        for k,center,expected,label in [(1,y,height,'height'),(2,z,width,'width')]:
            low=min(lo[k] for _,lo,size in walls);high=max(lo[k]+size[k] for _,lo,size in walls)
            check(abs(high-low-expected)<.02 and abs((high+low)/2-center)<.02,('Extent mismatch',rec,low,high))
            rec[label]=high-low
        check(not hits(body,sign,z,y),('Blocked center',rec))
        solid=hits(body,sign,z+width/2+12,y)
        check(len(solid)==2 and 1.39<abs(solid[0]-solid[1])<2.,('Missing side skin',rec,solid))
        rec['adjacent_ray_mm']=abs(solid[0]-solid[1])
    check(len(hits(body,1,29200+31*pitch,580))==2,'Right-side blank missing')
    for sign in (-1,1):check(len(hits(body,sign,28100,580))==2,'Cabin break missing')
    print('Checked',len(result),'apertures',width,height,radius,pitch,flush=True)
    return result


def run():
    src=Path(sys.argv[1]).resolve()
    p,st=session.Parts.OpenBaseDisplay(str(src))
    check(st.NumberUnloadedParts==0,'Missing components');st.Dispose()
    if 'edit' in sys.argv:
        params={e.Name:e for e in p.Expressions}
        for values in [(122,180,48,550),(132,192,50,545),(122,180,48,550)]:
            for key,num in zip(('WindowWidth','WindowHeight','WindowRadius','WindowPitch'),values):
                params[key].RightHandSide=str(num)
            update();verify_rows(p,*values)
        print('Rebuild and reversal passed; changes not saved')
        return
    children=p.ComponentAssembly.RootComponent.GetChildren()
    check(len(children)==6,'Wrong assembly')
    bodies={};windows=None
    for top in children:
        top.Prototype.LoadThisPartFully()
        check(Path(top.Prototype.FullPath).parent==src.parent and not top.IsSuppressed,'Subassembly reference')
        for c in top.GetChildren() or [top]:
            a=c.Prototype;a.LoadThisPartFully();file=Path(a.FullPath);name=file.stem[3:]
            check(file.parent==src.parent and file.name.startswith('CW_') and not c.IsSuppressed,file)
            body,=a.Bodies;occ=c.FindOccurrence(body);check(occ.IsOccurrence and body.IsSolidBody,name)
            bodies[name]=occ
            low,_,size=uf.ModlGeneral.AskBoundingBoxExact(occ.Tag,0)
            ref=verify.baseline['parts'][name]
            check(max(abs(i-j) for i,j in zip(list(low)+list(size),ref['min_mm']+ref['size_mm']))<.05,name)
            if name=='Fuselage':windows=verify_rows(a,122,180,48,550)
    check(bodies.keys()==verify.baseline['parts'].keys(),'Component mismatch')
    contacts=verify.check_pairs(p,bodies)
    report=dict(classification='CAD_PROPOSAL',windows=windows,parts=len(bodies),pairs=66,contacts=contacts)
    with (src.parent/'windows.json').open('x') as f:json.dump(report,f,indent=2)
    print('PASS 66 pairs;',len(contacts),'contacts',flush=True)
    if 'mesh' in sys.argv:
        path=src.parent.parent/'window-shell.stl';check(not path.exists(),path)
        t=session.DexManager.CreateStlCreator()
        try:
            t.OutputFile=str(path);t.ChordalTol=.35;t.AdjacencyTol=.02;t.AutoNormalGen=True
            t.ErrorMessageDisplay=False;t.OutputType=nx.STLCreator.OutputTypeEnum.Binary
            check(t.ExportSelectionBlock.Add(bodies['Fuselage']),'Export failed');t.Commit()
        finally:t.Destroy()


if __name__=='__main__':run()
