# V5 主风挡 · 局部与整机外观候选

与[已定版整机](../cabin/README.md)分开。仅保留到 Z=10600 mm 的外形，后端为截断面。展示机鼻下垂 5°、外罩收起后露出的主风挡；省略收纳件和运动机构。机鼻与驾驶舱是实心外形试件，玻璃嵌入凹座，不是通向真实座舱的透明开口。

历史 V5 源 PRT 使用 X 横向（左负右正）、Y 竖直向上、Z 由机头指向机尾。新的 NXWCS 根装配把旧 Z→NX X、旧 X→NX Y、旧 Y→NX Z；新加件应直接按 NX 原生 X 前后、Y 左右、Z 向上建模。

| 参照 | 读图与取舍 |
|---|---|
| [F-BTSD 正面](https://www.heritageconcorde.com/f-btsd-213) | 两片下宽上窄，外角下倾。图上两片总上宽/下宽约 0.72，模型外框约 0.71。中央窄柱独立建件。 |
| [G-BOAD 侧面](https://www.heritageconcorde.com/g-boad-210) | 800×423 图，鼻端约 x=9、主风挡 x≈121–139。以现有活动侧窗前缘 Z=7880 粗定位，主风挡在其前方。照片不能证明 5°。 |
| [机鼻与遮罩](https://www.heritageconcorde.com/nose-and-visor-design-and-manufacture) | 主风挡留在固定驾驶舱。轴线平行 X，试设 Z=6800、Y=−1450；不是厂家铰点坐标。 |

V5.0 按上述照片试排两片平面。V5.1 的 `curved` 分支改用 14 个截面平滑过渡到机背。V5.2 增加照片读出的五边下缘、同一外框投影下的平面 / 浅曲玻璃候选。主片外下角后移，曲面分支的活动侧窗前下角前移 115 mm，减小两窗之间的空白。两版保留 5° 机鼻及 4 mm 纵向分缝。主片沿全局 Y 厚 10 mm、侧片 8 mm，均为外观简化值，不是厂家层合厚度或法向厚度。

**曲面是外观试设**。[G-BOAC 维修记录](https://www.heritageconcorde.com/project-flagship-notes)将曲面外罩玻璃与主风挡分列，不能证明后者曲率。[`check.py`](../../scripts/v5_windscreen/check.py) 在独立 NX 会话核查局部实体、窗座和成对间隙。V5.1 四边局部试件测得 5.32 mm 投影拱高；V5.2 五边主片在同一采样法下测得 4.87 mm。两者都是局部投影拱高，不是曲率半径，也不证明整张曲面 G2 连续。只验证静态单姿态。

在仓库根目录运行，输出需用新目录。预览需 NumPy、Pillow 和 Windows Segoe UI。

```powershell
$d = Join-Path $PWD 'build/nose5-new/assembly'
if (Test-Path (Split-Path $d)) { throw 'Choose a fresh directory' }
$nx = Join-Path $env:UGII_BASE_DIR 'NXBIN/run_journal.exe'
python scripts/v5_windscreen/test_shape.py
if ($LASTEXITCODE) { throw 'Geometry inputs' }
foreach ($stage in 'panes','body') {
    & $nx -nx (Resolve-Path scripts/v5_windscreen/nose.py).Path -args $d $stage five
    if ($LASTEXITCODE) { throw $stage }
}
& $nx -nx (Resolve-Path scripts/v5_windscreen/check.py).Path -args $d five no-mullion
if ($LASTEXITCODE) { throw 'Audit' }
python scripts/v5_windscreen/view.py (Split-Path $d)
```

上述为平面版五边局部试件。复现曲面版时换一个新目录，`panes`、`body` 和 `check.py` 命令末尾均追加 `curved`（生成和验收须一致）。`no-mullion` 用于匹配整机版：中心分隔条由 Deck 外形提供，独立 Mullion 不进入整机装配。打开 `V51_Nose5.prt`，16 个 PRT 同目录。`view.py` 可再传入平面版输出根目录作为第二个参数，生成三视角 `comparison.png`。

## V5.2 整机外观集成

当前保留的 NXWCS 整机根装配是平面主风挡版：

- 平面主片：[Concorde_V5_Planar_NXWCS.prt](../../build/v5-color2-integrated-planar/assembly/Concorde_V5_Planar_NXWCS.prt)
- NXWCS 轴向审计：[Concorde_V5_Planar_NXWCS-audit.json](../../build/v5-color2-integrated-planar/assembly/Concorde_V5_Planar_NXWCS-audit.json)
- V5 窗口/机鼻审计：[v5-audit-color2.json](../../build/v5-color2-integrated-planar/assembly/v5-audit-color2.json)
- 平面版对照图：[v5-main-variants-color129-final.png](../../build/v5-main-variants-color129-final.png)

旧坐标源码根 [Concorde_V5_Planar.prt](../../build/v5-color2-integrated-planar/assembly/Concorde_V5_Planar.prt) 保留且未改；NXWCS 根是一个单位零平移的顶层组件包装，映射旧 Z→NX X、旧 X→NX Y、旧 Y→NX Z。5 mm 浅曲版 [Concorde_V5_Curved5.prt](../../build/v5-color2-integrated-curved/assembly/Concorde_V5_Curved5.prt) 仍仅作面形对照。

整机从源码重建的 `CM_` 机体、舷窗、舱门、机翼、尾翼和短舱中取叶件；将前段到 Z=10600 替换为 V5 机鼻段，再用 NXOpen 装配到同一坐标系。每版 9 个顶层组件、255 个实体实例、248 个实体体、49 种被引用 PRT；独立 NX 会话回读为 0 个未加载件。[planar audit](../../build/v5-integrated-planar/assembly/v5-audit-nested.json) / [curved audit](../../build/v5-integrated-curved/assembly/v5-audit-nested.json) 记录组件闭包、主窗射线、间隙和新 V5 件干涉状态。

五边轮廓的折点沿下缘弦约 43.7%、弦外投影偏移约 5.76%。单片下缘弦取 850 mm 是 CAD 提案：从 F-BTSD 正视粗读两片总下宽 138 px、当地外宽 180 px、中柱约 9 px，再按 V4.3 Z=7800 截面 2380 mm 缩放，估得约 853 mm。像素误差、站位和相机透视未独立标定；Bonhams 的 124 cm 未映射到该方向。

曲面版的局部 NX 回读为 4.874 mm 中点拱高；平面片对五个 Deck 边界点的最佳拟合平面最大残差 20.67 mm。主片 10 mm、侧片 8 mm 仍是视觉候选。装配版的驾驶舱 Deck 是**带窗座的实心外观试件**，玻璃不是通向真实客舱的贯通开口，Deck / Aft 接口是接触面；并非空腔压力壳、量产结构或适航模型。当前这两版只验证静态外形和组件引用。

独立 NX 审计示例读数：Deck–Aft 接口 0 mm 面接触，Droop–Deck 缝 4 mm；Deck–框最小间隙 5 mm，框–玻璃约 5 mm。pane 10 mm Y 厚度是模型值。主片的产线装配密封、框粘接和贯通客舱几何仍需正式截面资料。

## Olympus 593 Mk 610 public-topology cutaway

最新展示根是 [Concorde_V5_Planar_EngineCutaway_Mk610_NXWCS.prt](../../build/v5-engine-cutaway-mk610-type28-final/assembly/Concorde_V5_Planar_EngineCutaway_Mk610_NXWCS.prt)。左外侧短舱开一个展示窗，整合 Type 28 Ground21 状态。核心件 [CM_L_EngineCoreMk610.prt](../../build/v5-engine-cutaway-mk610-type28-final/assembly/CM_L_EngineCoreMk610.prt) 以 NX WCS 局部 X 轴建模；[核心审计](../../build/v5-engine-cutaway-mk610-type28-final/assembly/mk610-final-core-audit.json)、[喷管状态审计](../../build/v5-engine-cutaway-mk610-type28-final/assembly/mk610-type28-state-audit-v2.json)、[罩壳/机体间隙审计](../../build/v5-engine-cutaway-mk610-type28-final/assembly/mk610-final-cutaway-audit-v2.json)、[整机 NXWCS 审计](../../build/v5-engine-cutaway-mk610-type28-final/assembly/mk610-final-nxwcs-audit-v2.json)和[V5 回归](../../build/v5-engine-cutaway-mk610-type28-final/assembly/mk610-final-v5-audit-v2.json)记录回读结果。

资料依据见 [Olympus 593 Mk 610 公开资料汇编](../../docs/olympus-593-mk610-sources.md)。模型补入 5 根进气空心支板、6 根中间机匣翼形支板、5 个轴承环示意、双附件箱和 P3 防冰管；燃烧室为内外火焰筒，扩压器为外壳/阶梯内锥/10 片空心叶片，并带 LP 轴检测环。HP/LP 涡轮冷却孔分别切在一片代表叶片上（18/8 个），HP 静子槽在一片代表叶片上切 21 个，未复制到整圈每片叶片。材料使用显示色区分，不是实际 NX 材料牌号赋值。

Type 28 双喷管包含主喷管分瓣、双铲斗、支承销/作动件。公开包络 2800×1550 mm、Ground21=21°、Supersonic0=0°；反推铲斗“闭合”有来源描述，但角度未知，ReverseProposal 的 60°只作提案。各 PRT 是静态状态，没有运动仿真。轴向站位、内部半径、叶型、作动几何均为 **CAD_PROPOSAL**。4039 mm 是核心法兰到法兰长度，7112 mm 是整机安装长度；当前核心/加力显示段 5900 mm。1212 mm 最大直径未作为内部壳半径；本 cutaway 的 455 mm 壳半径是适配短舱窗口的提案。

旧版 37 实体通用展示根仍在 [Concorde_V5_Planar_EngineCutaway_NXWCS.prt](../../build/v5-engine-cutaway-v5/assembly/Concorde_V5_Planar_EngineCutaway_NXWCS.prt)，其级数、8 个燃烧筒和尺寸全部是旧 `engine_visual.json` 的 CAD_PROPOSAL，不代表 Mk 610。
