"""Export occurrence-aware STL meshes and a preview scene for a full V5 assembly."""
import json
from pathlib import Path
import sys

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(repo/'experiments/windows'));sys.path.insert(0,str(repo/'src'))
import NXOpen as nx
from windows import check,session,uf


assembly=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
report=out/'audit.json';mesh_dir=out/'mesh'
check(not report.exists() and not mesh_dir.exists(),'Fresh export folder required')
mesh_dir.mkdir(parents=True)
root,status=session.Parts.OpenBaseDisplay(str(assembly))
check(status.NumberUnloadedParts==0,'Unloaded main assembly');status.Dispose()
scene={};bounds={};exported=set();files=set();instances=0


def identity(rotation):
    return all(abs(getattr(rotation,a)-v)<1e-7 for a,v in (
        ('Xx',1.),('Yy',1.),('Zz',1.),('Xy',0.),('Xz',0.),
        ('Yx',0.),('Yz',0.),('Zx',0.),('Zy',0.)))


def export_body(part,body,name):
    dest=mesh_dir/(name+'.stl')
    if dest.exists():return
    stl=session.DexManager.CreateStlCreator()
    try:
        stl.OutputFile=str(dest)
        stl.ChordalTol=.12 if name.endswith(('Glass','Frame','Panel')) else .5
        stl.AdjacencyTol=.015;stl.AutoNormalGen=True;stl.ErrorMessageDisplay=False
        stl.OutputType=nx.STLCreator.OutputTypeEnum.Binary
        check(stl.ExportSelectionBlock.Add(body),name)
        stl.Commit()
    finally:stl.Destroy()
    check(dest.is_file(),str(dest))


def walk(parent,parent_path='',depth=0,offset_z=0.):
    global instances
    for comp in parent.GetChildren() or []:
        part=comp.Prototype;status=part.LoadThisPartFully()
        if status is not None:
            try:check(status.NumberUnloadedParts==0,part.FullPath)
            finally:status.Dispose()
        pos,rotation=comp.GetPosition()
        check(identity(rotation) and abs(pos.X)<1e-7 and abs(pos.Y)<1e-7,
              (comp.Name,pos.X,pos.Y,rotation))
        z=offset_z+pos.Z
        path=parent_path+'/'+comp.Name if parent_path else comp.Name
        children=comp.GetChildren() or []
        if children:
            walk(comp,path,depth+1,z)
            continue
        bodies=[body for body in part.Bodies if body.IsSolidBody]
        check(len(bodies)>=1,(part.FullPath,len(bodies)))
        stem=Path(part.FullPath).stem
        files.add(Path(part.FullPath).name);instances+=1
        for index,body in enumerate(bodies,1):
            occurrence=comp.FindOccurrence(body)
            check(occurrence is not None and occurrence.IsOccurrence,(path,index))
            mesh_name=stem if len(bodies)==1 else stem+'_Body%03d'%index
            scene_path=path if len(bodies)==1 else path+'/Body%03d'%index
            low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(occurrence.Tag,0)
            check(all(abs(axes[i][i]-1.)<1e-6 for i in range(3)),axes)
            scene_item=[mesh_name,float(z)]
            if stem=='CM_L_EngineCoreCutaway':scene_item.append(int(body.Color))
            scene[scene_path]=scene_item
            bounds[scene_path]=[list(low),[v+d for v,d in zip(low,size)]]
            if mesh_name not in exported:
                export_body(part,body,mesh_name);exported.add(mesh_name)


walk(root.ComponentAssembly.RootComponent)
data=dict(source=assembly.name,scene=scene,bounds=bounds,cockpit={},
          instances=instances,unique_parts=len(files),unique_meshes=len(exported),files=sorted(files))
report.write_text(json.dumps(data,indent=2),encoding='utf8')
print('Exported',instances,'occurrences,',len(exported),'unique meshes to',mesh_dir,flush=True)
