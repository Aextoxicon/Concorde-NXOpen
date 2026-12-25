# Concorde V4.3 · Build a Concorde exterior in Siemens NX

[中文说明](README.zh-CN.md) · [Validation and data](docs/validation.md)

[Final model data and audit](docs/data-summary.md) · [Full source register](docs/sources.md)

**Final cabin configuration:** [Concorde Cockpit](experiments/cabin/README.md) with mirrored doors, raised visor and cockpit side windows. Run `./experiments/cabin/run.ps1 -Windscreen -Mesh -OutputDir ./build/cockpit-final` in a fresh output location. `assembly/Concorde_Cockpit.prt` keeps the historical source frame; for NX-native Z-up, open [Concorde_Cockpit_NXWCS.prt](build/cabin-nxwcs-source/assembly/Concorde_Cockpit_NXWCS.prt). All 55 source PRTs remain unchanged. The V4.3 exterior below remains the base model.

Separate research variants: [V5 planar and 5 mm shallow-curved full-aircraft exterior candidates](experiments/nose5/README.md). They live under `build/v5-integrated-*` and do not replace V4.3; the cockpit Deck is a solid exterior mock-up, not a pressure shell.

## What does this repository do?

It turns [numeric cross-sections](parameters/aircraft.json) into a static Concorde exterior assembly using **Siemens NXOpen Python journals**. One NX process builds the parts and assemblies. A second process reopens the files and checks references, dimensions, wing and fin root fit, and solid interference.

**Source only. No prebuilt PRT files are distributed.** V4.3 is the final geometry. The repository contains the generator, regression fixtures, [project Skills](.agents/skills/README.md) and documentation. You generate 12 solid parts, two nacelle subassemblies and one main assembly locally. No seed model, open NX window, AI client, browser or MCP server is required.

## Prerequisites

| Task | What you need |
|---|---|
| Build and verify CAD | Windows, PowerShell 7 and a licensed installation of Siemens NX. Tested on **Designcenter NX 2606.6001**. Other versions are unverified. |
| Run the journals | `NXBIN\run_journal.exe` and the NX Python environment with `NXOpen`, `NXOpen.Features` and `NXOpen.UF`. You do not need to install NXOpen in your system Python with pip. |
| Write the output | A writable new or empty directory. Existing builds are never cleared. |
| Run offline tests only | Standard Python 3.10+ with no third-party packages. No NX required; these tests do not generate CAD. |

### Which NX modules are used?

The following **license feature names** come from the installed NX 2606 Python API documentation. Check them against your license bundle. They are not four separate purchase recommendations or a certified minimum license list for every NX release.

| NX capability | Feature identifier | Where the generator uses it |
|---|---|---|
| Gateway | `gateway` | Sections and curve selection rules (`CreateSection`, `CreateRuleBaseCurveDumb`) |
| Solids Modeling | `solid_modeling` | Through Curves lofts, Boolean subtraction and trimming against the fuselage |
| Features Modeling | `features_modeling` | Hollow fuselage. `CreateShellBuilder` lists both `features_modeling` and `solid_modeling`. |
| Assemblies | `assemblies` | `AddComponent` for each nacelle and the top-level assembly |

Verification uses **NX Open / UF** for bounds, face types and distances, and **Simple Interference** for solid pairs. The tested bindings list no additional license for those checks. NX must still be able to start and load the assembly. No CAM machining, CAE simulation or advanced rendering module is invoked by the build.

> Compatibility: the frozen generator uses `CreateThroughCurvesBuilder`. It was deprecated in NX 2412 but still works in 2606.6001. If a later release removes it, migrate to `FreeformSurfaceCollection.CreateThroughCurvesBuilder1` and rerun the geometry checks.

## Build and verify

Open PowerShell in the repository root. If `UGII_BASE_DIR` is set, confirm that the runner exists and run the [build script](scripts/build.ps1):

```powershell
Test-Path "$env:UGII_BASE_DIR\NXBIN\run_journal.exe"   # True
./scripts/build.ps1
```

If the check returns `False`, pass the installation directory **containing** `NXBIN` as `-NxRoot`. Replace the example path below. The default output is `build/`; use a fresh directory for each repeat run. `-Package` creates a local ZIP only after verification, without uploading it.

```powershell
./scripts/build.ps1 -NxRoot 'D:\path\to\NX' -OutputDir ./build-second -Package
```

| Default output | How to use it |
|---|---|
| `build/Concorde_V4_3.prt` | Open the complete aircraft in NX. Move all 15 PRT files together. |
| `build/C43_Fuselage.prt` | Inspect the loft and shell features on their own. |
| `build/verification.json` | Written after checks pass. Expect 66 pairs: 19 contacts, 47 clear, no volumetric clashes. |

PRT files without a report are not a verified build. Keep the failed output, check the first terminal error and NX log, and retry in a new directory after resolving the cause.

## Model gallery

These are shaded renders of meshes exported from the reopened V4.3 assembly, not NX interface screenshots. Colors distinguish components. The last image includes V4.2 for comparison. Click an image for full resolution.

### 01–02 · Upper and underside views

The upper view shows the curved delta wing and swept fin. The underside reveals both paired engine nacelles. Overall length: **61,660 mm**. Span: **25,600 mm**.

[![Upper and underside views of the complete Concorde assembly](assets/airframe.png)](assets/airframe.png)

### 03–05 · Twin intake, exhausts and component boundaries

The left nacelle contains one twin-duct intake, one cowling and two separate nozzles. Each nozzle starts with half the cowling profile and gradually rounds out. This is an exterior study, not a working engine flow path.

[![Left intake openings, nozzle transitions and the four-part nacelle](assets/nacelle.png)](assets/nacelle.png)

### 06–08 · Nose, wing root, fin and front view

Follow the nose profile into the wing root, inspect the fin seat on the tail cone, and compare wing and nacelle heights head-on. The wings and fin remain separate parts; their boundaries are not transverse fuselage seams.

[![Nose and wing root, fin seat on the tail cone, and front elevation](assets/details.png)](assets/details.png)

### From four sections to a single fuselage shell

V4.3 lofts 57 closed profiles and shells the result to 1.4 mm. The outer sidewall is a single surface. The three transverse part boundaries were removed from the geometry, not hidden in the display.

[![Four-part V4.2 fuselage compared with the continuous V4.3 sidewall](assets/overview.png)](assets/overview.png)

## Tests without NX

```powershell
python -m unittest discover -s tests -v
```

These tests check profile inputs, contour endpoints, symmetry and reference integrity. They do not replace NX verification. The optional skill mentions the historical DesignCenter workspace; those files are not build inputs.

## About the project and sources

This is an experimental CAD project based on publicly available information online.

- **Overall shape:** BEA, [Appendix 1: Three-angle view of Concorde (PDF)](https://bea.aero/fileadmin/documents/docspa/2000/f-sc000725a/pdf/appendix1p.pdf), published separately from the [F-BTSC final report (PDF)](https://bea.aero/fileadmin/uploads/tx_elydbrapports/f-sc000725a.pdf).
- **Dimensions and structure:** Heritage Concorde, [Airframe Dimensions](https://www.heritageconcorde.com/airframe-dimensions) and [Airframe Structure](https://www.heritageconcorde.com/airframe-structure).
- **Nose profile:** Heritage Concorde, [Concorde Nose and Visor Design and Manufacture](https://www.heritageconcorde.com/nose-and-visor-design-and-manufacture).
- **Doors, windows and windshield:** [Evidence and unresolved dimensions](docs/cabin-openings.md) · [中文](docs/cabin-openings.zh-CN.md). The airport guide gives a 12.65 m nose-to-door distance for the first left door; the 1967 basic specification separately gives FR13–15 and FR38–40 for the port passenger doors. Neither is a direct production NX coordinate. The [cabin experiment](experiments/cabin/README.md) defaults to mirrored doors without cockpit glazing. Use `-Windscreen` for the photo-based raised visor and cockpit side windows. Neither option alters V4.3.
