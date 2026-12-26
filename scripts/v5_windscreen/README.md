# V5 windscreen scripts

This folder is the source location for the V5 fixed-windscreen research, NX candidate builder, full-aircraft integration, audits and comparison renderer. Narrative and evidence remain in [the nose study](../../experiments/nose5/README.md) and [the research log](../../experiments/windscreen-research/README.md). Generated PRTs, STL meshes, screenshots and logs belong under an ignored `build/` directory.

The historical V4/V5 source generators use X lateral, Y up, Z from nose to tail. New NX-native geometry uses X nose-to-tail, Y lateral (port negative, starboard positive), Z up. `reorient_to_nx_wcs.py` wraps unchanged legacy roots with the mapping old Z→new X, old X→new Y, old Y→new Z.

## NX-native root wrappers

`reorient_to_nx_wcs.py` takes a source root PRT and a new output root PRT. It adds the source assembly as one occurrence with a proper unit rotation; it does not rewrite any child part. `audit_nx_wcs.py` reopens that wrapper in a separate NX process and checks the rotation matrix, resolved PRT directory and world-space length/span/height.

```powershell
$source = Join-Path $PWD 'build/v5-color2-integrated-planar/assembly/Concorde_V5_Planar.prt'
$dest = Join-Path (Split-Path $source) 'Concorde_V5_Planar_NXWCS-new.prt'
if (Test-Path $dest) { throw 'Choose a fresh root name' }
& $nx -nx (Resolve-Path scripts/v5_windscreen/reorient_to_nx_wcs.py).Path -args $source $dest
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_nx_wcs.py).Path `
    -args $dest (Join-Path (Split-Path $dest) 'Concorde_V5_Planar_NXWCS-new-audit.json')
```

The selected axis mapping is NX X = nose-to-tail, NX Y = lateral, NX Z = up. The legacy root PRT remains unchanged; open the new `*_NXWCS.prt` wrapper when working in NX-native axes.

Run commands from the Concorde repository root with NX 2606 and `UGII_BASE_DIR` set. Never reuse an existing output directory.

## Local five-edge nose

```powershell
$nx = Join-Path $env:UGII_BASE_DIR 'NXBIN/run_journal.exe'
$d = Join-Path $PWD 'build/v5-local-planar/assembly'
if (Test-Path (Split-Path $d)) { throw 'Choose a fresh directory' }
python scripts/v5_windscreen/test_shape.py
foreach ($stage in 'panes','body') {
    & $nx -nx (Resolve-Path scripts/v5_windscreen/nose.py).Path -args $d $stage five
    if ($LASTEXITCODE) { throw $stage }
}
& $nx -nx (Resolve-Path scripts/v5_windscreen/check.py).Path -args $d five no-mullion
```

For the curved candidate, use a different `$d` and add `curved` to both `nose.py` calls and the audit call. `no-mullion` omits the separate post from the local audit; the Deck itself supplies the central strip in the integrated full assembly.

## Full-aircraft integration

`integrate_full.py` takes four arguments: the source-generated `assembly/` folder, a local nose `assembly/` folder, a fresh output `assembly/` directory, and `planar` or `curved`.

```powershell
$baseRoot = Join-Path $PWD 'build/v5-source'
./experiments/cabin/run.ps1 -Mesh -OutputDir $baseRoot
$noseDir = Join-Path $PWD 'build/v5-local-planar/assembly'
$out = Join-Path $PWD 'build/v5-full-planar/assembly'
if (Test-Path (Split-Path $out)) { throw 'Choose a fresh directory' }
& $nx -nx (Resolve-Path scripts/v5_windscreen/integrate_full.py).Path `
    -args (Join-Path $baseRoot 'assembly') $noseDir $out planar
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_v5_full.py).Path `
    -args (Join-Path $out 'Concorde_V5_Planar.prt') planar v5-audit.json
```

Build the curved local nose and full root in separate fresh directories. The two audited full roots from this study are linked in [the V5 nose study](../../experiments/nose5/README.md). The 10 mm main pane and the solid Deck are display proposals; the Deck is not a through-window pressure shell.

## Legacy generic engine cutaway (comparison only)

`parameters/engine_visual.json` defines the generic module arrangement as `CAD_PROPOSAL`. It places one cutaway at the port outboard engine position derived from the existing pod/bores parameters. The module has 37 separate bodies: a lower cradle, six compressor rotors, five stator rows, eight combustor cans, two turbine rotors and stator rows, and a flameholder/spray-bar set. Counts and dimensions are illustrative, not an as-built Olympus 593 description.

Start from the source-generated planar V5 assembly folder and use a fresh output directory:

```powershell
$source = Join-Path $PWD 'build/v5-color2-integrated-planar/assembly'
$out = Join-Path $PWD 'build/v5-engine-cutaway-new/assembly'
if (Test-Path (Split-Path $out)) { throw 'Choose a fresh directory' }
& $nx -nx (Resolve-Path scripts/v5_windscreen/integrate_engine_cutaway.py).Path -args $source $out
$root = Join-Path $out 'Concorde_V5_Planar_EngineCutaway.prt'
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_engine_cutaway.py).Path `
    -args $root (Join-Path $out 'engine-cutaway-audit.json')
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_v5_full.py).Path `
    -args $root planar v5-audit.json
$variantRoot = Split-Path $out
& $nx -nx (Resolve-Path scripts/v5_windscreen/export_v5_full.py).Path -args $root $variantRoot
python scripts/v5_windscreen/render_engine_cutaway.py $variantRoot
```

The standard planar V5 root remains untouched. The optional cutaway opens only one port-side engine; other engines stay closed. It is a display study, not an engine-performance or manufacturing model.

## Standalone single-engine Mk 610 chain

`integrate_single_engine_mk610.py` builds [Concorde_Mk610_SingleEngine_NXWCS.prt](../../build/mk610-single-engine-chain-v4/assembly/Concorde_Mk610_SingleEngine_NXWCS.prt) with exactly three parts in the chain: the source-generated intake, the 133-solid Mk 610 core, and one `CM_L_Type28SingleNozzle_Ground21.prt`. This is the preferred review file for checking one engine from inlet to exhaust. The earlier `CM_L_Type28DualNozzle_*` modules remain historical comparison variants and are not used in this standalone chain.

The standalone audit checks the NX axial order and reports 100 mm gaps from intake to core and core to nozzle. The corrected single-engine nozzle uses one `SecondaryNozzleBodyOpenSector` body with the existing 100-degree cutaway opening and 1050 mm X length; the motor and ball screw remain separate mechanism proposals. The nozzle has 47 Ground21 solids. The nozzle station and all local detail dimensions remain `CAD_PROPOSAL`.

`integrate_full_single_engine_mk610.py` places this single-engine chain into a fresh full-aircraft root. Only the port outboard engine subassembly is replaced; the fuselage, wings, tail, cockpit, doors, windows, right nacelle and other V5 aircraft components are copied from the original planar source. The independent full-aircraft audit records the changed subassembly and the unchanged top-level component set.

`integrate_full_single_engine_original_tail_mk610.py` is the unified-aircraft review variant. It replaces only the port cutaway cowl and the 133-solid internal core, while retaining the original `CM_L_Nozzle_1/2` and `CM_R_Nozzle_1/2` external nozzle parts. Use this variant when comparing aircraft silhouettes; use the standalone v4 PRT when reviewing the proposed Type 28 nozzle body itself.

The latest blade visual proposal uses `swept_blade_sector_outline_yz` for compressor and turbine rows. It is based on the readable AE PDF blade-diagram pages 11 and 15 only as a shape cue; it does not establish Mk 610 blade counts, coordinates or airfoil sections. The resulting full-aircraft output is `v5-engine-cutaway-mk610-original-tail-blade-proposal`.

## Pane-family research and diagnostics

`pane_geometry.py`, `surface_candidates.py`, `build_nx_candidates.py`, `audit_nx_candidates.py` and `export_nx_candidates.py` form the six-surface candidate workflow. `study.py`, `scale.py` and `map_boundary.py` work on public reference images; supply the image directory outside the repository and provide generated local meshes when a script requests them. `probe_*.py` files record NX API and interface diagnostics; they are not part of the normal build.

`export_v5_full.py` creates occurrence-aware meshes and a `preview.py` scene. `render_v5_comparison.py` renders the two integrated roots with the same camera when the expected `build/v5-integrated-planar` and `build/v5-integrated-curved` outputs exist.

## Mk 610 public-topology cutaway

`parameters/engine_visual_mk610.json` separates published Mk 610 topology from proposed station coordinates and flow-path radii. The source facts used here are a 4039 mm core flange length, 7112 mm overall installation length, 7+7 compressor rotor rows, 16 double-outlet evaporator nozzles, one HP and one LP turbine stage, and public turbine blade/segment counts. Six LP stator rows are documented; the seven HP stator outlines are explicitly a visual proposal because the HP stator-row count was not found in the public material. The published 1212 mm maximum diameter is not used as the internal core shell diameter; the 455 mm shell radius is a `CAD_PROPOSAL` fitted inside the existing pod cutaway. The displayed local engine PRT is NX WCS, with X axial, Y lateral and Z vertical. Its 5900 mm display envelope leaves 100 mm at each end of the existing 6100 mm cutaway aperture; this is not a model of the full 7112 mm installation envelope.

`engine_detail_mk610.py` builds the 133-solid core display. The casing, compressor/turbine rotor and stator sectors, flameholder and two spool drums share the same 100° opening. Five inlet struts, six intermediate-case struts, five bearing rings, two gearbox boxes and a P3 anti-ice duct are explicit structure proposals. The combustor has two annular flame tubes and feed tubes; the diffuser has four stepped cone segments, ten hollow vanes and an LP shaft-break detector ring. Cooling holes/slots are actual cuts in one representative HP/LP turbine blade each and one HP stator blade, not a repeated full-row hole pattern. Material regions use NX display colors only.

`type28_nozzle_mk610.py` creates static Ground21 (21°), Supersonic0 (0°) and ReverseProposal (60° proposal) dual-nozzle PRTs. The ground state is integrated into the new root. Primary support rings and clamshell buckets use the engine X axis for their extrusion; the bucket audit records a 1050 mm X length for both bucket bodies. Its overall envelope uses the documented 2800×1550 mm dual-nozzle dimensions; petal count, center spacing, buckets, actuator geometry and reverse linkage angle remain proposals. These PRTs do not contain a motion simulation. The old generic 37-solid cutaway and earlier Mk 610 builds remain available as comparison versions.

```powershell
$source = Join-Path $PWD 'build/v5-color2-integrated-planar/assembly'
$out = Join-Path $PWD 'build/v5-engine-cutaway-mk610-next/assembly'
if (Test-Path (Split-Path $out)) { throw 'Choose a fresh directory' }
$root = Join-Path $out 'Concorde_V5_Planar_EngineCutaway_Mk610_NXWCS.prt'
$legacyRoot = Join-Path $out 'Concorde_V5_Planar_EngineCutaway_Mk610_LegacySource.prt'
& $nx -nx (Resolve-Path scripts/v5_windscreen/integrate_engine_cutaway_mk610.py).Path -args $source $out
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_engine_detail_mk610.py).Path `
    -args (Join-Path $out 'CM_L_EngineCoreMk610.prt') (Join-Path $out 'mk610-core-audit.json')
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_type28_nozzle_mk610.py).Path `
    -args $out (Join-Path $out 'mk610-type28-state-audit.json')
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_engine_cutaway_mk610.py).Path `
    -args $root (Join-Path $out 'mk610-cutaway-audit.json')
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_nx_wcs.py).Path `
    -args $root (Join-Path $out 'mk610-nxwcs-audit.json')
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_v5_full.py).Path `
    -args $legacyRoot planar mk610-v5-audit.json
```
