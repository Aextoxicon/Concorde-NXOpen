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

## Optional engine cutaway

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

## Pane-family research and diagnostics

`pane_geometry.py`, `surface_candidates.py`, `build_nx_candidates.py`, `audit_nx_candidates.py` and `export_nx_candidates.py` form the six-surface candidate workflow. `study.py`, `scale.py` and `map_boundary.py` work on public reference images; supply the image directory outside the repository and provide generated local meshes when a script requests them. `probe_*.py` files record NX API and interface diagnostics; they are not part of the normal build.

`export_v5_full.py` creates occurrence-aware meshes and a `preview.py` scene. `render_v5_comparison.py` renders the two integrated roots with the same camera when the expected `build/v5-integrated-planar` and `build/v5-integrated-curved` outputs exist.

## Engine cutaway study

`parameters/engine_visual.json` defines a `CAD_PROPOSAL` module layout in the NX WCS. `engine_detail.py` builds 37 separate solids: a lower support arc, compressor rotor/stator wheels, eight combustor cans, two turbine rotor/stator rows and an afterburner flameholder/spray bars. It is a visual arrangement, not a sourced Olympus 593 stage or dimensional model.

`integrate_engine_cutaway.py` takes a source-generated planar V5 `assembly/` folder and a fresh output `assembly/` directory. It opens only the left outboard cowling, places the engine core at X≈−5665, Y≈−1860, Z=39000, and leaves the other three engines closed. Then run `audit_engine_cutaway.py` and `audit_v5_full.py` in separate NX processes. The engine audit checks all 37 core solids against the cutaway cowling; `render_engine_cutaway.py` renders the full aircraft and close-up.

```powershell
$source = Join-Path $PWD 'build/v5-color2-integrated-planar/assembly'
$out = Join-Path $PWD 'build/v5-engine-cutaway-new/assembly'
if (Test-Path (Split-Path $out)) { throw 'Choose a fresh directory' }
& $nx -nx (Resolve-Path scripts/v5_windscreen/integrate_engine_cutaway.py).Path -args $source $out
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_engine_cutaway.py).Path `
    -args (Join-Path $out 'Concorde_V5_Planar_EngineCutaway.prt') engine-audit.json
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_v5_full.py).Path `
    -args (Join-Path $out 'Concorde_V5_Planar_EngineCutaway.prt') planar v5-audit.json
```
