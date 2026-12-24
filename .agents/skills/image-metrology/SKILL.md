---
name: image-metrology
description: "Measure aircraft geometry from photographs or raster drawings. Calibrate scale and planar perspective, fit visible edges, quantify uncertainty and distinguish silhouette, frame geometry, reflection and actual surface curvature."
---

# Image metrology for aircraft reconstruction

## Decide what the image can constrain

Record image dimensions, source and original resolution, aircraft/configuration, pose, camera/view angle, lens or scan distortion, visible datums and occlusions. Classify the image as dimensioned drawing, calibrated orthographic view, near-orthographic photo, perspective photo or unknown. Do not treat a search thumbnail as a calibrated image.

For every output distinguish:

- source-pixel observation;
- calibrated 2D measurement;
- 3D inference;
- CAD proposal.

## Scale and projective calibration

For a known segment of `L_mm` spanning `p_px`, its local scale is `s = L_mm / p_px`. Apply it only to features in the same plane and under orthographic/equal-scale projection, or after rectifying that plane.

- A photograph of an entire aircraft generally has depth-dependent scale. One ruler from a distant fuselage edge cannot recover a near nose feature's size.
- A homography from four known coplanar correspondences rectifies a planar surface. It does not recover depth, undo lens distortion, or make a curved pane planar.
- Keep a fifth or otherwise held-out feature for validation. Do not count the same fitted corner as independent validation.
- For oblique 3D lengths, combine calibrated projections from at least two views with matched landmarks and camera geometry. The visible 2D segment alone is a projected length.
- An unknown dimension can be estimated from a confirmed standard part only if the standard, edge, plane and perspective are documented.

## Edge and curve fitting

1. Mark physical boundaries, not only color transitions. Distinguish clear aperture, glass edge, seal, pressure boundary, clamp frame, wiper and occluding nose lip.
2. Fit a straight edge and a piecewise-line or smooth-curve alternative to the same point set. Report residual type, RMS, point count, excluded regions, edge threshold and sensitivity to reasonable threshold changes.
3. Do not interpret a polyline kink in a 2D outline as a bend in the glass surface. It is a boundary-direction change unless 3D surface evidence says otherwise.
4. Surface curvature needs depth-sensitive evidence: a calibrated side/oblique image, glass edge cross-section, known-target reflection with camera and target geometry, photogrammetry, scan or engineering section.
5. Reflection-line appearance is sensitive to target, camera, view direction, pane orientation and glass stack. A nearly straight reflection alone cannot rule out shallow curvature.
6. Avoid reporting a curvature radius from a single perspective photo unless the surface model and calibration make it identifiable.

## Uncertainty and evidence

- State point uncertainty in pixels and propagate it through any scale or homography. Include calibration uncertainty and lens distortion where known.
- Repeat threshold/point selections; give the observed range, not false sub-pixel precision.
- Prefer dimensionless ratios for unscaled oblique photos. Label them as projected ratios and retain uncertainty.
- Use an independent view or held-out landmarks to test the fit.
- If the data cannot distinguish planar from shallow-curved, keep both as hypotheses. Do not choose a surface radius merely because a CAD feature needs a value.
- Preserve project evidence classes: `FACT`, `INFERENCE`, `CAD_PROPOSAL`, `UNKNOWN`. A successful fit does not promote a proposal to a factory dimension.

## Concorde examples

The current [windscreen study](../../../experiments/windscreen-research/README.md) is a useful boundary case:

- Two views of one detached main-windscreen assembly show a projected lower-edge kink. The threshold-220 polyline fit reduces vertical RMS from about 7.6–7.9 px to 0.40–0.43 px. The photographed turn is about 13.1–13.4 degrees; it is not a surface curvature angle.
- The kink lies about 42.2–43.9% along the projected chord and 5.45–5.85% off it across tested thresholds. These are unscaled outline ratios, not installed dimensions or pane sag.
- Aviation Paris identifies the detached pane as the right main windshield and its plaque reads Triplex P/N 66.915.018.00; the Bonhams catalogue lists that P/N at 124 cm wide. If, and only if, that width is the photographed lower outer chord E–C, the kink is conditionally about 523–544 mm along the chord and 68–73 mm off it. This direct transverse interpretation conflicts with the F-BTSD image ratio and current V4.3 section width; edge datum, frame inclusion, exact serial identity and camera rectification remain unresolved. Keep it as a scenario, not a calibrated installation dimension.
- The public Triplex Wright paper (1975 proceedings) separates front windshields from visors; its “two curved, four flat” statement refers to visor panes. Figures 16–17 are edge/build-up sections and do not identify a global radius for the main windshield.
- Single-scale transfer from one sloping edge in an orthographic V5.0 mock-up returns errors up to about 40% for other edges. This is a controlled model experiment demonstrating projected-length loss, not a Concorde measurement.
- A four-point homography between two views reduced a held-out kink-location discrepancy in one extraction from 27.6 to 3.1 px. Because the held-out point shares fitted edges and the two frames differ, this demonstrates image registration, not absolute calibration or curvature recovery.
- V5.0 planar and V5.1 shallow-curved panes are CAD candidates. The latter's roughly 5.32 mm local projected sag is a model readback only, not a factory value.

Reproduce the research with `experiments/windscreen-research/study.py` and `scale.py`. Keep source photos local unless redistribution permission is documented; commit the method, numerical result and source links rather than the images.
