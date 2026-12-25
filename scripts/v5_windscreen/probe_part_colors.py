"""Read native NX body colors from selected PRT files."""
from pathlib import Path
import sys
import NXOpen as nx


session=nx.Session.GetSession()
for raw in sys.argv[1:]:
    path=Path(raw).resolve()
    part,status=session.Parts.OpenBaseDisplay(str(path))
    try:
        if status.NumberUnloadedParts:raise RuntimeError((path,status.NumberUnloadedParts))
    finally:status.Dispose()
    print(path.name,flush=True)
    for body in part.Bodies:
        print('body',body.Name,'solid',body.IsSolidBody,'color',body.Color,
              'layer',body.Layer,flush=True)
    part.Close(nx.BasePart.CloseWholeTree.TrueValue,nx.BasePart.CloseModified.CloseModified,None)
