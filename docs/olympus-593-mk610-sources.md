# Olympus 593 Mk 610 公开资料汇编

用途：为 Concorde 发动机建模提供可追溯的公开依据。严格区分来源身份、变体、方法与不确定性。本文件只是资料汇编，不是尺寸验收基线；所有未见原厂图纸的尺寸均标为 `CAD_PROPOSAL` 或 `公开近似`。

## 1. 型号与身份

- 正式型号：Rolls-Royce/Snecma Olympus 593 Mk 610，生产编号 **593-610-14-28**，协和量产机动力。
- 血统：源自 Bristol Siddeley Olympus 22R / 320（BAC TSR-2），经 593D → 593B（Big）定型。Bristol Siddeley 1966 年被 Rolls-Royce 收购。
- 分工：Rolls-Royce/Bristol 负责核心机与附件；BAC 负责可调进气道与安装；Snecma 负责加力、主/次喷管、反推与降噪。
- 产量 67 台；1966 年 6 月首台带可变喷管在 Melun-Villaroche 运转；1975 年 4 月完成取证。

| 变体 | 干推力 | 加力推力 | 备注 |
|---|---|---|---|
| Olympus 593（原始） | 20,000 lbf / 89 kN | 30,610 lbf / 136 kN | 最初的协和方案 |
| 593-22R | 34,650 lbf / 154 kN | 37,180 lbf / 165 kN | 原型机 |
| 593-610-14-28（Mk 610） | 32,000 lbf / 142 kN（另有 31,350 / 139.4 kN 口径） | 38,050 lbf / 169.2 kN | 量产机，环形 16 蒸发喷嘴 |
| Mk 622 | — | — | Concorde B 提案，取消加力，未投产 |

## 2. 总体尺寸（关键：口径不同，不可混用）

| 口径 | 数值 | 来源 | 证据等级 |
|---|---|---|---|
| 核心机法兰到法兰 flange-to-flange | 4039 mm / 159 in | Jane's，经 Wikipedia、Edgepedia、AIAA RFP 引用 | 高（多源一致） |
| 进气道至最终喷管整机安装长 | 7112 mm / 280 in（7.11 m） | Rolls-Royce Heritage、Grace's Guide | 高 |
| 带主喷管长（另一口径） | 5470 mm / 215.34 in | AIAA 2021 "JULIO" RFP 报告 | 中 |
| 最大直径 | 1212 mm / 47.75 in（1.21 m） | Jane's、Heritage、AIAA | 高 |
| 干重（含加力、反推、喷管） | 3175 kg / 7000 lb | 多源 | 高 |
| 带加力实物拍卖实测 | 长 4.08 m × 直径 1.15 m；另一台约 6 m / 18 ft | Christie's、Silodrome/eBay | 中（实物但含附件口径不一） |

说明：4039 mm 与 7112 mm 相差约 3073 mm，对应加力管与主/次喷管段。5470 mm 介于两者，口径未明，建模不要混用。早年 Vulcan 试飞台 593 试验机的 148.4 in 法兰长、450 lb/s、9.3:1、5814 lb 属另一阶段，不是 Mk 610。

## 3. 构型与部件拓扑

| 项目 | 公开值 | 来源 |
|---|---|---|
| 类型 | 双转子轴流涡喷，部分加力（partial reheat） | 多源 |
| 压气机 | 7 级 LP + 7 级 HP = 14 级 | 多源 |
| 燃烧室 | 镍合金环形，16 个蒸发式喷嘴，每个双出口；早期原型为环管式 8 火焰筒 | AIAA、Jane's、Musée Delta |
| 涡轮 | 单级 HP + 单级 LP，均气冷 | 多源 |
| 总压比 | 15.5:1（LP 3:1 × HP 5:1） | 多源 |
| 空气质量流量 | 约 186 kg/s（410 lb/s） | GlobalSecurity |
| 加力 | 单环喷油 + 低损失火焰稳定器，增推约 20% | Wikipedia、Heritage Concorde |
| 控制 | 双通道模拟电子控制（常称世界首个 FADEC 类控制） | Jane's、Heritage Concorde |
| 主要材料 | LP 全 7 级 + HP 前 3 级钛合金；HP 后 4 级 Nimonic 90；涡轮叶片 Nimonic 气冷 | GlobalSecurity、Heritage RR |

性能：干推力 139.4 kN / 加力 169.2 kN（海平面静止）；SFC 巡航 1.195、海平面 1.39 lb/(h·lbf)；推重比 5.4；Mach 2 巡航发动机本体贡献 8% 推力，进气道 63%，喷管 28%，总效率约 43%；巡航 EGT 约 650 °C。TET 约 1450 °C 仅见二手中文工程文，可信度低。

## 4. 站内模块细节（最接近建模的公开资料）

来源：Air France / Rolls-Royce 培训文档，经 Musée Delta "ATA 70-80 Propellant Unit Part 7" 整理。给出站位与叶片数，但**不含各站轴向坐标与半径**。

| 站位 | 定义 |
|---|---|
| Station 1 | LP 压气机进口 |
| Station 2 | LP 出口 / HP 进口 |
| Station 3 | HP 出口 |
| Station 4 | 燃烧室出口 |
| Station 5 | HP 涡轮后 |
| Station 6 | 两涡轮之间静子后 |
| Station 7 | 排气管道 |

模块顺序与可核实细节：

| 模块 | 细节 |
|---|---|
| 环形进气组件 | 钛合金，两机匣由 5 根中空支板连接，支撑 1 号轴承并兼作预旋叶片，P3 引气防冰 |
| 7 级 LP 压气机 | 压比 3:1，机匣内 6 排钛合金静子 |
| 中间机匣 | 内外机匣由 6 个翼形支板连接，全钛；下方左右附件齿轮箱由 HP 轴驱动 |
| 7 级 HP 压气机 | 压比 5:1 |
| 引气 | P2 驱动燃料涡轮泵，第 5 级 HP 引气给加力喷嘴吹除；P3 用于空调、起动、主次喷管、进气防冰 |
| 环形燃烧室 | 内外火焰筒，16 个蒸发器 |
| HP 涡轮静子 | 32 段，每段 2 叶片；每叶片后缘 21 个冷却气出口槽；16 个固定段 |
| HP 涡轮转子 | 87 叶片，每片 18 个冷却孔，接 HP 轴 |
| LP 涡轮静子 | 24 段，每段 2 叶片 |
| LP 涡轮转子 | 70 叶片，每片 8 个冷却孔，经空心 HP 轴接 LP 压气机 |
| 排气扩压机匣 | 外壳 + 内锥，10 片中空叶片连接；装 LP 轴断裂检测装置 |
| 轴承与转向 | 共 5 个轴承；从后向前看转子逆时针旋转 |

## 5. 喷管与反推

来源：Heritage Concorde "Concorde Variable Exhaust Nozzles"、SAE 710775（Calder 1971）、Flight International 1971 "Olympian buckets and spades"。

- 量产型为 **Type 28 TRA 双联次喷管**，Snecma 负责；超音速巡航时 29% 总推力作用在其表面。
- 主喷管（primary）：收敛可变面积，气动操纵，由 3 个销钉悬挂在双联次喷管内，用于独立匹配 LP 与 HP 转子转速；材料为奥氏体合金，含收敛段、支撑环、调节片、气动作动筒。
- 次喷管（secondary）：铰接铲斗（buckets/clamshells），三段工作：
  - M < 0.55（地面、起飞、初始爬升）：21°，在短舱后缘形成引射气泵间隙以消除底面阻力；
  - 次级气流建立后到 M 1.1 逐渐开至 0°，形成扩张管道优化超音速推力；
  - 着陆反推：铲斗闭合将排气前偏，内侧发动机可在飞行中设慢车反推以增加下降率。
- 双联次喷管外廓：宽 110.0 in（2800 mm），高 61.0 in（1550 mm）；铲斗由空气马达与滚珠丝杠作动。

## 6. 可调进气道

来源：Wikipedia、GlobalSecurity、AIAA RFP、Heritage Concorde。

- BAC 设计，矩形可变几何，上表面前后两块铰接斜板（ramps），下表面溢出门/辅助襟翼，辅助进气门起飞时打开、约 M 0.93 关闭。
- Mach 2 来流经斜激波减速至发动机进口约 M 0.5，进气总压恢复约 7:1（部分口径 7.3:1）。
- 数字式进气控制系统（早期数字发动机控制之一）；每侧短舱供两台发动机，每台各有可调进气与旁通门。

## 7. 公开实物与技术文献线索

博物馆与实物（可用于外形/剖面目视对照，非标尺图纸）：

| 机构 | 内容 |
|---|---|
| Rolls-Royce Heritage Trust（Derby） | Mk 610 服役状态实物 |
| Aerospace Bristol（原 BAC Filton） | Olympus 593 实物 |
| Science Museum London | Mk 3B，序号 59351（来自原型机 002） |
| Fleet Air Arm Museum | 涡轮与部分加力段剖面件 |
| Bristol Museums M Shed | 约 1968 年短舱与机翼剖面比例模型 |
| Newark Air Museum、Technik Museum Sinsheim、Safran 博物馆、Cranfield、Georgia Tech、Illinois Urbana-Champaign | 均有展品 |

公开图纸/图像：

- NARA "CONCORDE AIRCRAFT ENGINE MATERIALS - NARA - 17446865.jpg"：双轴与加力材料剖面图（绿=钢合金，红=Waspaloy，黄=钛合金，蓝=镍基合金），美国国家档案馆公开领域。
- Wikipedia/Wikimedia "Cutaway Olympus 593"、"Olympus 593 AB"：LP/HP 压气机、燃烧室、涡轮与加力稳定器剖视图。

关键文献：

| 文献 | 内容 |
|---|---|
| Ganley, G. A. (1991), SAE 912180 | 动力装置总评与 60 万小时服役经验 |
| Calder, P. (1971), SAE 710775 | Olympus 593 动力装置与喷管 |
| Calder, P. H. & Nock, J. (1976), SAE 760888 | 商业服役首年经验 |
| AIAA "Let's Re-Engine the Concorde" RFP | Mk 610 规格表与变体推力 |
| Flight International 1971 "Olympian buckets and spades" | Type 28 TRA 次喷管/反推 |
| Jane's（经 Wikipedia 转录） | Mk 610 主要规格 |

## 8. 建模可用性与证据缺口

公开可核实：总体尺寸（分清口径）、14 级压气机 + 1+1 涡轮、站位定义、模块顺序、部分叶片段数与冷却孔数、材料分区、喷管几何与运动规律、进气道斜板布局。

公开缺失（需 `CAD_PROPOSAL` 或工程近似）：

- 各站位的精确轴向坐标与内/外流道半径；
- 各级压气机/涡轮的叶片数、翼型与轮毂比（仅涡轮段数/叶片数有公开值）；
- 燃烧室、扩压机匣、加力火焰稳定器的精确内腔尺寸；
- 机匣壁厚、法兰位置、支板/附件具体几何；
- 原厂 CAD 尺寸图未公开，属 Rolls-Royce Heritage Trust / 国家档案馆馆藏，无法从公开网络获得可复现的 CAD 资产。

结论：可以基于公开拓扑与总体尺寸构建**工程近似剖面展示模型**，不能做原厂 as-built 精确复原，也不能据此做性能或结构分析。

## 9. 来源链接

- https://www.edgepedia.org/rolls-royce-snecma-olympus-593
- https://www.heritagerrdata.org.uk/rrsite/folink.php?fi=olympus&fo=exhibition
- https://www.heritageconcorde.com/concorde-olympus-593-mk610-engines
- https://heritageconcorde.com/variable-exhaust-nozzles
- https://www.globalsecurity.org/military/world//europe//concorde-propulsion.htm
- https://museedelta.wixsite.com/musee-delta/single-post/ata-70-80-propellant-unit-part-7
- https://www.gracesguide.co.uk/Rolls-Royce_Engines:_Olympus
- https://en.wikipedia.org/wiki/Rolls-Royce/Snecma_Olympus_593
- https://aiaa.org/wp-content/uploads/2024/12/rfp-lets-re-engine-the-concorde_final-1.pdf
- https://www.christies.com/en/lot/lot-4181149
- https://collection.sciencemuseumgroup.org.uk/objects/co30502/rolls-royce-olympus-593-mark-3b-aero-engine-c-1969

## 10. CAD 实施状态（2026-12-25）

- 最新独立 NXWCS cutaway 根：[Concorde_V5_Planar_EngineCutaway_Mk610_NXWCS.prt](../build/v5-engine-cutaway-mk610-type28-final/assembly/Concorde_V5_Planar_EngineCutaway_Mk610_NXWCS.prt)。V4.3、平面 V5、37 实体通用 cutaway 和此前 Mk 610 版本均保留。
- 核心本地件：[CM_L_EngineCoreMk610.prt](../build/v5-engine-cutaway-mk610-type28-final/assembly/CM_L_EngineCoreMk610.prt)，按 NX WCS X 轴建模；133 个实体，包括公开结构计数和未定位置的支承/热端显示件。
- 1–3 的结构示意：5 根空心预旋支板、6 根中间机匣翼形支板、5 个轴承环、两个附件箱、P3 防冰管；燃烧室内外火焰筒与 16 根蒸发器馈管；扩压外壳、4 段阶梯内锥、10 根空心叶片和 LP 轴断裂检测环。各站位、截面和尺寸均是 `CAD_PROPOSAL`。涡轮每片 HP/LP 转子 18/8 个冷却孔与 HP 静子每片 21 个冷却槽按公开计数切在**各一个代表叶片**上，并未按 87/70 片全量复制；静子 32/24 段计数以简化齿形示意。材料分区用 NX 颜色作显示映射，未赋真实材料属性。
- 4 的 Type 28 模块：[Ground21 状态 PRT](../build/v5-engine-cutaway-mk610-type28-final/assembly/CM_L_Type28DualNozzle_Ground21.prt)、[Supersonic0 状态 PRT](../build/v5-engine-cutaway-mk610-type28-final/assembly/CM_L_Type28DualNozzle_Supersonic0.prt)和[ReverseProposal 状态 PRT](../build/v5-engine-cutaway-mk610-type28-final/assembly/CM_L_Type28DualNozzle_ReverseProposal.prt)。公开双联次喷管包络 2800×1550 mm，地面桶角 21°、超音速状态 0°；反推只确认“铲斗闭合并前偏排气”，没有数值角。ReverseProposal 60°是 CAD 提案。三份 PRT 是静态展示状态，没有NX运动仿真。
- 4039 mm 是核心法兰到法兰尺度，7112 mm 是不同端点的整体安装长，1212 mm 是公开最大直径；当前核心/加力显示段长 5900 mm，455 mm 核心壳半径是适配短舱窗口的提案尺寸。HP 静子排数、精确轴向站位、流道半径、叶型与 actuator 行程仍为 `UNKNOWN` 或 `CAD_PROPOSAL`。
- 独立回读：[核心审计](../build/v5-engine-cutaway-mk610-type28-final/assembly/mk610-final-core-audit.json)、[Type 28 状态审计](../build/v5-engine-cutaway-mk610-type28-final/assembly/mk610-type28-state-audit-v2.json)、[短舱/机翼间隙审计](../build/v5-engine-cutaway-mk610-type28-final/assembly/mk610-final-cutaway-audit-v2.json)、[整机 NXWCS 审计](../build/v5-engine-cutaway-mk610-type28-final/assembly/mk610-final-nxwcs-audit-v2.json)和[V5 驾驶舱回归](../build/v5-engine-cutaway-mk610-type28-final/assembly/mk610-final-v5-audit-v2.json)。核心与罩壳最小间隙 34 mm；Type 28 与 port wing 的最近距离 83.66 mm；无体积干涉。整机 473 个实体、未加载件 0、主窗厚度回读 10 mm。

证据限制：本次详细结构沿用 §4 的 Air France/Rolls-Royce 培训资料二次整理摘要；未取得原始培训手册或工厂 CAD 图。当前资料能支持拓扑/计数，不支持新增结构的具体坐标与尺寸。

## 11. 本地 PDF 复核状态（2026-12-26）

- `docs/AA283_Chapter_04_Turbojet_cycle_Brian_J_Cantwell_Lecture_2024.pdf`：112 页，文本可提取。第 86–89 页出现 Concorde、Olympus 593 和 Concorde 进气道；第 89 页给出讲义中的推力分配背景（起飞/亚音速与 Mach 2 条件）。这是教学背景资料，不是 Mk 610 工厂结构图，未据此增加发动机尺寸。
- `docs/AE-December-2018-16-Mech-B6.pdf`：22 页，PDF 元数据标题为 `1827_090.pdf`，页面为扫描内容，当前本地文本提取为空。文件身份、图号和发动机结构主张尚未从页面本身核实，暂记 `UNKNOWN`。
- `docs/dot_10190_DS1.pdf`：443 页，Xerox WorkCentre 扫描件，PDF 没有有用标题，当前文本提取为空。未能从扫描页面确认其所属文件、页码结构或是否含 Olympus 593/Type 28 图纸，暂记 `UNKNOWN`。
- 通过 `pypdf` 读取了 AE 文件前几页的嵌入图像：第 2–3 页有同一张发动机轴向剖面示意，能直接看出进气/压气机、燃烧室/涡轮、加力段和可变面积喷管的连续顺序。这是 `FACT`（页面可见拓扑），但没有可读尺寸、站位或叶型，不能提升当前 `CAD_PROPOSAL` 尺寸的可信度。
- AE 第 11 页的嵌入图显示转子/静子叶栅的速度三角形，第 12 页给出转子/静子叶片相对和绝对速度示意，第 15 页显示三维叶片/叶栅的扫掠和扭转，第 17 页显示周向叶栅排列示意。这支持把当前压气机/涡轮的齿形轮廓改成“翼型扫掠视觉提案”，但没有 Mk 610 的级间尺寸、叶片数或真实翼型坐标，因此只能作为 `CAD_PROPOSAL` 表现依据。
- DOT 文件第 1 页嵌入封面图可以辨认出美国交通部门/项目封面特征，但标题和报告编号在扫描曝光下不可可靠读取；未把它作为发动机结构证据。
- DOT PDF 的每页通常包含一个可提取的 `XIPLAYER0.jpg` 背景图，但文字/线稿对象多为 JBIG2，当前环境缺少 `jbig2dec`，无法读取这些对象；因此没有把 DOT 页面的潜在内容当成已核实的发动机证据。
- DOT 第186个 PDF 页面（纸面印刷页码约177）的可提取背景中有两张未标识的环形/发动机部件照片；图注和型号文字属于不可读的 JBIG2 层，无法确认是 Olympus 593、其他发动机还是试验件，记为 `UNKNOWN`，未用于 CAD。
- 当前环境没有可用的 PDF 页面渲染/OCR链路：文档渲染器拒绝这些 PDF，系统没有 `pdftoppm`、Ghostscript、ImageMagick，Python 环境没有 `fitz` 或 `pdf2image`；隔离浏览器能访问临时 localhost PDF 地址但只显示空白 PDF 插件。因此 AE/DOT 两份扫描件没有被用来修改 CAD，避免把不可读页面当成证据。
