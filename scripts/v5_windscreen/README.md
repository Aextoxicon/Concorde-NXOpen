# V5 windscreen scripts

This folder is the source location for the V5 fixed-windscreen research, NX candidate builder, full-aircraft integration, audits and comparison renderer. Narrative and evidence remain in [the nose study](../../experiments/nose5/README.md) and [the research log](../../experiments/windscreen-research/README.md). Generated PRTs, STL meshes, screenshots and logs belong under an ignored `build/` directory.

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

## Pane-family research and diagnostics

`pane_geometry.py`, `surface_candidates.py`, `build_nx_candidates.py`, `audit_nx_candidates.py` and `export_nx_candidates.py` form the six-surface candidate workflow. `study.py`, `scale.py` and `map_boundary.py` work on public reference images; supply the image directory outside the repository and provide generated local meshes when a script requests them. `probe_*.py` files record NX API and interface diagnostics; they are not part of the normal build.

`export_v5_full.py` creates occurrence-aware meshes and a `preview.py` scene. `render_v5_comparison.py` renders the two integrated roots with the same camera when the expected `build/v5-integrated-planar` and `build/v5-integrated-curved` outputs exist.
