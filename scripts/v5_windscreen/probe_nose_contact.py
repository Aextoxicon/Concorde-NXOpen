"""Probe a local Deck/frame contact and return the NX interference body bounds."""
from pathlib import Path
import sys
import NXOpen as nx
import NXOpen.UF
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
import shape,profiles


session=nx.Session.GetSession();uf=nx.UF.UFSession.GetUFSession()
path=Path(sys.argv[1]).resolve();a_name,b_name=sys.argv[2:4]
root,status=session.Parts.OpenBaseDisplay(str(path))
if status.NumberUnloadedParts:raise RuntimeError(status.NumberUnloadedParts)
status.Dispose()
found={}
for comp in root.ComponentAssembly.RootComponent.GetChildren():
    p=comp.Prototype;p.LoadThisPartFully()
    if Path(p.FullPath).stem in (a_name,b_name):
        solids=[body for body in p.Bodies if body.IsSolidBody]
        found[Path(p.FullPath).stem]=(comp,solids[0])
ca,ba=found[a_name];cb,bb=found[b_name]
oa=ca.FindOccurrence(ba);ob=cb.FindOccurrence(bb)
print('bodyBounds',a_name,uf.ModlGeneral.AskBoundingBoxExact(oa.Tag,0),b_name,uf.ModlGeneral.AskBoundingBoxExact(ob.Tag,0))
print('distance',session.Measurement.GetMinimumDistance(oa,ob)[0])
test=root.AnalysisManager.CreateSimpleInterferenceObject()
try:
    test.InterferenceType=test.InterferenceMethod.InterferenceSolid
    test.FirstBody.SetValue(oa,None,nx.Point3d(0.,0.,0.));test.SecondBody.SetValue(ob,None,nx.Point3d(0.,0.,0.))
    print('enum',test.Result.NoInterference,test.Result.OnlyEdgesOrFacesInterfere,
          test.Result.InterferenceExists,test.Result.CanNotPerformCheck,flush=True)
    result=test.PerformCheck();print('result',result,'intersections',len(test.GetInterferenceResults()))
    for body in test.GetInterferenceResults():
        print('intersection',uf.ModlGeneral.AskBoundingBoxExact(body.Tag,0),len(body.GetFaces()),len(body.GetEdges()))
        print('MassMethods',[n for n in dir(uf.ModlGeneral) if 'mass' in n.lower() or 'volume' in n.lower()],flush=True)
        if len(sys.argv)>4:
            stl=session.DexManager.CreateStlCreator()
            try:
                stl.OutputFile=str(Path(sys.argv[4]).resolve())
                stl.ChordalTol=.2;stl.AdjacencyTol=.01;stl.AutoNormalGen=True
                stl.ErrorMessageDisplay=False;stl.OutputType=nx.STLCreator.OutputTypeEnum.Binary
                if not stl.ExportSelectionBlock.Add(body):raise RuntimeError('Cannot export interference body')
                stl.Commit()
            finally:stl.Destroy()
finally:test.Destroy()
rows=profiles.load()['stations']
identity=[float(i%5==0) for i in range(16)]
for side,label in ((-1,'Port'),(1,'Stbd')):
    points=shape.front5(side,rows,profiles.fuselage)
    x=sum(p[0] for p in points)/len(points);z=sum(p[1] for p in points)/len(points)
    values=[]
    for name,body in ((a_name,ba),(b_name,bb)):
        hits=sorted((h.HitPoint[1] for h in uf.Modeling.TraceARay(1,[body.Tag],[x,2500.,z],[0.,-1.,0.],identity,0)[1]),reverse=True)
        values.append((name,hits))
    print('centreRay',label,x,z,values)
