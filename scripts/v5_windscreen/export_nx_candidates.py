"""Export the isolated pane candidate solids to temporary analysis meshes."""
import sys
from pathlib import Path
import NXOpen as nx
import NXOpen.UF


assembly_path=Path(sys.argv[1]).resolve()
out=assembly_path.parent.parent/'mesh'
if out.exists() and any(out.iterdir()):raise FileExistsError(out)
out.mkdir(exist_ok=True)
session=nx.Session.GetSession()
part,status=session.Parts.OpenBaseDisplay(str(assembly_path))
if status.NumberUnloadedParts:raise RuntimeError(status.NumberUnloadedParts)
status.Dispose()
for comp in part.ComponentAssembly.RootComponent.GetChildren():
    proto=comp.Prototype
    load=proto.LoadThisPartFully()
    if load is not None:
        try:
            if load.NumberUnloadedParts:raise RuntimeError(proto.FullPath)
        finally:load.Dispose()
    for body in proto.Bodies:
        kind='solid' if body.IsSolidBody else 'sheet'
        stl=session.DexManager.CreateStlCreator()
        try:
            stl.OutputFile=str(out/(Path(proto.FullPath).stem+'_'+kind+'.stl'))
            stl.ChordalTol=.25;stl.AdjacencyTol=.015;stl.AutoNormalGen=True
            stl.ErrorMessageDisplay=False
            stl.OutputType=nx.STLCreator.OutputTypeEnum.Binary
            if not stl.ExportSelectionBlock.Add(body):raise RuntimeError(proto.FullPath)
            stl.Commit()
        finally:stl.Destroy()
print('Exported',len(list(out.glob('*.stl'))),'candidate meshes')
