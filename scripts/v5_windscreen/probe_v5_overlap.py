"""Locate V5 pane/fuselage interference from saved full assembly components."""
import sys
from pathlib import Path
import NXOpen as nx
import NXOpen.UF

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(here));sys.path.insert(0,str(repo/'experiments/cabin'))
sys.path.insert(0,str(repo/'experiments/windows'));sys.path.insert(0,str(repo/'src'))
import profiles,shape,cockpit


assembly=Path(sys.argv[1]).resolve();glass_name=sys.argv[2]
session=nx.Session.GetSession();uf=nx.UF.UFSession.GetUFSession()
root,status=session.Parts.OpenBaseDisplay(str(assembly))
print('unloaded',status.NumberUnloadedParts);status.Dispose()


def find(parent,name):
    for comp in parent.GetChildren():
        part=comp.Prototype
        load=part.LoadThisPartFully()
        if load is not None:
            try:
                if load.NumberUnloadedParts:raise RuntimeError(part.FullPath)
            finally:load.Dispose()
        if Path(part.FullPath).stem==name:return comp
        if part.ComponentAssembly is not None and part.ComponentAssembly.RootComponent is not None:
            found=find(part.ComponentAssembly.RootComponent,name)
            if found:return found
    return None


fuselage=find(root.ComponentAssembly.RootComponent,'V5_AftFuselage')
glass=find(root.ComponentAssembly.RootComponent,glass_name)
if not fuselage or not glass:raise RuntimeError((fuselage,glass))
fb,=fuselage.Prototype.Bodies;gb,=glass.Prototype.Bodies
fo=fuselage.FindOccurrence(fb);go=glass.FindOccurrence(gb)
print('fuselageBounds',uf.ModlGeneral.AskBoundingBoxExact(fo.Tag,0)[:3])
print('glassBounds',uf.ModlGeneral.AskBoundingBoxExact(go.Tag,0)[:3])
print('minDistance',session.Measurement.GetMinimumDistance(fo,go)[0])
check=session.Parts.Work.AnalysisManager.CreateSimpleInterferenceObject()
try:
    check.InterferenceType=check.InterferenceMethod.InterferenceSolid
    check.FirstBody.SetValue(fo,None,nx.Point3d(0.,0.,0.))
    check.SecondBody.SetValue(go,None,nx.Point3d(0.,0.,0.))
    result=check.PerformCheck();details=check.GetInterferenceResults()
    print('interference',result,'detail',details,'detailtype',type(details),flush=True)
    print('detaildir',[n for n in dir(details) if not n.startswith('_')],flush=True)
    if details:
        item=details[0]
        print('firstdetail',item,type(item),[n for n in dir(item) if not n.startswith('_')],flush=True)
        for body in details:print('interferenceBodyBounds',uf.ModlGeneral.AskBoundingBoxExact(body.Tag,0),flush=True)
finally:check.Destroy()

rows=profiles.load()['stations']


def ray(body,x,z):
    return sorted((h.HitPoint[1] for h in uf.Modeling.TraceARay(1,[body.Tag],
        [float(x),2500.,float(z)],[0.,-1.,0.],[float(i%5==0) for i in range(16)],0)[1]),reverse=True)


for key,points in cockpit.profiles():
    if key in ('StbdDirect','StbdQuarter'):
        x=sum(p[0] for p in points)/len(points);z=sum(p[1] for p in points)/len(points)
        print(key,'centre',x,z,'shell',ray(fo,x,z),'glass',ray(go,x,z))
print('main',shape.front5(1,rows,profiles.fuselage))
