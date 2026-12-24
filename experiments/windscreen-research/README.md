# Concorde 固定主风挡 · 外缘与面形初筛

研究流程：[航空资料](../../.agents/skills/aviation-research/SKILL.md) · [浏览器检索](../../.agents/skills/browser-research/SKILL.md) · [图像量测](../../.agents/skills/image-metrology/SKILL.md)

**结论：有理由试做下缘带折点的五边轮廓；还不能确定量产玻璃的曲率。** 已生成平面与浅曲两套独立整机外观候选；两者共用同一源码机体基线和机鼻接口，量产面形仍未知。本研究不改 V4.3 定版，也不把外部原图存入仓库。

## 证据与限制

| 来源 | 实际可见 | 使用限制 |
|---|---|---|
| [G-BOAC 拆换记录](https://www.heritageconcorde.com/g) | 拆下压框后的固定主风挡窗洞，下缘有方向变化；手持压框可对照 | 空窗洞不等于玻璃表面，未从其透视照片读毫米值 |
| [法国拆件介绍](https://aviation.paris/fr/module/xipblog/single?id=39&rewrite=pare-brise-concorde&page_type=post) · [正反视图 1](https://aviation.paris/img/cms/200528_pare-brise_Concorde_1.jpg) / [2](https://aviation.paris/img/cms/200528_pare-brise_Concorde_2.jpg) / [铭牌](https://aviation.paris/img/cms/200528_pare-brise_Concorde_3.jpg) | 作者称为罩下副驾驶主风挡；同一拆件的两个方向均可见下缘转折、小圆角和边框，铭牌有 Triplex 字样 | 未核到装机号和适用版次；两图不是两架飞机。测的是总成外缘，不是净透光区 |
| [F-BTSD 正视照片](https://www.heritageconcorde.com/f-btsd-213) · [原图](https://static.wixstatic.com/media/b9d472_1e5fd78e2392424184938408b7a16682.jpg) | 640×960 图，画面左、右上外角约 (177,183)、(466,187)，下外角约 (120,271)、(523,276)，中缝约 29–30 px | 雨刷、鼻唇和视角影响下缘；角点手读误差上部约 2–3 px、下部约 4–8 px。不是正交投影 |
| [G-BOAD 侧视图集](https://www.heritageconcorde.com/g-boad-210) | 800×423 侧照中的主风挡仅约 18 px 宽 | 可判前后位置与侧窗顺序，不能分辨毫米级曲率 |
| [G-BOAC 维修笔记](https://www.heritageconcorde.com/project-flagship-notes) / [玻璃分类](https://www.heritageconcorde.com/concorde-fuselage-windows) | 曲面外罩与主风挡分别记录 | 不能把 visor 曲率转给主风挡；研发平板试件也不能证明量产玻璃为平面 |
| [Triplex R. W. Wright 论文](https://archive.org/details/DTIC_ADA032141)：[pp.44–45](https://archive.org/download/DTIC_ADA032141/page/n48.jpg)、[Fig.16–17](https://archive.org/download/DTIC_ADA032141/page/n66.jpg) | 制造商按 A 前风挡、B 侧窗/D.V.、C 遮罩分组；“two curved, four flat”明确指六片 visor。前风挡使用 TEN-TWENTY/HYVIZ 夹层方案，给出开发与投产叙述 | 原扫描截面是 laminate/edge build-up，不是全局面形图；没有主风挡曲率半径，且未明说主片是平板 |
| [Mott 1973 平风挡试验](https://archive.org/download/DTIC_ADA395461/DTIC_ADA395461_djvu.txt) | 夹边平面板鸟撞试验与 Concorde 风挡研发相关；后续 HSA 试件为约25×19 in 圆角矩形，不带加热层/防碎盾，且不符飞机光学标准 | 证明研发使用平板试件，不证明量产主风挡外表面为平面 |

**绝对尺度有一条条件性锚点。** [Bonhams Lot 413](https://cars.bonhams.com/auction/11090/lot/413/a-concorde-cockpit-window-panel/) 的 Triplex P/N 66.915.018.00 与 Aviation Paris 拆件铭牌图读数相符；Bonhams 将其标为 124 cm wide。文章将拆件称为遮罩下、副驾驶前的右主风挡，因此可把 124 cm 试作这个 P/N 单件的总成外廓跨度候选。边界方向、含框与否、同序号/构型均未确认，不能当净透光宽或精确尺度。若暂把 1240 mm 直接对应到单片 E–C 横向下缘弦，折点沿弦约 523–545 mm、弦外偏约 68–73 mm；这是可复核的 `CAD_PROPOSAL` 条件试算，不是边界实测毫米值。

这个直接映射还**不通过一致性检查**：单片 1240 mm 会给出两片共 2480 mm；而 V4.3 参数在 Z=7800 的整机局部宽为 2380 mm，F-BTSD 正视图早前粗读的两片总下宽/当地外宽约 138/180=0.77，对应约 1830 mm。该矛盾可能来自“wide”的方向/框边定义、不同图像的透视、局部宽度估计或不匹配的机件构型；尚不能选择其中一项。因此 124 cm 只保留为范围/尺度候选，不能据此认定 E–C 实长。Historics Lot 081 的 95×80 cm 是两段式整套，方向/范围不明；SMG 915-010 无尺寸，冰雹试件不是已确认同型。这些线索不能互换，见[`来源索引补记`](../../docs/sources.md)。

## 1. 下缘投影量测

原图 1200×579，第二张水平翻转。左上角为原点，沿 x=385…811 的 427 列取灰度低于阈值的最下方像素，避开两端圆角。对同一批点拟合直线和连续折线 `y=a+bx+c·max(0,x−k)`，折点 k 在 450…739 像素间网格搜索。RMS 为纵向残差，不是垂直于边的距离。

| 阈值 220 | 单直线 RMS | 折线 RMS | 转折点（px） | 投影转角 |
|---|---:|---:|---:|---:|
| 图 1 | 7.59 px | 0.40 px | (557,495) | 13.09° |
| 图 2，已翻转 | 7.94 px | 0.43 px | (560,492) | 13.36° |

阈值 210、220、230、240 下，图 1 折点 x=557–558，图 2 为 559–560。高阈值可能把阴影算进去，不能声称绝对位置具有亚像素精度。折线明显优于一根直线，不排除转折附近有平滑圆角。**约 13° 是边的方向变化，不是两块玻璃的夹角，也不是曲率。**

## 2. 已有模型的几何对照

读取 NX 导出的左右主片二进制 STL，按各版 XZ 轮廓顶点平均位置取外侧最高交点，以三角形重心坐标插值。X 向取中心 ±220 mm，Z 向取 ±110 mm。两版测点随各自轮廓改变，并非同一物理截面。

| 版本 | X 投影跨距 | 三维弦长 | Y 向中点偏差 | 中点到空间弦线垂距 | Z 向截面垂距 |
|---|---:|---:|---:|---:|---:|
| V5.0 | 440 | 456.92 | ≈0 | ≈0 | ≈0 |
| V5.1 | 440 | 462.30 | 5.32 | 5.06 | 0.40 |

单位 mm。网格横向 Y 偏差与 V5.1 的 NX 射线结果约差 0.002 mm。两个截面有弓高并不足以分类主曲率，也不代表实际原件。F-BTSD 图上双片总上宽/总下宽约 289/403≈0.72；V5.0 与 V5.1 外框设计比例约 0.71 和 0.72，两者都说得通。按约 400 px 对应约 1.8 m 粗估，5 mm 位移即使完全投影到画面也只有约 1 px；边缘定位误差已超过这一量级。这个估算针对轮廓，不是反射的光学放大率。

## 3. 反射对照与下一步

脚本对同一个 440×300 mm 局部使用正交视线和距顶点 1200 mm、间距 80 mm 的虚拟方格，按理想镜面反射计算平面、凸圆柱面和凸球面三个案例。后两者横向设弓高 5 mm，半径 4842.5 mm，**仅是控制变量**。这个视角下反射线仍可接近直线，网格间距却会变；不能只凭“线看着直”判断平面。实机图上未找到位置已知、可确认是反射而非透射的长直标靶，无法据此反演半径或给出置信区间。

最有价值的新增资料是同一片裸露主风挡的两张不同机位斜视图，包含已知间距的直线标靶及其倒影、相机标定和窗框尺度；或能辨识内外表面的侧缘测量。先用窗框匹配相机，再用未参与拟合的反射图检验候选。未获得这些条件前，建议把平面作为简化基线、微曲作为外观备选，不指定量产半径。

## 4. 比例尺实验：能量什么？

已知长度除以对应像素数得到局部 mm/px；只有等比例投影或经过度量校正的平面，才能把它直接用于别的方向。参考边与目标边即使在同一玻璃平面内，斜看也会产生不同的缩短比例。

- **已知答案**：从 V5.0 右主片外表面网格提取四角。沿 Z 正投影，以模型下边实长 794.18 mm 作唯一标尺；上边估长偏高 2.95%，外侧偏低 27.69%，内侧偏低 39.74%。这是模型实验，不是实机尺寸。斜边三维长度包含 Z 分量，不能直接按 XY 长度缩放。
- **两图对照**：对上述拆件正反照提取外缘，第二幅翻转。以各直边拟合线的交点代替圆角。上边 AB 两端建立相似变换，再以 ABCE 四点建立单应变换。用没有直接参与配准的下缘折点 D 比较图 1 到图 2 的预测。灰度阈值 220 时误差 27.60 → 3.11 px；四档阈值下分别为 23.63–27.60 与 3.11–12.51 px。D 与相邻角共享拟合边，非独立实测点。两面边框、阴影及透视均可能有差异。该实验只做图像间配准，未恢复真实比例和曲率。
- **可作外观试设的无量纲数据**：以照片中的下边两端 E、C 作弦，量 D 在 E→C 方向的投影位置和到弦线的垂距。阈值 220 两图分别为 43.43%、43.88% 和 5.69%、5.84%；所有阈值下约 42.2%–43.9% 和 5.45%–5.85%。这是照片总成外缘的投影，不是玻璃面弓高。虽然同 P/N 目录给 124 cm，但尚未核对这个尺寸对应 E–C、最大包络还是另一个边，故不作为已标定像素比例。
- **下次拍摄**：在窗框平面内摆放已知长宽的矩形标板，标出四角和额外检验点；先校正镜头，再以四个已知平面坐标做度量校正。要测出平面深度，另拍已知基线的斜视图、侧缘带尺照或标靶反射，不能从正视轮廓直接求得。

## 5. 共投影轮廓的面形候选

[`pane_geometry.py`](../../scripts/v5_windscreen/pane_geometry.py) 保存两图轮廓五点均值和候选参数；[`surface_candidates.py`](../../scripts/v5_windscreen/surface_candidates.py) 生成图。候选保持**同一正投影边界**，仅在深度方向改变弓高：平面、X 向单曲 2/5/10 mm、双曲 5×2/5 mm。曲率半径用弦高公式计算，是候选的等效半径，不是实机拟合值。

| 候选 | 假定弦宽 | 弓高 | X 向近似半径 |
|---|---:|---:|---:|
| 平面 | 1240 mm 条件值 | 0 | 未知/无穷 |
| 单曲 | 同上 | 2 mm | 96.1 m |
| 单曲 | 同上 | 5 mm | 38.4 m |
| 单曲 | 同上 | 10 mm | 19.2 m |

Y/Z 向的双曲候选半径见 `candidates.json`。这些候选的 1240 mm 都依赖未确认的 E–C 方向假设；应先以同 P/N 实物边界测量或已知尺寸标板约束尺寸。浅弓高在当前两张外观照片中不可可靠辨别，暂不选择“真实曲率”。

## 6. NX 回读候选面

[`build_nx_candidates.py`](../../scripts/v5_windscreen/build_nx_candidates.py) 复用同一归一五边边界，建立六个 NX Through Curves 中面，再用 NX `Thicken` 单侧生成 10 mm pane solid。对称 ±5 mm 输入在该面上失败；经受控试验，`FirstOffset=0, SecondOffset=10, ReverseDirection=True` 可生成实体，向机舱侧加厚。[`audit_nx_candidates.py`](../../scripts/v5_windscreen/audit_nx_candidates.py) 在独立会话回读，检查 X/Z 投影、弓高、片体和实体。六个候选 X 向弓高与输入差均小于 0.00002 mm，Z 向差最大约 0.0034 mm；中面投影包围盒尺寸最大差约 0.162 mm。沿全局 Y 射线抽样的厚度差均在 0.2 mm 内；这不替代全域法向厚度扫描。

六种独立候选只用于面形参数敏感性；它们本身不等于整机。另有两套 V5.2 主片假设已装入完整外观整机，见下节。

本机 NX 2606 第二进程全厚化候选：[`SurfaceCandidateComparison.prt`](../../build/wind-nx-solids/assembly/SurfaceCandidateComparison.prt)、[NX 回读](../../build/wind-nx-solids/assembly/nx-audit.json) 和[实际网格对照](../../build/wind-nx-solids/nx-surface-candidates.png)。每件含一片隐藏母面和一件 10 mm 实体；同平面边界的NX插值尺寸差约0.162 mm。

## 7. V5.2 整机外观集成

### 尺度提案

整机候选没有把 Bonhams 的 124 cm 直接当成单片 E–C 下缘弦。当前 850 mm 弦宽是另一个、仍为 `CAD_PROPOSAL` 的像素比例情景：F-BTSD 正视图粗读两片总下宽 138 px、同高当地外宽 180 px、中柱约 9 px；单片比例为 `(138−9)/(2×180)=0.3583`。乘 V4.3 在 Z=7800 的外宽 2380 mm 得 853 mm，取整试设 850 mm。约 740–980 mm 的粗敏感区间来自角点/当地宽度的手读误差及站位变化；不是统计置信区间，也没有相机度量校正。124 cm 的测量方向、含框范围仍未知，不能与这个正视宽度等同。

### NX 输出与回读

- [Concorde_V5_Planar.prt](../../build/v5-integrated-planar/assembly/Concorde_V5_Planar.prt) · [planar audit](../../build/v5-integrated-planar/assembly/v5-audit-nested.json)
- [Concorde_V5_Curved5.prt](../../build/v5-integrated-curved/assembly/Concorde_V5_Curved5.prt) · [curved audit](../../build/v5-integrated-curved/assembly/v5-audit-nested.json)
- [same-camera comparison](../../build/v5-main-variants-final.png)

两版根装配各含 9 个顶层组件、255 个实体实例、248 个实体体、49 种被引用 PRT，第二个 NX 会话回读未加载件为 0。AftFuselage、窗框、玻璃、Droop 与 Deck 的位置均按同一 WCS 建立；Droop/Deck 纵缝约 4 mm，Deck/Aft 为端面接触。V5.2 曲面主片的局部拱高约 4.874 mm；平面主片对五个外缘点的最佳拟合平面残差最大约 20.67 mm。主片 10 mm、侧片 8 mm 都是图形简化值，未代表 Triplex 完整层合厚度。

V5 Deck 是带窗座的**实心外观段**，玻璃嵌在凹座中，窗片不是贯通客舱的压力壳开口；整机不包含可信驾驶舱内腔、密封/紧固件或压力舱验证。整机审计检查了组件引用、窗座射线、框/玻璃间距和 V5 关键接口；不能把它作为适航或量产结构验证。平面/浅曲差异仍是外观假设，未证明原机选用了哪一种。

## 复现

需要 Python、NumPy、Pillow 及微软雅黑。将上述两张拆件原图按顺序放在本地 `1.jpg`、`2.jpg`，使用已导出的 `build/nose5`、`build/nose51b` 网格及 V5.1 审计报告。输出必须是新目录。

```powershell
python scripts/v5_windscreen/study.py <照片目录> build/wind-study-new
python scripts/v5_windscreen/scale.py <照片目录> build/scale-study-new
python scripts/v5_windscreen/surface_candidates.py --out build/wind-candidates-new
$d = Join-Path $PWD 'build/wind-nx-solids-new/assembly'
if (Test-Path (Split-Path $d)) { throw 'Choose a fresh directory' }
$nx = Join-Path $env:UGII_BASE_DIR 'NXBIN/run_journal.exe'
& $nx -nx (Resolve-Path scripts/v5_windscreen/build_nx_candidates.py).Path -args $d
& $nx -nx (Resolve-Path scripts/v5_windscreen/export_nx_candidates.py).Path -args (Join-Path $d 'SurfaceCandidateComparison.prt')
& $nx -nx (Resolve-Path scripts/v5_windscreen/audit_nx_candidates.py).Path -args (Join-Path $d 'SurfaceCandidateComparison.prt')
```

前三者分别输出 `comparison.png` / `results.json`、`scale.png` / `scale.json` 和候选图 / `candidates.json`。NX 命令输出六个单件候选及装配、网格和 `nx-audit.json`。所有输出都要求新目录。图像角点为手工/阈值拟合，不是自动相机标定；演示图只含计算结果。
