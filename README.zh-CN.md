# Concorde V4.3 · 用 NXOpen 从零生成协和式客机

[English](README.md) · [参数与验证方法](docs/validation.md)

[终版数据摘要与验收](docs/data-summary.md) · [完整来源索引](docs/sources.md)

**最终交付构型：[Concorde Cockpit 驾驶舱版](experiments/cabin/README.md)**，包含镜像舱门、升起的透明罩和驾驶舱侧窗。用 `./experiments/cabin/run.ps1 -Windscreen -Mesh -OutputDir ./build/cockpit-final` 在新目录复现。原根装配 `assembly/Concorde_Cockpit.prt` 保留历史坐标系；按 NX 原生 Z-up 打开时用 [Concorde_Cockpit_NXWCS.prt](build/cabin-nxwcs-source/assembly/Concorde_Cockpit_NXWCS.prt)，55 个 PRT 子件保持不变。

独立研究构型：[V5 主风挡平面 / 5 mm 浅曲整机外观候选](experiments/nose5/README.md)。它们保留在 `build/v5-integrated-*`，不替换 V4.3；驾驶舱 Deck 是实心外观试件，不是压力壳体。

## 这个仓库做什么？

用 **Siemens NXOpen Python Journal** 把[截面参数](parameters/aircraft.json)变成可在 NX 中打开的协和式客机静态外形装配。第一个 NX 进程构建零件和装配；第二个进程从磁盘重开，检查零件引用、几何尺寸、翼根贴合和整机干涉。

**这是源码仓库，不提供成品 PRT 下载。** V4.3 是最终外形。仓库包含生成脚本、测试基准、[项目 Skills](.agents/skills/README.md) 和文档。使用者可在本机生成 12 个实体零件、2 个短舱子装配和 1 个主装配。无需旧模型、交互式 NX 窗口、AI 客户端、浏览器或 MCP 服务。

## 运行前提

| 用途 | 需要准备 |
|---|---|
| 生成并验证 CAD | Windows、PowerShell 7、可用的 Siemens NX 安装和许可。本机验证版本为 **Designcenter NX 2606.6001**，其他版本未测试。 |
| 运行 Python Journal | NX 安装目录下有 `NXBIN\run_journal.exe`，NX 自带的 Python 环境可导入 `NXOpen`、`NXOpen.Features`、`NXOpen.UF`。无需在系统 Python 中用 pip 安装 NXOpen。 |
| 生成文件 | 仓库根目录就绪，另有一个可写的空目录或新路径。已有输出不会被清空。 |
| 仅运行离线测试 | 普通 Python 3.10+，只使用标准库；不需要 NX。离线测试不会生成模型。 |

### 需要哪些 NX 模块？

以下名称来自本机 NX 2606 Python 接口的许可说明，供核对现有许可包。**它们是功能标识，不代表必须另购四个产品**，也不是所有 NX 版本的最小许可清单。

| NX 功能 | 许可标识 | 本项目用在哪里 |
|---|---|---|
| Gateway 基础环境 | `gateway` | 创建截面、按曲线建立选择规则（`CreateSection`、`CreateRuleBaseCurveDumb`） |
| 实体建模 | `solid_modeling` | 通过曲线组放样、布尔减法、翼根与机身配合裁切 |
| 特征建模 | `features_modeling` | 机身抽壳；`CreateShellBuilder` 的说明同时列出 `features_modeling` 和 `solid_modeling` |
| 装配 | `assemblies` | `AddComponent` 插入零件、建立左右短舱及整机装配 |

脚本还使用 **NX Open / UF** 查询包围盒、面类型和距离，使用 **Simple Interference** 检查实体干涉。实测版本的这些检查方法未列额外许可要求，但仍需能启动 NX 并加载装配。脚本不调用 CAM 加工、CAE 仿真或高级渲染模块。

> 兼容性：本版沿用 `CreateThroughCurvesBuilder`。NX 文档自 2412 起标记该接口为弃用，2606.6001 仍可运行。若新版移除它，需迁移到 `FreeformSurfaceCollection.CreateThroughCurvesBuilder1` 并重新验证。

## 一键生成

在仓库根目录打开 PowerShell。若已设置 `UGII_BASE_DIR`，先确认启动器存在，再执行[构建脚本](scripts/build.ps1)：

```powershell
Test-Path "$env:UGII_BASE_DIR\NXBIN\run_journal.exe"   # True
./scripts/build.ps1
```

若返回 `False`，用 `-NxRoot` 指向包含 `NXBIN` 的安装目录，不是 `NXBIN` 本身。下面的路径请换成本机路径。默认输出到 `build/`；重复运行请指定新的空目录。`-Package` 仅在验证成功后在本机打包，不会上传：

```powershell
./scripts/build.ps1 -NxRoot 'D:\path\to\NX' -OutputDir ./build-second -Package
```

| 默认输出 | 用途 |
|---|---|
| `build/Concorde_V4_3.prt` | 在 NX 中打开整机。移动时将 15 个 PRT 放在一起。 |
| `build/C43_Fuselage.prt` | 单独查看机身的放样和抽壳特征。 |
| `build/verification.json` | 验证通过后写入。基准为 66 对检查、19 对接触、47 对分离、0 对穿透。 |

如果只有 PRT 而没有报告，不能视为验证通过。保留失败现场，检查终端首条错误与 NX 日志，修正后改用空目录再试。

## 模型图集

以下图片由 V4.3 装配在 NX 中重开后导出的网格渲染，不是 NX 界面截图。颜色用于区分零件；最后一图包含 V4.2 历史对照。点击图片可放大。

### 01–02　整机上方与腹面

上方看三角翼前缘和垂尾；腹面看左右两组短舱与机翼的位置。机长 **61,660 mm**，翼展 **25,600 mm**。

[![整机斜上视图及腹面视图](assets/airframe.png)](assets/airframe.png)

### 03–05　进气口、双喷口与短舱分件

以左侧为例：一个双通道进气段、一个主舱和两个独立喷口。观察主舱尾截面如何分成两半并逐渐收圆。这里展示外形，不是发动机内部流道。

[![进气口、双喷口及左侧短舱全貌](assets/nacelle.png)](assets/nacelle.png)

### 06–08　机鼻、翼根、垂尾和正视图

近看机鼻到翼根的外形，再看垂尾与尾锥的贴合。正视图用于比较两翼与短舱的相对高度。翼身和垂尾仍是独立零件，其交线并非机身横向接缝。

[![机鼻和翼根、尾锥和垂尾、整机正视图](assets/details.png)](assets/details.png)

### 从四段机身到一体式外壁

V4.3 用 57 个闭合截面一次放样，再按 1.4 mm 抽壳。机身侧外壁是一张曲面，原来的三道横向分件线已消除，而非仅在显示中关闭边线。

[![V4.2 四段机身与 V4.3 连续侧外壁对比](assets/overview.png)](assets/overview.png)

## 不安装 NX 时

用 Python 3.10+ 执行 `python -m unittest discover -s tests -v`，无需第三方依赖。离线测试核对输入和轮廓，不能代替 NX 实体检查。项目内 `.agents/skills/nxopen-cad` 仅供兼容的 AI 工具按需读取，历史案例中引用的本机工作区不是构建依赖。

## 项目说明与资料来源

本项目仅为 CAD 建模实验，参考资料来自互联网上的公开信息。

- **整机外形**：法国航空事故调查局（BEA）[附录 1：协和式客机三视图（PDF）](https://bea.aero/fileadmin/documents/docspa/2000/f-sc000725a/pdf/appendix1p.pdf)，与 [F-BTSC 最终调查报告正文（PDF）](https://bea.aero/fileadmin/uploads/tx_elydbrapports/f-sc000725a.pdf) 分开发布。
- **机体尺寸与结构**：Heritage Concorde 的[机体尺寸表](https://www.heritageconcorde.com/airframe-dimensions)和[机体结构说明](https://www.heritageconcorde.com/airframe-structure)。
- **机鼻轮廓**：Heritage Concorde 的[机鼻与遮罩设计及制造](https://www.heritageconcorde.com/nose-and-visor-design-and-manufacture)。
- **舱门、舷窗与挡风玻璃**：[资料核查与未决尺寸](docs/cabin-openings.zh-CN.md) · [English](docs/cabin-openings.md)。机场资料列明左 1 门轴线距机鼻 12.65 m；1967 基本型规格另给出左侧两扇乘客门的框号带 FR13–15 与 FR38–40。两者都不是直接适用于量产机的 NX 毫米坐标。独立[客舱细化实验](experiments/cabin/README.md)默认恢复镜像门、不加驾驶舱玻璃。`-Windscreen` 另建按图估算的升起式透明罩与驾驶舱侧窗。两种构型都不改变 V4.3。
