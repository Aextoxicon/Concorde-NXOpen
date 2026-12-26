# Concorde Cockpit · 数据摘要 / Model data

[完整来源索引 / Sources](sources.md) · [门窗考证](cabin-openings.zh-CN.md) · [Door evidence](cabin-openings.md) · [构建方法](../experiments/cabin/README.md) · [V4.3 验收](validation.md)

**2026-12-23，机鼻抬起、透明罩升起的静态外形。** 最终交付的是 `-Windscreen` 构型，不是某一架飞机的工厂数字样机。下表严格区分文献记载、图像估读、建模选择与 NX 回读。历史 V4.3/V5 源 PRT 使用 X 横向（左负右正）、Y 向上、Z 从模型鼻端向后；NXWCS wrapper 则映射为 X 沿机身前后、Y 横向、Z 向上。除另注外单位为 mm，宽×高；X、XA、XEH 等原机标记不能直接代入任一模型轴。

**English brief.** This is a static, nose-up exterior study, not an as-built replica. The delivery contains 55 NX files and 254 solid occurrences. The six raised visor panes and four cockpit side windows are distinct from the two inner windshields, which are not modelled. The six cabin doors use mirrored service-door profiles by design. Measurements below describe this build, not airworthiness or manufacturing tolerances.

## 1. 可以用于演示的模型数据

| 项目 | 终版数据 | 核对位置与含义 |
|---|---:|---|
| 全长 / 翼展 | 61,660 / 25,600 | NX 回读 `bounds`：机身 Z 极差、左右翼 X 极差。没有另加探针长度 |
| 机身包围盒宽 / 高 | 2,888.27 / 3,320.26 | `Fuselage` 的 X、Y 极差；不是客舱内径，也不是飞机离地总高 |
| 机身 / 单侧机翼 / 垂尾截面 | 57 / 19 / 15 | [参数表](../parameters/aircraft.json) 的 `stations`、`wing`、`fin`；模型控制截面，不是实机隔框数 |
| 基础机身抽壳 | 1.4 | [生成器](../src/build.py) 的 `DefaultThickness`；设定值，不是逐点量得的实机壁厚 |
| 客舱舷窗 | 105 组 | 左 53、右 52，每组一框一玻璃，不含驾驶舱 |
| 舱门 | 6 组 | 3 对门框和门板，不含行李舱门 |
| 驾驶舱外部透明件 | 10 组 | 6 片升起的透明罩 + 左右各 2 片侧窗，每片均有独立框 |
| 装配规模 | 55 个 PRT / 48 种叶零件 / 254 个实体实例 | 48 个叶零件文件 + 6 个子装配 + 1 个主装配。实体实例为 12 个基础件 + 210 个客窗件 + 12 个门件 + 20 个驾驶舱件 |

**演示字幕建议**：`Concorde Cockpit · NXOpen | 55 files · 254 solid instances · 105 cabin windows · 6 doors · 10 cockpit glazing panels`。不要写成“254 个独立零件”“10 片主风挡”或“原厂精确复刻”。起落架、可动机鼻、罩内主风挡、驾驶舱内饰和飞控运动不在本次交付范围内。

## 2. 文献值如何进入模型

下列 PS、S、IMG 编号见[来源索引](sources.md)。EV 是研究记录编号，C 是冲突编号。**同一个数值被采用，不代表该来源的全部构型也被采用。**

| 部位 | 来源与原始口径 | 终版处理 |
|---|---|---|
| 全机尺度 | [BEA 附录 1](https://bea.aero/fileadmin/documents/docspa/2000/f-sc000725a/pdf/appendix1p.pdf) PS-02：61.66 m；[量产汇编](https://www.heritageconcorde.com/airframe-dimensions) PS-26：62.10 m | 模型取 61.66 m。长度端点差异未消除，不能用差值修正所有站位（C-002） |
| 外形截面 | PS-02、PS-26：外宽分别为 2.87、2.88 m；系列截面图 PS-13、PS-45 未取得量产型值 | [截面函数](../src/profiles.py)生成近似轮廓。等截面输入半宽 1,440；样条极值以 NX 回读为准（C-001、C-012） |
| 基准与地板 | PS-37 第 4 页给出重心基准在 XA.0 前 8.333 ft；PS-15、16、20、23、46 是基准、框位及地板图线索 | 不知道 XA.0 相对鼻尖的定义。不能以平均框距乘框号；地面门槛高也不能直接当机体 Y（C-004、C-011） |
| 左前门 | [PS-38 印刷页 119](https://www.stac.aviation-civile.gouv.fr/sites/default/files/passerelles.pdf#page=120)：机鼻至左 1 门中心线 12,650，门槛离地 4,470–4,970；未列中后门轴线 | 试排 Z=14,900。差 2,250 不是已知平移量。图像估读约 12.2 m 单列（C-017、C-018） |
| 舱门 | [PS-39 基本型规格](https://www.jellybooks.com/cloud_reader/excerpts/cUj2tDXjFNaa3oi2uL7S2PpL/bwells/streamer/xhtml/part1.xhtml)，1967 年、132 座，左前及左中净口 762×1,676；PS-26 将服务门合列 | 实机左右用途不同。终版按右门镜像，前/中/后均左右同形。右中宽 762 与汇编的 610 不合并（C-013、C-014） |
| 客舱窗 | PS-39，Passenger Cabin Windows，EV-060–065：结构孔 122×180，左 53 右 52，另预留左 1 右 2。PS-43 的早期布局另列每侧 45 | 未加预留孔。试排节距 550，不能证明目标飞机逐窗位置、厨房或盥洗室堵窗状态（PS-41、C-015、C-016） |
| 机翼、尾翼、短舱 | PS-02 外形参照；PS-04、PS-06 为结构试验背景，不提供本模型精确气动截面 | [参数表](../parameters/aircraft.json)中 `wing`、`fin`、`pods`、`ducts`、`bores` 和[轮廓算法](../src/profiles.py)是复现依据，非原厂翼型、流道或推力数据 |

## 3. 图片对照与模型坐标

一张侧视照片只能约束投影。先核对机鼻和遮罩姿态，再按鼻端、前门中心两个参照点估读：`比例 = (目标像素 − 鼻端像素) / (前门中心像素 − 鼻端像素)`。将比例乘以模型前门 Z，只得到初始位置，再结合俯视分格、现有鼻部曲率调整；不是对照片做精密测量。

- [G-BOAE，212](https://www.heritageconcorde.com/g-boae-212)（IMG-01）：抬鼻侧视。所用 600×334 图中，按探针端约 32 px、前门约 492 px、外罩约 224–295 px，外罩约占鼻端至前门的 42%–57%。换用白色鼻端约 50 px，比例会改变。照片估读与最终坐标分列。
- [G-BOAC，204](https://www.heritageconcorde.com/g-boac-204)（IMG-02）：斜前视检查分格和侧窗分界。PS-02 侧视按整机尺寸线估读，外罩约在鼻端后 4.4–6.6 m；改按模型前门对齐约为 5.4–8.0 m。两种基准不一致，未求平均。
- [G-BOAD，210](https://www.heritageconcorde.com/g-boad-210) 与 [F-BTSD，213](https://www.heritageconcorde.com/f-btsd-213)（IMG-03、04）仅用于辨认下垂机鼻、裸露主风挡与外罩的区别。[PS-41](https://www.heritageconcorde.com/concorde-fuselage-windows)描述的两片主风挡位于外罩后方。不同姿态的轮廓不得叠加成同一表面。
- Aviation Paris 拆件铭牌与 [Bonhams Lot 413](https://cars.bonhams.com/auction/11090/lot/413/a-concorde-cockpit-window-panel/) P/N 同为 66.915.018.00；目录给 124 cm wide。测量方向/端点、含框范围和序号对应未确认，故只作为条件性总成尺度。若把它直接当每片横向下弦，双片共 2,480 mm，与当前 Z=7,800 截面宽 2,380 mm 及 F-BTSD 粗读比例不一致；本项目暂不采用作定标值。
- [Triplex Wright 论文](https://archive.org/details/DTIC_ADA032141)印刷 pp.44–45 将主风挡和 visor 分组，并明确 “two curved, four flat” 是 visor 六片；Fig.16–17 为层合/边缘截面，不给主风挡全局半径。不能用罩片曲率填主片未知值。

| 模型参数（非原厂尺寸） | 当前值 | 定义位置 |
|---|---|---|
| 前、中、后门 | Z=14,900 / 28,100 / 47,100；投影 610×1,219 / 762×1,219 / 610×1,219；门槛 Y=−105，R112 | [layout.py](../experiments/cabin/layout.py) · `RIGHT_DOORS`、`doors`；1,490 和 1,676 是其他模式 |
| 舷窗 | Z 起点 16,000 / 29,200；左 21+32、右 21+31；Y=580，R48 | [layout.py](../experiments/cabin/layout.py) · `windows`；客窗玻璃沿 X 厚 6、门板沿 X 厚 20，见 [cabin.py](../experiments/cabin/cabin.py) |
| 透明罩及侧窗 | 外罩 Z=5,350–7,950，侧窗 Z=7,880–9,090；沿 Y 玻璃厚 8、框厚 16 | [cockpit.py](../experiments/cabin/cockpit.py) · `PANES` 单侧 XZ 轮廓镜像，按母体裁切。两组纵向投影有重叠，横向位置不同；厚度不是曲面法向值 |

## 4. 验收记录与复查

本次 `copy-right + glazed` 的 NX 独立回读快照：`254 × 253 / 2 = 32,131` 对。基础件 66 对做实体干涉检查，19 对接触、47 对分离；另有 31,672 对由包围盒排除，393 对实测最小距离。**不是 32,131 对全部做精确干涉计算。**

| 读数 | 结果 | 复查方法 |
|---|---:|---|
| 新增精测配对最小间隙 | 0.25 mm | `min(clearance_mm.values())`，不含基础件接触 |
| 驾驶舱新增件最小间隙 | 0.60 mm | 仅筛选涉及 `cockpit` 键名的配对 |
| 左中门框 / 门板至左翼 | 47.85 / 72.85 mm | `wing_clearance_mm` |
| 窗与门 | 105 + 6 组 | `seats`；驾驶舱另查 `cockpit` 的 10 组中心、框边、邻近蒙皮及反向机腹射线 |

按[终版命令](../experiments/cabin/README.md)在新目录复现，查看输出根目录 `audit.json` 和 `assembly`，而不是基础构建的 `verification.json`。检查逻辑见 [inspect_cabin.py](../experiments/cabin/inspect_cabin.py)、[cockpit.py](../experiments/cabin/cockpit.py) 和 [verify.py](../src/verify.py)。仓库不依赖本地研究 CSV、第三方扫描或旧 PRT。NX 回读只验证模型，不能把估读升级为厂家尺寸。

**研究台账规模**：66 条 PS 记录、97 条参数映射、133 条证据矩阵记录、73 条门窗专题记录、7 条隔离图像估读、18 条冲突记录。专题与映射有重叠，不相加。1972、1973 标准版与 1977 法航规格仍只有目录线索；量产框站、地板水线、逐机窗位及门安装图仍缺证。

## 5. V5 主风挡整机外观候选（独立研究构型）

V4.3 的 55 个 PRT 和验收没有改动。NXWCS 根装配为 [Concorde_Cockpit_NXWCS.prt](../build/cabin-nxwcs-source/assembly/Concorde_Cockpit_NXWCS.prt)、[Concorde_V5_Planar_NXWCS.prt](../build/v5-color2-integrated-planar/assembly/Concorde_V5_Planar_NXWCS.prt) 和新建的 [Concorde_V5_Planar_EngineCutaway_Mk610_NXWCS.prt](../build/v5-engine-cutaway-mk610/assembly/Concorde_V5_Planar_EngineCutaway_Mk610_NXWCS.prt)。包装根不改子零件，通过顶层变换把旧 Z→NX X（机头到机尾）、旧 X→NX Y（横向）、旧 Y→NX Z（向上）。

主片横向弦宽 850 mm 及五边折点位置均是 CAD_PROPOSAL。850 mm 来自 F-BTSD 正视图宽比 138/180、中央柱约 9 px 和 V4.3 Z=7800 局部外宽 2380 mm 的条件试算；拍摄透视及站位未标定。Bonhams 124 cm 端点方向未知，未当成净透光宽。5 mm 浅曲候选只作面形对照；平面候选五点边界的最佳拟合平面最大残差约 20.67 mm。主片实体厚 10 mm、侧片 8 mm 是图形简化值，不是 Triplex 总层合厚度。

当前保留的 V5 是平面主风挡版。固定驾驶舱 Deck 为**带窗座的实心外观段**，片体是嵌入凹座的实体，不是贯通客舱的透明开口。Deck/Aft 端面相接、Droop/Deck 缝约 4 mm；框与 Deck、玻璃与框的最小间隙约 5 mm。尚未建可信内腔、窗封、紧固和压力舱连续结构，不能作适航或量产结构验收。5 mm 浅曲版只作为面形对照保留，不作为当前 V5 主交付版本。

当前 Mk 610 cutaway 根为 [Concorde_V5_Planar_EngineCutaway_Mk610_NXWCS.prt](../build/v5-engine-cutaway-mk610-type28-final/assembly/Concorde_V5_Planar_EngineCutaway_Mk610_NXWCS.prt)：只剖开左外侧发动机短舱。核心件 133 个实体，含 5 根进气空心支板、6 根中间机匣翼形支板、5 个轴承环示意、双附件箱和 P3 防冰管；环形燃烧室改为内外火焰筒，扩压器含外壳、4 段阶梯内锥、10 片空心叶片及 LP 轴检测环。涡轮冷却孔/槽真实切在各一个代表叶片上（HP 18、LP 8、HP 静子 21 槽），未复制到整圈所有叶片；材料区按公开描述只做显示着色。机匣、转静子、轮鼓和火焰稳定器共用同向 100°剖切缺口。核心与罩壳无干涉，最小间隙 34 mm；整机 473 个实体、未加载件 0，主窗仍为 10 mm。4039 mm 是核心法兰到法兰口径，7112 mm 是整体安装长度口径；当前核心/加力显示段长 5900 mm。公开最大直径 1212 mm 没有套到内部核心壳；455 mm 壳半径是适配短舱窗口的提案尺寸。

同一变体包含 Type 28 双联喷管模块（公开外廓 2800×1550 mm）：主喷管 12 瓣分段、双铲斗、每台 3 个支承销、气动作动器、空气马达和滚珠丝杠显示结构。Ground21 与 Supersonic0 使用来源记录的 21°/0°状态；ReverseProposal 的 60°连杆角是提案，来源只说明铲斗闭合反推。各状态是静态 PRT，没有运动仿真。1330 mm 双喷流中心距用来对齐当前 V5 发动机中心，是 CAD_PROPOSAL；喷管花瓣数量和所有新增零件截面/行程也都是提案。资料质量和尺寸口径见 [Olympus 593 Mk 610 来源汇编](olympus-593-mk610-sources.md)。旧通用 cutaway 与前一 Mk 610 版本均保留。

单台发动机复核文件为 [Concorde_Mk610_SingleEngine_NXWCS.prt](../build/mk610-single-engine-chain-v4/assembly/Concorde_Mk610_SingleEngine_NXWCS.prt)，只含进气道、133实体核心和一台 Ground21 Type 28 喷管；次喷管改为一个带100°剖视口的完整开口扇段主体，空气马达和滚珠丝杠作为独立机构件保留。它用于先检查单台发动机从头到尾的连续链路；双联 Type 28 模块不参与这个单台复核文件。

全机应用版本为 [Concorde_V5_Planar_EngineCutaway_Mk610_SingleEngine_NXWCS.prt](../build/v5-engine-cutaway-mk610-single-aircraft/assembly/Concorde_V5_Planar_EngineCutaway_Mk610_SingleEngine_NXWCS.prt)。它只替换左外侧发动机子装配，其他飞机部件和右侧发动机沿用原平面 V5 依赖；[全机审计](../build/v5-engine-cutaway-mk610-single-aircraft/assembly/single-aircraft-audit-v3.json)确认核心133实体、单台喷管47实体、未加载件为0，V5 主窗回归通过。

外观统一复核版本为 [Concorde_V5_Planar_EngineCutaway_Mk610_OriginalTail_NXWCS.prt](../build/v5-engine-cutaway-mk610-original-tail-aircraft/assembly/Concorde_V5_Planar_EngineCutaway_Mk610_OriginalTail_NXWCS.prt)。该版本只替换左外侧发动机剖切罩壳和内部133实体核心，左右发动机外部喷管全部沿用原 V5 的 `CM_L/CM_R_Nozzle_1/2`，避免左侧 Type 28 提案外廓与右侧原飞机尾段不一致；[统一外观审计](../build/v5-engine-cutaway-mk610-original-tail-aircraft/assembly/original-tail-audit.json)已确认引用加载和核心/罩壳无干涉。

基于 AE 扫描资料第11/15页的叶栅扫掠/扭转示意，另建了[扫掠叶片全机复核版本](../build/v5-engine-cutaway-mk610-original-tail-blade-proposal/assembly/Concorde_V5_Planar_EngineCutaway_Mk610_OriginalTail_NXWCS.prt)。它只改变左剖切核心内部压气机/涡轮行的视觉轮廓，外部喷管和其他飞机部件保持不变；叶片数、翼型、站位和扫掠量仍为 `CAD_PROPOSAL`。[扫掠叶片全机审计](../build/v5-engine-cutaway-mk610-original-tail-blade-proposal/assembly/blade-full-audit.json)通过。
