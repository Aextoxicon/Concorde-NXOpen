# 独立客舱外形实验 / Cabin detail study

这是基于可选舷窗试件的静态装配，非 V4.3 默认模型。整机打开 `Concorde_Cabin.prt`；窗列为 `CC_LWindows.prt`、`CC_RWindows.prt`，门为 `CC_Doors.prt`。所有 34 个 PRT 应同目录保存。打开机身零件只能看到孔，窗框、玻璃和门是装配组件。

## 方案与证据

- [BAC / Sud-Aviation 1967 基本型规格](https://www.jellybooks.com/cloud_reader/excerpts/cUj2tDXjFNaa3oi2uL7S2PpL/bwells/streamer/xhtml/part1.xhtml) 的 Passenger Cabin Windows 和 Doors And Emergency Exits (Clear Opening) 是开口参考，不等于某一架量产机的实测尺寸。原窗位取自[舷窗试验](../windows/README.md)。未将玻璃视野、结构开口和安装孔混为同一尺寸。
- [Heritage Concorde 机身结构](https://www.heritageconcorde.com/airframe-structure)和[应急撤离设备](https://www.heritageconcorde.com/emergency-evacuation-and-equipment)用作位置和功能背景。[舷窗结构](https://www.heritageconcorde.com/concorde-fuselage-windows)描述了多层面板，本模型每窗仅用一件半透明实体简化表示，没有复原隔热、声学和承压层。

| 位置 | 左侧参考净开口 宽×高 mm | 右侧参考净开口 宽×高 mm | 试排 Z mm |
|---|---:|---:|---:|
| 前部 | 客舱门 762×1676 | 服务门 610×1219 | 14900 |
| 中部 | 客舱门 762×1676 | 服务门 762×1219 | 28100 |
| 后部 | 后服务门（试用 610×1219） | 后服务门（试用 610×1219） | 47100 |

依据[舱门专题](https://www.heritageconcorde.com/concorde-fuselage-doors)，两扇后门也用于疏散。代码中的 `PortExit` / `StbdExit` 仅为试件名称，不能证明 I 型认证。左 1 门有独立的机场接驳距离数据，右中门宽存在构型差异，见[门窗证据表](../../docs/cabin-openings.zh-CN.md)。

上述门型映射为外观提案。坐标、门槛 Y = −105 mm、净口 R112、额外边框、嵌入深度及装配间隙均是试设值，不是厂家型值。尺寸应用于 YZ 投影而非曲面弧长；前中门上缘接近机背，需进一步校准。未建门锁、铰链、密封、运动配合及增压结构。

### 可选左舷外形对照（PortFit）

`./experiments/cabin/run.ps1 -PortFit -Mesh -OutputDir ./build/port-fit` 另建 `assembly/Concorde_PortFit.prt` 和 `CP_` 前缀零件，可与原装配区分。不传 `-PortFit` 时保留上表旧试排。

此对照仅改变左前、左中门的侧视投影高：1676 → 1490 mm。门槛 Y = −105、宽度 762、半径 112、Z 站位均保留，安装孔、门框和门板的上沿一起下降 186 mm。右侧三门、左后出口及 105 个窗位不变。`PortRise`、`PortSill` 是相关 PRT 内的命名表达式；跨零件同步靠生成器，不是装配关联。

1490 mm 是为减少门顶包覆机背而选的外形试验值，不是原厂净高。并未将技术规格的净开口高度解释为曲面弧长。需要复现 1676 mm 竖直净开口时请用未带该选项的版本。前后位置还没有按具体飞机的原厂站位表复原。

## 原生特征及编辑

轮廓沿用四直线、四相切圆弧和命名驱动尺寸。窗框、玻璃、门框和门板分别通过草图拉伸与原外形求交，再减去沿 X 内移的同源外形；不是等法向壁厚。玻璃厚度沿 X 为 6 mm，退入 1.5 mm；门板厚度沿 X 为 20 mm，退入 0.8 mm。左、右窗列分别复用一套零件定义，共 105 个窗框、105 个玻璃实例。装配位置来自布局表，不是跨零件实时关联。更改开口需要同步调整相应零件、窗位与验收值并重建。

## 在空目录复现

在仓库根目录运行以下命令。默认从源码生成 V4.3 和舷窗中间件，执行时间比单独运行舷窗试验长。已有输出目录不会覆盖。预览另需普通 Python 的 NumPy、Pillow 和 Windows Segoe UI。

```powershell
python experiments/cabin/test_layout.py
./experiments/cabin/run.ps1 -Mesh
python experiments/cabin/preview.py build/cabin-detail
```

也可将 `cabin.py` 的第一个参数设为已经过验证的舷窗装配目录，第二个参数为独立的新装配目录，分进程依次执行 `L`、`R`、`rows`、`shell`、`doors`、`assembly`。再执行 `inspect_cabin.py`，参数为新装配目录及可选 `mesh`。本轮实测使用此分阶段方式。

## 重开验证

独立加载 234 个叶实体实例。用实际实例包围盒校核左右、中心、宽高，每个开口在中心、边框及外侧蒙皮分别检查射线。原有 12 件保留 66 对 NX 实体干涉检查，新增配对先以 0.05 mm 扩展余量筛去包围盒分离者，再对有重叠可能的配对做 NX 最小距离检查，阈值为 0.1 mm。间隙为建模选择，不能代表密封可靠性。`audit.json` 保存实际加载清单、实例坐标、间隙及配对统计。
