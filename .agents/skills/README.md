# Project Skills

These files are reusable agent guidance, not Python or NX runtime dependencies. The offline V4.3 build does not need an AI client, a browser, an MCP server or reference images. Load the smallest relevant Skill for a research or modelling task.

| Skill | Use it for | Related project material |
|---|---|---|
| [aviation-research](aviation-research/SKILL.md) | Source discovery, aircraft/variant identification, evidence class, citations and conflicts | [`docs/sources.md`](../../docs/sources.md), [`docs/data-summary.md`](../../docs/data-summary.md) |
| [browser-research](browser-research/SKILL.md) | Public web and image search through an active, isolated browser MCP | [`experiments/windscreen-research/README.md`](../../experiments/windscreen-research/README.md) |
| [image-metrology](image-metrology/SKILL.md) | Scale calibration, planar rectification, edge fitting, uncertainty and reflection tests | [`experiments/windscreen-research/`](../../experiments/windscreen-research/) |
| [nxopen-cad](nxopen-cad/SKILL.md) | NXOpen geometry, assembly, recovery and CAD validation | [`src/`](../../src/), [`tests/`](../../tests/) |

## Suggested hand-off

1. Use `aviation-research` to establish what a source actually shows and which aircraft variant it represents.
2. Use `browser-research` only when an active browser tool is available and the source needs inspection.
3. Use `image-metrology` to separate pixel measurements, perspective effects and geometric inference.
4. Use `nxopen-cad` to turn an approved proposal into an isolated CAD experiment and verify it independently.

Every estimate must keep its source, method, uncertainty and evidence class. A successful CAD build does not promote an image estimate to a factory dimension. Never commit personal browser profiles, cookies, credentials, licensed reference images, model binaries or logs.
