# 截面和主曲面 · KB-04/05/06/07

`VERIFIED` NX 2606.6001，Python 批处理。以下片段假定已取得当前工作件 `part`，`N` 为 NXOpen，已导入 NXOpen.UF、NXOpen.Features，`uf=N.UF.UFSession.GetUFSession()`。先在空白副本试验。

## 周期样条

```python
def spline(part, xyz, periodic):
    points = []
    for row in xyz:
        q = N.UF.Curve.PtSlopeCrvatr()
        q.Point = list(map(float, row))
        q.SlopeType = N.UF.UFConstants.UF_CURVE_SLOPE_NONE
        q.CrvatrType = N.UF.UFConstants.UF_CURVE_CRVATR_NONE
        points.append(q)
    tag = uf.Curve.CreateSplineThruPts(3, int(periodic), len(points), points, None, 1)
    curve, = (c for c in part.Curves if c.Tag == tag)
    return curve
```

三次样条至少四个不同点。周期闭合不重复首点；多条开放曲线闭环则相邻端点复用同一坐标。清除重复点、非有限数、零长度边、乱序站位；检查方向、自交、起点与对应拐点。翼型上面前→后，下面后→前。有限尖端截面是提案，不是原厂尺寸。

## Through Curves

```python
builder = part.Features.CreateThroughCurvesBuilder(N.Features.ThroughCurves.Null)
try:
    builder.BodyPreference = builder.BodyPreferenceTypes.Solid
    sections = []
    for curves, start in ordered_profiles:
        sec = part.Sections.CreateSection(0.01, 0.0095, 0.5)
        sec.SetAllowedEntityTypes(N.Section.AllowTypes.OnlyCurves)
        rule = part.ScRuleFactory.CreateRuleBaseCurveDumb(curves)
        sec.AddToSection([rule], curves[0], None, None, N.Point3d(*map(float, start)), N.Section.Mode.Create, False)
        builder.SectionsList.Append(sec)
        sections.append(sec)
    builder.Alignment.SetSections(sections)
    feature = builder.CommitFeature()
finally:
    builder.Destroy()
body, = feature.GetBodies()
if not body.IsSolidBody:
    raise ValueError('Expected a solid')
```

`ordered_profiles` 每项是一个闭环曲线列表及其起点。示例公差来自毫米探索件，不是通用标准。先核对单体、轮廓极值和中间站位，再隐藏构造曲线。高密度截面不能替代正确参数化。短过渡与超长恒截面混放时易过冲，先局部分区、在恒截面两端合理布站，再比较统一母曲面。

## 连续外壳与裁切

- 只要一张外壁：同一母曲面放样后抽壳；检查真实外壁面数、所有边界位置和内部端盖。仅隐藏边线、布尔合并四个独立壳体都不能保证单外壁。
- 如果仍需分件，先建立同源的完整母形，再在同一站位切开；共用端截面只能保证边界位置有机会一致，不能保证切向一致。
- `CreateShellBuilder(N.Features.Feature.Null)` → `Tolerance=0.01`、`Body=body`、`DefaultThickness.RightHandSide='1.4'` → `CommitFeature()`，在 finally 中 Destroy。1.4 仅为案例数值。检查内壁、薄区、自交、尖端和体积。
- 翼根等接口从同一几何函数重建未抽壳的母体作为工具，`part.Features.CreateSubtractFeature(target, False, [tool], False, False)`。确认目标只剩预期实体、切除特征存在，再按宿主面采样。不要把返回元组中的单个布尔值当作成功判据。此方案没有自动跨件关联，母形变化需重建依赖件。
- `PROPOSAL` 整流过渡：先做单侧小样，沿纵向改变宽度，比较边界法向和曲率；未经实测不要宣称 Bridge、Face Blend 或 G2 已支持。
