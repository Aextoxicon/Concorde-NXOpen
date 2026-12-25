"""Create a non-destructive root wrapper mapping legacy Concorde WCS to NX aircraft WCS."""
import json
from pathlib import Path
import sys
import NXOpen as nx

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(repo/'experiments/windows'))
from windows import check,session

source=Path(sys.argv[1]).resolve();destination=Path(sys.argv[2]).resolve()
check(source.is_file(),str(source))
check(not destination.exists(),str(destination))
check(session.Parts.Work is None and session.Parts.Display is None,'Use a fresh NX batch session')
part=session.Parts.NewDisplay(str(destination),nx.Part.Units.Millimeters)
rotation=nx.Matrix3x3()
rotation.Xx=0.;rotation.Xy=1.;rotation.Xz=0.
rotation.Yx=0.;rotation.Yy=0.;rotation.Yz=1.
rotation.Zx=1.;rotation.Zy=0.;rotation.Zz=0.
child_name=source.stem+'_LegacyWCS'
component,status=part.ComponentAssembly.AddComponent(str(source),'Entire Part',child_name,
                                                       nx.Point3d(0.,0.,0.),rotation,-1)
try:check(component is not None and status.NumberUnloadedParts==0,child_name)
finally:status.Dispose()
part.ModelingViews.WorkView.Fit()
part.Save(nx.BasePart.SaveComponents.FalseValue,nx.BasePart.CloseAfterSave.FalseValue).Dispose()
data=dict(source=source.name,root=destination.name,coordinate_system='NX absolute WCS',
          legacy_to_nx=dict(newX='oldZ',newY='oldX',newZ='oldY'),
          matrix_fields=[[0.,1.,0.],[0.,0.,1.],[1.,0.,0.]],
          world_axis_map='newX=oldZ; newY=oldX; newZ=oldY',translation_mm=[0.,0.,0.],
          evidence='coordinate transformation only; source PRTs unchanged')
destination.with_suffix('.nxwcs.json').write_text(json.dumps(data,indent=2),encoding='utf8')
print('Saved',destination.name,'mapped old Z→NX X, old X→NX Y, old Y→NX Z',flush=True)
