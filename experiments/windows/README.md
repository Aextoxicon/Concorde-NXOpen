# 协和式客机舷窗实验 / Cabin window study

这是独立试件，不取代 V4.3。默认构建入口、参数和验收基线不变。只模拟蒙皮开口，未安装窗框、玻璃、密封或堵板，不是适航或加工数据。

## 资料依据

参阅[门窗证据表](../../docs/cabin-openings.zh-CN.md)。另据舱门专题，前客舱门和前服务门各有观察窗，不计入这里的 105 个客舱结构开口。早期资料英文的 21.5 in 换算为 546.1 mm，与法文近似值 550 mm 分开记录。

- [BAC / Sud-Aviation, Concorde Technical Specification for the Basic Version, July 1967](https://www.jellybooks.com/cloud_reader/excerpts/cUj2tDXjFNaa3oi2uL7S2PpL/bwells/streamer/xhtml/part1.xhtml)，Structure → Fuselage → Passenger Cabin Windows：结构开口高 180、宽 122 mm；左侧 53 个，另预留 1 个；右侧 52 个，另预留 2 个。预留位不打孔。该基本型规格不等于某架服役飞机的实际窗位图。
- [早期双语说明](https://www.cia.gov/readingroom/docs/CIA-RDP80-00247A004200400001-9.pdf#page=6)提及每侧 45 个、法文窗距 55 cm。其视野尺寸与结构开口不是同一口径。仅借用 550 mm 作为试排节距，不把 45 个或较大的视野数值用在本版。
- [Heritage Concorde：Fuselage Windows](https://www.heritageconcorde.com/concorde-fuselage-windows) 介绍前后客舱、厨房与洗手间堵板。下列位置是为了测试分组阵列的建模提案，不是实机门位或盲窗分布。

## 构建

在仓库根目录使用 PowerShell 7 和 NX 2606，安装及许可要求同主项目，另需能运行原生草图、镜像和阵列。每次使用新的输出目录。

```powershell
./experiments/windows/run.ps1 -Mesh
```

`base/` 从默认源码生成并验证。`assembly/Concorde_Windows.prt` 为独立新装配；`assembly/CW_Fuselage.prt` 是打开表达式编辑的零件。两侧翼、垂尾和短舱只来自本轮新建基线。移动时保留 `assembly/` 内全部 15 个 PRT。`windows.json` 是逐窗验收记录。`-Mesh` 另导出展示网格；预览可用装有 NumPy、Pillow 和 Segoe UI 的普通 Python 运行：

```powershell
python experiments/windows/preview.py build/windows-run
```

## 编辑与验收

两张 YZ 原生草图各含四段直线和四段圆弧，以重合、相切、水平、竖直、等半径及五个驱动尺寸约束。X 负侧单向切除到机身外，以 X=0 镜像母窗。每侧前后各一个变分阵列，避免复制不匹配的曲面剪裁边。未给新增窗口使用样条。基线机身曲面本身仍为原放样。

| NX 表达式 | 初值 | 说明 |
|---|---:|---|
| WindowWidth / WindowHeight | 122 / 180 mm | 投影在 YZ 平面的结构开口宽、高，不是玻璃净视野 |
| WindowRadius | 48 mm | 试设，必须小于短边一半 |
| WindowY | 580 mm | 试设，位于模型 Y=0 之上 |
| ForwardZ / AftZ | 16000 / 29200 mm | 两组首窗的模型 Z 坐标，非厂家站位 |
| WindowPitch | 550 mm | 同一组内中心距，试设 |
| LeftForwardCount / RightForwardCount | 21 / 21 | 前舱试排，含母窗 |
| LeftAftCount / RightAftCount | 32 / 31 | 后舱试排，含母窗 |

创建时强制两张草图均为 WellConstrained 且自由度为零。单窗先导试验中，重开后 NX 的 GetStatus 返回 NotEvaluated，不能将其解读为约束已通过；重开后的验收依据为实际特征更新及几何测量。检查程序在独立进程将宽、高、半径、窗距从 122/180/48/550 改为 132/192/50/545，再恢复，改动不保存。每种状态核对每孔的 8 个壁面、内外壁邻接、圆柱半径、窗口位置和中心射线，旁侧射线必须命中两层表面。沿 X 的射线距离并非蒙皮法向厚度。修改计数或首窗坐标需另行验证，固定回归只针对上述试排。

整机从磁盘另开，检查实例包围盒及所有零件对是否仍满足 V4.3 接触关系。不要将实验版替换进原 V4.3 目录或自动发布二进制文件。
