"""Build a source-parameterized, visual-only Olympus 593 core cutaway module."""
import json
import math
from pathlib import Path
import sys

here=Path(__file__).resolve().parent;repo=here.parents[1]
sys.path.insert(0,str(here));sys.path.insert(0,str(repo/'experiments/windows'));sys.path.insert(0,str(repo/'src'))
import NXOpen as nx
import engine_visual as visual
import profiles
from windows import check,option,session,update


def extrude_polygon(part,points,depth,name,color,direction=(0.,0.,1.)):
    vertices=[nx.Point3d(*map(float,p)) for p in points]
    lines=[part.Curves.CreateLine(a,b) for a,b in zip(vertices,vertices[1:]+vertices[:1])]
    builder=part.Features.CreateExtrudeBuilder(None)
    try:
        section=part.Sections.CreateSection(.01,.0095,.5)
        section.SetAllowedEntityTypes(nx.Section.AllowTypes.OnlyCurves)
        rule=part.ScRuleFactory.CreateRuleBaseCurveDumb(lines)
        section.AddToSection([rule],lines[0],None,None,vertices[0],nx.Section.Mode.Create,False)
        builder.Section=section
        builder.Direction=part.Directions.CreateDirection(vertices[0],nx.Vector3d(*map(float,direction)),option)
        builder.Limits.StartExtend.Value.RightHandSide='0'
        builder.Limits.EndExtend.Value.RightHandSide=str(float(depth))
        feature=builder.CommitFeature();feature.SetName(name)
        bodies=list(feature.GetBodies())
    finally:builder.Destroy()
    for line in lines:line.Blank()
    check(len(bodies)==1 and bodies[0].IsSolidBody,(name,len(bodies)))
    mod=session.DisplayManager.NewDisplayModification()
    try:
        mod.ApplyToAllFaces=True;mod.NewColor=int(color);mod.NewTranslucency=0
        mod.Apply([bodies[0]])
    finally:mod.Dispose()
    return bodies[0]


def build_engine_core(out_dir,name='CM_L_EngineCoreCutaway'):
    out_dir=Path(out_dir).resolve();out_dir.mkdir(parents=True,exist_ok=True)
    path=out_dir/(name+'.prt')
    if path.exists():raise FileExistsError(path)
    spec=json.loads((repo/'parameters'/'engine_visual.json').read_text(encoding='utf8'))
    profiles_data=profiles.load()
    center_x,center_y=visual.center_from_aircraft(profiles_data,spec)
    base_z=float(spec['mount']['base_z'])
    check(visual.cutout_contains_core(spec),'Engine does not fit cutaway envelope')
    part=session.Parts.NewDisplay(str(path),nx.Part.Units.Millimeters)
    core=spec['core'];count=0
    try:
        casing=visual.sector_outline(center_x,center_y,core['case_inner_radius'],core['case_outer_radius'],
                                     *spec['core']['case_arc_degrees'],base_z)
        extrude_polygon(part,casing,core['length'],'LowerCoreCasing',129);count+=1
        for i,row in enumerate(spec['compressor_rotors'],1):
            points=visual.gear_outline(center_x,center_y,row['root_radius'],row['tip_radius'],row['teeth'],base_z+row['z'])
            extrude_polygon(part,points,row['thickness'],f'CompressorRotor_{i:02d}',216);count+=1
        for i,row in enumerate(spec['compressor_stators'],1):
            points=visual.gear_outline(center_x,center_y,row['root_radius'],row['tip_radius'],row['teeth'],base_z+row['z'],.5)
            extrude_polygon(part,points,row['thickness'],f'CompressorStator_{i:02d}',129);count+=1
        can=spec['combustor']
        for i in range(can['can_count']):
            angle=2*math.pi*i/can['can_count']
            x=center_x+can['orbit_radius']*math.cos(angle);y=center_y+can['orbit_radius']*math.sin(angle)
            points=visual.circle_outline(x,y,can['can_radius'],base_z+can['z'],32)
            extrude_polygon(part,points,can['length'],f'CombustorCan_{i+1:02d}',129);count+=1
        for i,row in enumerate(spec['turbine_rotors'],1):
            points=visual.gear_outline(center_x,center_y,row['root_radius'],row['tip_radius'],row['teeth'],base_z+row['z'])
            extrude_polygon(part,points,row['thickness'],f'TurbineRotor_{i:02d}',216);count+=1
        for i,row in enumerate(spec['turbine_stators'],1):
            points=visual.gear_outline(center_x,center_y,row['root_radius'],row['tip_radius'],row['teeth'],base_z+row['z'],.5)
            extrude_polygon(part,points,row['thickness'],f'TurbineStator_{i:02d}',129);count+=1
        after=spec['afterburner'];row=after['ring']
        points=visual.gear_outline(center_x,center_y,row['root_radius'],row['tip_radius'],row['teeth'],base_z+row['z'])
        extrude_polygon(part,points,row['thickness'],'AfterburnerFlameholder',216);count+=1
        for i in range(after['spray_bar_count']):
            angle=2*math.pi*i/after['spray_bar_count']
            x=center_x+after['spray_bar_orbit']*math.cos(angle);y=center_y+after['spray_bar_orbit']*math.sin(angle)
            points=visual.circle_outline(x,y,after['spray_bar_radius'],base_z+after['spray_bar_z'],16)
            extrude_polygon(part,points,after['spray_bar_length'],f'AfterburnerSprayBar_{i+1:02d}',129);count+=1
        update()
        solids=[body for body in part.Bodies if body.IsSolidBody]
        check(len(solids)==count and all(not f.GetFeatureErrorMessages() for f in part.Features),
              (len(solids),count))
        part.ModelingViews.WorkView.Fit()
        part.Save(nx.BasePart.SaveComponents.FalseValue,nx.BasePart.CloseAfterSave.FalseValue).Dispose()
    finally:
        pass
    manifest=dict(name=name,evidence=spec['evidence'],coordinate_system=spec['coordinate_system'],
                  units=spec['units'],engine_center_x_mm=center_x,engine_center_y_mm=center_y,
                  global_base_z_mm=spec['mount']['base_z'],solid_bodies=count,
                  note=spec['note'])
    (out_dir/(name+'-cad-proposal.json')).write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print('Saved',path.name,'with',count,'visual-only solids',flush=True)
    return path


if __name__=='__main__':
    check(session.Parts.Work is None,'Use batch NX')
    build_engine_core(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'CM_L_EngineCoreCutaway')
