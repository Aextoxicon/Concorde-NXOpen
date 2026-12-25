"""Verify a rotated root assembly maps legacy coordinates to NX aircraft WCS."""
import json
from pathlib import Path
import sys
import NXOpen as nx
import NXOpen.UF

repo=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(repo/'experiments/windows'))
from windows import check,session,uf

root_path=Path(sys.argv[1]).resolve();report=Path(sys.argv[2]).resolve()
check(not report.exists(),'Use a fresh audit report')
root,status=session.Parts.OpenBaseDisplay(str(root_path))
check(status.NumberUnloadedParts==0,'Unloaded reoriented root');status.Dispose()
children=list(root.ComponentAssembly.RootComponent.GetChildren())
check(len(children)==1,('Wrapper top components',len(children)))
component=children[0];position,rotation=component.GetPosition()
expected=((0.,1.,0.),(0.,0.,1.),(1.,0.,0.))
actual=((rotation.Xx,rotation.Xy,rotation.Xz),(rotation.Yx,rotation.Yy,rotation.Yz),
        (rotation.Zx,rotation.Zy,rotation.Zz))
check(all(abs(actual[i][j]-expected[i][j])<1e-7 for i in range(3) for j in range(3)),actual)
check(max(abs(position.X),abs(position.Y),abs(position.Z))<1e-7,
      (position.X,position.Y,position.Z))

occurrences=[];all_files=set()
def walk(parent,parent_path=''):
    for child in parent.GetChildren() or []:
        part=child.Prototype;load=part.LoadThisPartFully()
        if load is not None:
            try:check(load.NumberUnloadedParts==0,part.FullPath)
            finally:load.Dispose()
        path=parent_path+'/'+child.Name if parent_path else child.Name
        all_files.add(Path(part.FullPath).resolve())
        if child.GetChildren():
            walk(child,path)
            continue
        solids=[body for body in part.Bodies if body.IsSolidBody]
        check(len(solids)>=1,(path,len(solids)))
        for index,body in enumerate(solids,1):
            occurrence=child.FindOccurrence(body)
            check(occurrence is not None and occurrence.IsOccurrence,(path,index))
            low,axes,body_size=uf.ModlGeneral.AskBoundingBoxExact(occurrence.Tag,0)
            high=[value+length for value,length in zip(low,body_size)]
            occurrences.append(dict(path=path,part=Path(part.FullPath).name,body_index=index,
                                    low=list(low),high=high))

walk(root.ComponentAssembly.RootComponent)
check(all(p.parent==root_path.parent for p in all_files),
      [str(p) for p in all_files if p.parent!=root_path.parent])
low=[min(o['low'][i] for o in occurrences) for i in range(3)]
high=[max(o['high'][i] for o in occurrences) for i in range(3)]
size=[b-a for a,b in zip(low,high)]
check(61600<=size[0]<=61750,size)
check(25550<=size[1]<=25650,size)
check(9300<=size[2]<=9500,size)
data=dict(root=root_path.name,coordinate_system='NX absolute WCS',
          rotation_matrix=[list(row) for row in actual],translation_mm=[position.X,position.Y,position.Z],
          old_to_nx_axes={'oldZ':'newX longitudinal','oldX':'newY lateral','oldY':'newZ up'},
          bounds_low=low,bounds_high=high,bounds_size=size,solid_bodies=len(occurrences),
          unique_parts=len(all_files),unloaded=0,instances_detail=occurrences)
report.write_text(json.dumps(data,indent=2),encoding='utf8')
print('PASS NX WCS',root_path.name,'bounds',size,'solids',len(occurrences),flush=True)
