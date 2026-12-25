# V4.3 · Geometry contract / 几何验收

This page covers the **12-part base exterior**. For the 254-instance cockpit assembly, see [终版数据与验收 / Final model audit](data-summary.md) and [来源索引 / Sources](sources.md).

`CAD_PROPOSAL` · millimetres, degrees. This validation record describes the historical source frame: X lateral (left negative), Y up, Z nose to tail. New NXWCS wrapper roots map it to NX-native X nose-to-tail, Y lateral, Z up. The historical study used the BEA Concorde accident report, Appendix 1 three-view drawing, as a silhouette reference. Model sections are estimates, not factory ordinates. The drawing is not redistributed. The comparison preview was made from NX meshes; the older silhouette is shown for context only.

## Inputs / 输入

[Door and window evidence](cabin-openings.md) · [舱门与舷窗证据](cabin-openings.zh-CN.md). These are research notes, not validation thresholds or automatic inputs for the frozen exterior. A successful CAD fit does not authenticate the door layout.

`parameters/aircraft.json` holds the section tables. The profile laws, split stations, trim tools and assembly layout live in `src/`. No earlier version is executed. Changing tables alone does not guarantee valid geometry.

| Table | Columns, in order |
|---|---|
| stations | Z, nominal half-width, bottom Y, top Y, lobe factor |
| wing | half-span station, leading Z, trailing Z, mid Y, thickness, camber, twist in degrees |
| fin | Y, leading Z, trailing Z, thickness |
| pods / bores | Z, half-width, bottom Y, top Y, superellipse exponent |
| ducts | Z, offset from pod center, half-width, bottom Y, top Y, exponent |

The shell thickness is 1.4 mm. There are 57 body, 19 wing and 15 fin stations. The wing and fin use the same unhulled envelope for trimming. No external WAVE links or moving joints are implied.

## Regression / 回归

`tests/baseline.json` contains the accepted V4.3 per-part measurements, face types, feature types and contact pairs. `tests/rings.csv` is a frozen subset of earlier NX measurements at Z = 7800, 15400 and 47900 mm, including repeated samples from bidirectional checks. Neither is recomputed from the candidate during testing.

| Check | Acceptance |
|---|---|
| Native assembly | 6 top-level components, 2 branches of 4, 12 unique solid leaves, no missing references, expected files in output directory |
| Per-part comparison | Feature type list and face-type multiset match; corner and extent differences below 0.05 mm per component |
| Fuselage | One B-surface side, one offset wall, four planar end faces; two outer boundary rings at the ends only |
| Full pair check | 66 pairs; exact contact set of 19, 47 clear, zero clashes or unknowns |
| Skin | 2,168 historical ring samples and wing/fin seat samples less than 0.05 mm from the fuselage side |

Reference envelope: 61,660 mm length and 25,600 mm span. The NX check samples trimmed seat boundaries and a 42 × 42 UV grid filtered by containment. Tolerances are regression criteria, not manufacturing specifications. Matching the checks does not establish G2 continuity, wall thickness everywhere or full geometric identity.

复核对象是已保存的装配实例，不是输入控制点。装配引用错误、拓扑变化、接触关系变化、穿透或无法判定均应先排查，不能自动用新结果覆盖基线。若跨 NX 版本出现差异，先核对绑定、内核容差及面类型，再决定是否接受。
