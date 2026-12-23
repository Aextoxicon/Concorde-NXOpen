# Concorde Cockpit · 最终交付版

[终版数据、照片配准与 NX 实测](../../docs/data-summary.md) · [来源索引](../../docs/sources.md)

最终版使用 `-Windscreen`，主装配 `Concorde_Cockpit.prt`，共 55 个 PRT、254 个实体实例。不带开关的镜像门版仅作对照。定版不代表已取得厂家尺寸。

默认打开 `assembly/Concorde_MirroredDoors.prt`（34 个 PRT），仅有镜像门和客舱舷窗。可选 `-Windscreen` 打开 `assembly/Concorde_Cockpit.prt`（55 个 PRT，组件前缀 `CG_`）。同一版本的文件应放在一起，不与旧版本混用。两者均独立于 V4.3。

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

### 默认：从右侧复制门数据到左侧

默认模式把右侧每个门的宽、高、Z、门槛位置和圆角作为唯一数据源，左侧对应门直接复用并镜像到另一侧：前门为 610×1219 mm、中门为 762×1219 mm、后门为 610×1219 mm。门槛位置和前后位置相同。此为用户指定的对称外观选择；Concorde 实机左侧乘客门与右侧服务门属于不同门型，复制模式不是量产构型证据。V4.3 默认外形仍不变。

`-PortFit` 保留左门高 1490 mm 的试版；`-OriginalPortPassengerDoors`（别名 `-OriginalDoorHeight`）保留最早的乘客门。两者与 `-Windscreen` 互斥。

### 按图估算的机鼻玻璃（可选）

参考 [G-BOAE](https://www.heritageconcorde.com/g-boae-212)、[G-BOAC](https://www.heritageconcorde.com/g-boac-204) 和 [BEA 三视图](https://bea.aero/fileadmin/documents/docspa/2000/f-sc000725a/pdf/appendix1p.pdf)。按鼻尖至前门的图上比例和现有机鼻坡度估算：外罩约 Z=5350–7950 mm，侧窗约 Z=7880–9090 mm。照片透视、探针基准和模型门位都有误差，不是量产站表。

抬头姿态下只表现外罩三对分格与每侧两扇驾驶舱窗，不把它们当作[罩内的双片主风挡](https://www.heritageconcorde.com/concorde-fuselage-windows)。`cockpit.py` 定义单侧 XZ 轮廓并镜像，在机身副本沿 Y 开孔，以同源外形裁出框和玻璃实体。玻璃和框沿 Y 的试设厚度为 8 和 16 mm，不是法向厚度。无活动机构或内部座舱。每个开口检查中心、各边框及邻近蒙皮的射线，全部新增实体沿用原间隙检查。

## 原生特征及编辑

轮廓沿用四直线、四相切圆弧和命名驱动尺寸。窗框、玻璃、门框和门板分别通过草图拉伸与原外形求交，再减去沿 X 内移的同源外形；不是等法向壁厚。玻璃厚度沿 X 为 6 mm，退入 1.5 mm；门板厚度沿 X 为 20 mm，退入 0.8 mm。左、右窗列分别复用一套零件定义，共 105 个窗框、105 个玻璃实例。装配位置来自布局表，不是跨零件实时关联。更改开口需要同步调整相应零件、窗位与验收值并重建。

## 在空目录复现

在仓库根目录运行以下命令。默认从源码生成 V4.3 和舷窗中间件，执行时间比单独运行舷窗试验长。已有输出目录不会覆盖。预览另需普通 Python 的 NumPy、Pillow 和 Windows Segoe UI。

```powershell
python experiments/cabin/test_layout.py
./experiments/cabin/run.ps1 -Mesh
python experiments/cabin/preview.py build/cabin-detail
```

可选驾驶舱版本（请选不存在的新目录）：

```powershell
./experiments/cabin/run.ps1 -Windscreen -Mesh -OutputDir ./build/cockpit-study
python experiments/cabin/preview.py build/cockpit-study
```

生成 `nose.png`，含侧面及斜前视角。默认版仍生成 `cabin.png`。

## 重开验证

默认版 234 个实体实例，驾驶舱版另有 10 组玻璃与窗框，共 254 个实体实例。用实际实例包围盒校核左右、中心、宽高，每个开口在中心、边框及外侧蒙皮分别检查射线。原有 12 件保留 66 对 NX 实体干涉检查，新增配对先以 0.05 mm 扩展余量筛去包围盒分离者，再对有重叠可能的配对做 NX 最小距离检查，阈值为 0.1 mm。间隙为建模选择，不能代表密封可靠性。`audit.json` 保存实际加载清单、实例坐标、间隙及配对统计。
