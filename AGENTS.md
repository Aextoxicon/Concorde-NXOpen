# Concorde V4.3

- V4.3 is the final geometry. Preserve it unless explicitly asked to change it. Do not apply historical roadmap items in the bundled skill.
- Work from `src`, `parameters`, `tests` and `scripts`. Never depend on the local `V4` archive, user profiles, live MCP permissions or pre-existing CAD. Do not overwrite an existing output directory.
- Keep native CAD design intent. Prefer dimensions, constraints, analytical geometry, patterns and native features over computing a cloud of points. Existing splines are a frozen reproduction exception, not a default for new parts. Distinguish script regeneration from in-NX editability.
- Run the offline tests after code changes. For geometry changes, also build in a fresh directory and reopen in a second NX process. Do not weaken assertions or update the acceptance baseline merely to obtain a pass.
- Never add personal paths, credentials, Siemens libraries, licensed reference images, model binaries or build logs to source control. Leave commits, tags and pushes to the maintainer.

## Coordinate convention

- Use NX absolute WCS for new Concorde geometry: X runs from nose to tail (nose at smaller X), Y is lateral (port negative, starboard positive), and Z is up. Units are millimetres.
- Existing V4/V5 source PRTs use the historical project frame X lateral, Y up, Z nose-to-tail. Preserve those source parts and reorient them with a root assembly mapping old Z→NX X, old X→NX Y, old Y→NX Z. Do not relabel the legacy frame as NX-native.
- Keep part geometry, assembly placement, measurements, ray checks and rendered views in the same stated WCS. New components added to a reoriented root must be modelled directly in NX WCS or transformed explicitly.

## Project Skills

- Load the smallest relevant Skill from `.agents/skills/README.md` for source research, browser/image research, image metrology or NXOpen work.
- Browser/MCP setup is optional research infrastructure. The reproducible V4.3 build must not depend on it, a user profile, or a pre-existing CAD file.
- Keep browser profiles, downloads, cache and screenshots outside this repository. Never assume that a browser MCP is active; use only the current tool namespace and verify the profile is isolated before searching.
- Record source identity, variant, method and uncertainty. Do not infer surface curvature from a 2D boundary kink.
