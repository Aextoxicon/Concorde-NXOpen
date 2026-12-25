"""Reopen and audit a simplified engine-core PRT in a separate NX process."""
import json
from pathlib import Path
import sys
import NXOpen as nx
import NXOpen.UF

repo=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(repo/'experiments/windows'));sys.path.insert(0,str(repo/'src'))
from windows import check,session,uf
import engine_visual,profiles

source=Path(sys.argv[1]).resolve();report=Path(sys.argv[2]).resolve()
check(not report.exists(),'Use a fresh report path')
part,status=session.Parts.OpenBaseDisplay(str(source))
check(status.NumberUnloadedParts==0,'Unloaded engine PRT');status.Dispose()
bodies=list(part.Bodies);solids=[body for body in bodies if body.IsSolidBody]
check(len(bodies)==37 and len(solids)==37,('Engine body count',len(bodies),len(solids)))
check(all(not f.Suppressed and not f.GetFeatureErrorMessages() for f in part.Features),'Engine feature errors')
boxes=[]
spec=json.loads((Path(__file__).resolve().parents[2]/'parameters'/'engine_visual.json').read_text(encoding='utf8'))
center_x,center_y=engine_visual.center_from_aircraft(profiles.load(),spec);base_z=spec['mount']['base_z']
for body in solids:
    low,axes,size=uf.ModlGeneral.AskBoundingBoxExact(body.Tag,0)
    high=[x+d for x,d in zip(low,size)]
    check(abs(axes[0][0]-1)<1e-6 and abs(axes[1][1]-1)<1e-6 and abs(axes[2][2]-1)<1e-6,axes)
    check(abs(low[0]-center_x)<=455.1 and abs(high[0]-center_x)<=455.1 and
          abs(low[1]-center_y)<=455.1 and abs(high[1]-center_y)<=455.1,
          (low,high))
    check(low[2]>=base_z-.02 and high[2]<=base_z+5800.02,(low,high))
    boxes.append(dict(name=body.Name,color=body.Color,low=list(low),high=high))
data=dict(part=source.name,solids=len(solids),coordinate_system='NX absolute WCS in standalone engine module',
          axis='Z longitudinal; Y up',units='mm',evidence='CAD_PROPOSAL',bounds=boxes)
report.write_text(json.dumps(data,indent=2),encoding='utf8')
print('PASS engine core',len(solids),'solids',flush=True)
