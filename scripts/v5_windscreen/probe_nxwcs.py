"""Probe nested NXWCS component transforms and occurrence bounding boxes."""
from pathlib import Path
import sys
import NXOpen as nx
import NXOpen.UF

session=nx.Session.GetSession();uf=nx.UF.UFSession.GetUFSession()
root,status=session.Parts.OpenBaseDisplay(str(Path(sys.argv[1]).resolve()))
if status.NumberUnloadedParts:raise RuntimeError(status.NumberUnloadedParts)
status.Dispose()


def matrix(rotation):
    return ((rotation.Xx,rotation.Xy,rotation.Xz),(rotation.Yx,rotation.Yy,rotation.Yz),
            (rotation.Zx,rotation.Zy,rotation.Zz))


def walk(parent,path='',depth=0):
    for comp in parent.GetChildren() or []:
        pos,rot=comp.GetPosition();p=comp.Prototype;p.LoadThisPartFully()
        current=path+'/'+comp.Name if path else comp.Name
        print('component',current,'depth',depth,'pos',(pos.X,pos.Y,pos.Z),'rot',matrix(rot),flush=True)
        if p.ComponentAssembly is not None and comp.GetChildren():
            walk(comp,current,depth+1)
        else:
            for index,body in enumerate(p.Bodies,1):
                if not body.IsSolidBody:continue
                local=uf.ModlGeneral.AskBoundingBoxExact(body.Tag,0)
                occ=comp.FindOccurrence(body)
                world=uf.ModlGeneral.AskBoundingBoxExact(occ.Tag,0) if occ else None
                print('body',current,index,'local',local[0],local[2],'world',world[0] if world else None,
                      world[2] if world else None,flush=True)

walk(root.ComponentAssembly.RootComponent)
