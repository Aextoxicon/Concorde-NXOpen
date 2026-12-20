# 坐标、装配与交换 · KB-03/08

`VERIFIED` NX 2606.6001。每个项目先明确单位、轴向、原点、角度顺序、左右手性和局部/装配坐标，不把 Concorde 的轴约定硬套给其他项目。

1. 静态项目优先共用一个绝对模型坐标系，按绝对位置在各零件建模。装配用单位旋转矩阵、零平移。运动零件另定义枢轴和配合，静态摆放不等于运动约束。
2. 独立零件先保存，再加入装配。多个文件直接导入同一工作件可能只得到多实体 Part。NX 的装配和零件同为 PRT，看 `RootComponent.GetChildren()` 和实际加载状态。

```python
m = N.Matrix3x3()
m.Xx = m.Yy = m.Zz = 1.0
c, st = assembly.ComponentAssembly.AddComponent(str(component_file), 'Entire Part', name, N.Point3d(0., 0., 0.), m, -1)
try:
    if not c or st.NumberUnloadedParts:
        raise RuntimeError('Unloaded component')
finally:
    st.Dispose()
```

3. `MoveComponent(component, translation, rotation)` 传装配坐标下的增量，矩阵按列约定；先读 `GetPosition()`，不要重复累加。验证正交、行列式 +1，纯旋转不等于镜像。需要异手件时反射几何，保持闭合方向和上下表面关系。用实际翼尖/前后缘、质心、包围盒检验，不能只看矩阵写入成功。
4. `Prototype` 是零件定义，`occurrence = component.FindOccurrence(prototype_body)` 才是装配实例。完整加载后检测每个实例；同名件与重复实例用层级路径区分，不按名称覆盖。用 `uf.ModlGeneral.AskBoundingBoxExact(occurrence.Tag, 0)`，确认工作坐标方向；必要时独立比较世界坐标顶点。
5. 发布时让主装配、子装配、叶零件在同一目录并用唯一文件名。`part_file_reader.exe` 核查 `basic,children,partRefs`，再从交付目录独立重开，比较实际解析路径，避免误用同名旧件。

## 格式交换

本机已实测 `ugnx_cad2prt.exe -i input.x_t -o new.prt -u mm -t ps`。`ug_assy_build.exe` 实测接受原生 PRT 清单，直接传 x_t 清单失败；无变换时组件可能全部重叠。先检查清单路径和拼写。`ug_ps_convert` 不是本案例的 x_t → PRT 工具。STEP 翻译器的本机能力需另测。Parasolid 只按几何交换验收，不能假定原生特征、方程、装配位姿随之保留。
