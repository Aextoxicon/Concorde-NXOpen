# Concorde V4.3

- V4.3 is the final geometry. Preserve it unless explicitly asked to change it. Do not apply historical roadmap items in the bundled skill.
- Work from `src`, `parameters`, `tests` and `scripts`. Never depend on the local `V4` archive, user profiles, live MCP permissions or pre-existing CAD. Do not overwrite an existing output directory.
- Keep native CAD design intent. Prefer dimensions, constraints, analytical geometry, patterns and native features over computing a cloud of points. Existing splines are a frozen reproduction exception, not a default for new parts. Distinguish script regeneration from in-NX editability.
- Run the offline tests after code changes. For geometry changes, also build in a fresh directory and reopen in a second NX process. Do not weaken assertions or update the acceptance baseline merely to obtain a pass.
- Never add personal paths, credentials, Siemens libraries, licensed reference images, model binaries or build logs to source control. Leave commits, tags and pushes to the maintainer.
