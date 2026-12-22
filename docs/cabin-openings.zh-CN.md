# 协和式客机舱门与舷窗：哪些尺寸可以确认？

[English](cabin-openings.md) · [项目首页](../README.zh-CN.md) · [几何验收](validation.md)

**资料核查 · 2026-12-22**。以下研究不改变 V4.3 默认外形。除特别说明外，尺寸均为毫米，按宽×高排列。L/R 指面向机头的左/右舷，1/2/3 是本文的前、中、后位置代号，不是厂家框号。

## 左前门：已有直接标注的纵向距离

[STBA / ICAA 法国分会《Les passerelles》1986 年 12 月版，印刷第 119 页、PDF 第 120 页](https://www.stac.aviation-civile.gouv.fr/sites/default/files/passerelles.pdf#page=120)，**Famille F4 → CONCORDE** 行只列左 1 门。下表按扫描页列标题和页脚定义抄录。

| 栏位 | 数值 | 含义 |
|---|---:|---|
| Dimensions | 760 × 1680 | 登机桥设计用门尺寸 |
| C | **12650** | 机鼻至舱门中心线的距离，不是铰链轴坐标 |
| E | 1680 | 开门后的总宽，恰好与该行门高数值相同 |
| 门槛 Mini / Maxi | 4470–4970 | 相对地面的高度范围，不是机体 Y 坐标 |

该表没有确认探针是否计入机鼻基准，也没有给出到 NX 原点的变换。试排 Z=14900 与 12650 相差 2250 mm，**不等于需要把门前移 2250 mm**。前、中乘客门离地高度相差 140 mm，也不能直接作为两个门槛在机体内的高度差。

## 门型与尺寸

[Heritage Concorde 舱门专题](https://www.heritageconcorde.com/concorde-fuselage-doors)描述两扇左侧乘客门、两扇对侧服务门、后部左右各一扇服务门。六门均可疏散，两扇前门各有观察窗。后服务门与[右侧上行李舱门](https://www.heritageconcorde.com/concorde-upper-baggage-compartment)是不同开口。可供疏散不等于已证实具体认证类别。

| 位置 | 用途 | 1967 基本型净开口 | 量产型汇编门尺寸 | 量产型汇编门槛离地高 |
|---|---|---:|---:|---:|
| 左前 L1 | 乘客门 | 762 × 1676 | 760 × 1670 | 4880 |
| 左中 L2 | 乘客门 | 762 × 1676 | 760 × 1670 | 4740 |
| 右前 R1 | 服务门 | 610 × 1219 | 610 × 1220 | 4880 |
| 右中 R2 | 服务门 | **762** × 1219 | **610** × 1220 | 4750 |
| 左后、右后 L3/R3 | 后服务门 | 尺寸表未逐门对应 | 仅有服务门通用尺寸 | 未单列 |

[BAC 与 Sud-Aviation 1967 年 7 月 28 日基本型规格](https://www.jellybooks.com/cloud_reader/excerpts/cUj2tDXjFNaa3oi2uL7S2PpL/bwells/streamer/xhtml/part1.xhtml)描述 132 座布局。其 *Doors And Emergency Exits (Clear Opening)* 还列出 I 型应急出口 610×1219、III 型 510×915、上行李门 762×1524、下行李门 838×990。[Heritage Concorde 量产型表](https://www.heritageconcorde.com/airframe-dimensions)只给服务门通用尺寸。右中门宽差异保留，不替用户选定。乘客门高 1670、1676、1680 分别来自不同资料，均未定义为门板表面展开弧长。

## 三视图与实验模型的差别

[BEA 附录 1 三视图](https://bea.aero/fileadmin/documents/docspa/2000/f-sc000725a/pdf/appendix1p.pdf)没有站位网格。在原始 1043×1425 位图中，61.66 m 尺寸线两端位于横列 65.5、1018.5。按 `d=(u−65.5)×61660/953` 估读三个**实线**门符号。下表从尺寸线左界起算，不是实机站位表。

| 门符号 | 中心列 u | 图上约距（m） | 实验版 Z（m） |
|---|---:|---:|---:|
| 前 | 254 | 12.2 | 14.9 |
| 中 | 470.5 | 26.2 | 28.1 |
| 后 | 751 | 44.4 | 47.1 |

若中心读数偏差 ±1.5 像素、两端各 ±1 像素，仅这一项约影响 ±0.16 m，未覆盖图纸变形和基准差异。前门到中门、中门到后门的间距在图上约 14.0、18.1 m，在试件为 13.2、19.0 m。整体平移无法同时对齐两段。不能为配平差值直接加上探针长度。

图中窗带中心从门符号下沿起算，约处在前门高度的 71%、中门的 58%。原试排两处都是 41%，把投影高改为 1490 mm 后均约 46%。这只能提示相对布局问题，不能反推地板高度。**1490 mm、门槛 Y=−105、净口 R112 及试排站位均属建模假设。**

## 舷窗及待补证据

1967 规格 *Passenger Cabin Windows* 的结构孔宽 122、高 180，左 53、右 52，另预留左 1、右 2。[早期双语资料](https://www.cia.gov/readingroom/docs/CIA-RDP80-00247A004200400001-9.pdf#page=6)写每侧 45，法文 55 cm、英文 21.5 in（546.1 mm）。可视区不等于结构孔；[厨房和盥洗室的堵板](https://www.heritageconcorde.com/concorde-fuselage-windows)、门上观察窗也须分开。试验采用的 550 mm 节距及 21+32、21+31 分组并非已核实的量产窗位表。

仍缺目标机号的安装站位、水线和地板基准、门槛偏距、外框轮廓、铰链轴、圆角、出口认证类型及实际堵窗位置。[机身结构说明](https://www.heritageconcorde.com/airframe-structure)给出的是舱段范围，不等于门框号。[科学博物馆 CONC/A/02/072](https://collection.sciencemuseumgroup.org.uk/documents/aa110141291/drawing-entitled-installation-of-passenger-and-service-doors)只核到 002 原型机馆藏目录，未取得图纸。[维修手册存档](https://archive.org/details/mm_CHAP27)仍是线索，未核到适用的 ATA 06/52/53/56 页。仓库仅提供引证，不分发第三方扫描件。
