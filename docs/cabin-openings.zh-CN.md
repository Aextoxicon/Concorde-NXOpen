# 协和式客机舱门与舷窗：哪些尺寸可以确认？

[English](cabin-openings.md) · [项目首页](../README.zh-CN.md) · [几何验收](validation.md)

**资料核查 · 2026-12-22**。以下研究不改变 V4.3 默认外形。除特别说明外，尺寸均为毫米，按宽×高排列。L/R 指面向机头的左/右舷，1/2/3 是本文的前、中、后位置代号，不是厂家框号。

## 左前门：已有直接标注的纵向距离

[STBA / ICAA 法国分会《Les passerelles》1986 年 12 月版，印刷第 119 页、PDF 第 120 页](https://www.stac.aviation-civile.gouv.fr/sites/default/files/passerelles.pdf#page=120)，**Famille F4 → CONCORDE** 行只列左 1 门。2026-12-22 对扫描页逐页复核确认：该表没有中门/后门轴线行，CONCORDE 行只有 N°1 门（0.76 × 1.68 m），C=12.65 m、E=1.68 m、门槛 4.47–4.97 m、O=NC。下表按扫描页列标题和页脚定义抄录。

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

[BAC 与 Sud-Aviation 1967 年 7 月 28 日基本型规格](https://www.jellybooks.com/cloud_reader/excerpts/cUj2tDXjFNaa3oi2uL7S2PpL/bwells/streamer/xhtml/part1.xhtml)描述 132 座布局。其 Cabin Access Doors 明确规定左侧前客舱门 FR13–15、中客舱门 FR38–40，右侧上层货舱门 FR79–81；左右 Type III 出口 FR49–50，左右 Type I 出口 FR70–72。其 *Doors And Emergency Exits (Clear Opening)* 表另列 I 型应急出口 610×1219、III 型 510×915、上行李门 762×1524、下行李门 838×990。这些框号带是新确认的 FACT，但不是门中心站位或毫米型值，仅适用 1967 基本型，不能直接映射成量产几何坐标。[Heritage Concorde 量产型表](https://www.heritageconcorde.com/airframe-dimensions)只给服务门通用尺寸。右中门宽差异保留，不替用户选定。乘客门高 1670、1676、1680 分别来自不同资料，均未定义为门板表面展开弧长。

## 三视图与实验模型的差别

[BEA 附录 1 三视图](https://bea.aero/fileadmin/documents/docspa/2000/f-sc000725a/pdf/appendix1p.pdf)没有站位网格。在原始 1043×1425 位图中，61.66 m 尺寸线两端位于横列 65.5、1018.5。按 `d=(u−65.5)×61660/953` 估读三个**实线**门符号。下表从尺寸线左界起算，不是实机站位表。

| 门符号 | 中心列 u | 图上约距（m） | 实验版 Z（m） |
|---|---:|---:|---:|
| 前 | 254 | 12.2 | 14.9 |
| 中 | 470.5 | 26.2 | 28.1 |
| 后 | 751 | 44.4 | 47.1 |

若中心读数偏差 ±1.5 像素、两端各 ±1 像素，仅这一项约影响 ±0.16 m，未覆盖图纸变形和基准差异。前门到中门、中门到后门的间距在图上约 14.0、18.1 m，在试件为 13.2、19.0 m。整体平移无法同时对齐两段。不能为配平差值直接加上探针长度。

图中窗带中心从门符号下沿起算，约处在前门高度的 71%、中门的 58%。原试排两处都是 41%，把投影高改为 1490 mm 后均约 46%。这只能提示相对布局问题，不能反推地板高度。镜像门布局、门槛和试排站位都是建模假设，不是厂家实测值。

### 可选驾驶舱玻璃

[机鼻抬起的 G-BOAE](https://www.heritageconcorde.com/g-boae-212)显示透明罩后方紧接两扇短侧窗。模型以机鼻和前门作比例参照，结合 [BEA 三视图](https://bea.aero/fileadmin/documents/docspa/2000/f-sc000725a/pdf/appendix1p.pdf)估算分格，不作原厂站位。外罩六片与[罩内两片主风挡](https://www.heritageconcorde.com/concorde-fuselage-windows)不同；后者未建。生成器已移除旧版顶部片体。

## 舷窗及待补证据

1967 规格 *Passenger Cabin Windows* 的结构孔宽 122、高 180，左 53、右 52，另预留左 1、右 2。[早期双语资料](https://www.cia.gov/readingroom/docs/CIA-RDP80-00247A004200400001-9.pdf#page=6)写每侧 45，法文 55 cm、英文 21.5 in（546.1 mm）。可视区不等于结构孔；[厨房和盥洗室的堵板](https://www.heritageconcorde.com/concorde-fuselage-windows)、门上观察窗也须分开。试验采用的 550 mm 节距及 21+32、21+31 分组并非已核实的量产窗位表。

仍缺目标机号的安装站位、水线和地板基准、门槛偏距、外框轮廓、铰链轴、圆角、出口认证类型及实际堵窗位置。[机身结构说明](https://www.heritageconcorde.com/airframe-structure)给出的是舱段范围，不等于门框号。[科学博物馆 CONC/A/02/072](https://collection.sciencemuseumgroup.org.uk/documents/aa110141291/drawing-entitled-installation-of-passenger-and-service-doors)只核到 002 原型机馆藏目录，未取得图纸。[Internet Archive 维修手册合集](https://archive.org/details/mm_CHAP27)含一份第三方 Concorde ATA 06 *Dimensions and Areas* 扫描件，标注 EFFECTIVITY: ALL；其中有区域参考，但没有正式的 frame-to-datum 换算表，合集也没有 ATA 52/53 章节。来源及复用权利不明，只作检索线索，不作为获授权的工程输入；本仓库不含扫描件，也不采用手册数值。

## 下一轮优先搜索

按以下顺序找原始、获准且确实适用于目标构型的资料；搜索条目和目录本身不算取得型值。

1. **生产机框号到飞机基准的转换。** 先查清框号体系、机鼻/探针基准及 X 轴方向。可点验 [CONC/B/03/018 基准面图](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110142705)和 [CONC/B/03/081 框位图](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110142768)，二者均属 002 原型档案，使用前必须核实量产适用性。继续找具名量产构型的获授权 ATA 06/通用尺寸资料；上文 Internet Archive 第三方扫描没有所需换算表。不得以平均框距乘框号造坐标。
2. **舱门包边与门板安装几何。** 申请查看 **CONC/A/02/071–072、/076–077** 等相关图纸的原件图像、版本及适用范围。它们是 002 原型图纸线索，可解释净口、蒙皮切口、门板轮廓、铰链轴与开启运动，但不等于量产机实装。继续查获准的 ATA 52 和量产适用性表。
3. **地板/水线与门槛。** **CONC/B/03/029** 可作原型客舱地板线索；另需寻找量产型地板/水线剖面或获准 ATA 53 资料，并为任何地面门槛高度注明起落架和载荷状态。登机桥门槛离地高不能直接变成机身 Y。
4. **装机窗列和出口表。** 查具体机号有效的舱内布置、窗孔/堵板清单及 ATA 56/52 或航空公司构型页；分别统计预留孔、已装堵板、普通舷窗、前门观察窗和后服务门。认证出口类型须由批准的出口布置表证明，不能只凭“可撤离”。

**1972 年规格潜在线索：**[迈阿密大学特藏目录](https://atom.library.miami.edu/asm0341-id330961-id332162-id332251-id332610-id332612)列有一件题为 *Technical Specification: Concorde*、日期为 1972 年的单件档案，归在 Pan Am 的 Supersonic Transport 子系列。该条目没有正文、版本、机型或数字副本信息，因此尚不能认定它就是标准版规格或适用于量产机。[Pan Am 父档案目录](https://atom.library.miami.edu/asm0341)标明开放查阅但存放在异地；应询问馆方该文件是否对应 TRAC 27132，以及查阅/复制条件。这只是目录线索，不是工程证据。

**已查过：**1967 基本型规格、STBA/ICAA 登机桥表、BEA 附录 1、Heritage 机体/舱门/舷窗页面；Science Museum 目录确认有若干相关原图，但未获得图纸内容。Internet Archive 合集中确有 ATA 06 章节，但没有 frame-to-datum 表，亦没有 ATA 52/53；来源及复用权利不明，不能作为获授权的量产几何来源。

**筛除：**还发现 RAeS 托管的 1970 RAE TR 70173 扫描；其正文标明 **“RESTRICTED - COMMERCIAL - IN - CONFIDENCE”**。除非权利人另行澄清，本项目不抄录、不发布、不用其数字建模。本页及数据集均不引用其中的站位表数据。

## 本轮检索补充 · 2026-12-22

[MSL/0245/09 官方档案详情](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110136075)明确说明：这是 BAC 于 1967 年制作的 CX/65 **预生产型机身站位图**，内容为不同纵向位置的机身截面形状。这个详情页比旧的藏品总览更明确，但仍无站位坐标表。详情页的“下载详情”入口返回科学博物馆错误页；没有取得图纸图像。

新核实了两项 Fig. 9-3 目录记录及另一张地板图：

- [CONC/B/03/081，Fig. 9-3](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110142768)，档案日期范围 1964–1969，属于 002 原型机档案；摘要栏为空。[CONC/A/05/F2/39](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110141684)是同名、不同图纸系列的单件记录，系列时间范围 1961–1974，也没有图纸内容摘要。这两项不是两套独立的几何证据。
- [CONC/B/03/088，Fig. 9-13](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110142775)是单独的 *Cabin floor geometry, seat rail diagram* 条目，属于 CONC/B/03 的 1964–1968 档案和 Concorde 002 原型机档案。摘要栏为空。这不同于 [CONC/B/03/029 prototype Fig. 2-3](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110142716)；两份目录均未提供地板高度或几何数值。

重新获取并核对 [FAA 型号合格证数据表 A45EU Rev.3](https://openairdocs.org/files/sha256/17/79/177963dee43f80c66871a17db65bb548ab0b3fadce18d695651c2c4eecbf600f)第 4 页。它定义了**位于 Fuselage Station XA.0 前 8.333 英尺的重心竖直 datum**，并列出 C0/前缘及 rigging point C 相对该 datum 的距离。但表内没有给 XA.0 到机鼻/探针的关系，也未把基本型 FR 框号转换成量产机的纵向站位。仅凭这些 datum 数据仍不能定位门的毫米坐标。

另一个搜索命中指向 Internet Archive `ata-27` 目录下名为 `ATA 06.pdf` 的文件；其机型/效用未核实，与下文已核实的 mm_CHAP27 合集分开处理。engineering.com 的 CH06 下载返回 403，也没有确认 Concorde 适用性；仍属未核验搜索命中。

[法国国家档案馆复制规则](https://www.archives-nationales.culture.gouv.fr/quelles-sont-les-modalites-de-reproduction-et-de-reutilisation)指出，大多数已开放档案可现场或远程复制（脆弱材料除外）；受限文件需另行获准。[虚拟阅览室指南](https://www.archives-nationales.culture.gouv.fr/methodologie-de-recherche-en-salle-de-lecture-virtuelle)要求用完整 archival *cote* 定位和申请条目。这给出合法的申请路径，但 **TRAC 27128 / 27132 单件的可阅性、费用与交付格式尚未核实**。

另直接检查了[《Air International》1976年2月 “Concorde … Cleared for Service” 图片索引](https://aviadejavu.ru/Site/Arts/Art65455.htm)。页面把 G-BOAC 标为 production-standard aircraft，且一张侧/俯/前视图说明其为标准生产构型；图像没有框号网格、比例标注或数值尺寸，只可作定性布局参照。该杂志图像权利不明确，未保存到仓库；未下载博客宣传的整本杂志扫描件。

针对 Concorde 搜索架距/门锁词句时，另出现 Cranfield 1967 年 *Aeroplane design studies* 误命中。该文档研究的是一般运输机方案 GP63/GP65，**不是 Concorde**；其资料库明确要求获得许可后方可下载/转发。没有下载原文，也没有把搜索摘要里的架距/门数据登记为 Concorde 事实。

RAeS 目录确认其 2009 年 147 页“additional conference material”含多篇材料。搜索索引出现一张机身前段框/站位表摘要，但同一 PDF 也包含明确标有“RESTRICTED - COMMERCIAL - IN - CONFIDENCE”的 RAE TR 70173。现有页面无法确认该表所在页、许可和构型适用性，因此并回 PS-44 受限线索处理；未转录或采用任何数值，直接下载也未完成。

**下一步最具体的档案请求：**请 SMG 提供 MSL/0245/09、CONC/B/03/018、/081、CONC/A/05/F2/39 和 CONC/B/03/088 的复制件或扫描，并询问版次/效用范围及以扫描图还是型值表交付；明确目标为一架具名的量产 Concorde，另索取与该机型对应的 production frame-to-X datum 换算表。取得之前，站位毫米值、门槛相对水线高度和蒙皮切口外形仍保持未知。

另外两类档案比单纯三视图更值得追索，但目前仍只查到目录描述：

- [法国国家档案馆 19810617/36–37 目录](https://www.siv.archives-nationales.culture.gouv.fr/siv/rechercheconsultation/consultation/ir/pdfIR.action?irId=FRAN_IR_006463#2)列 **TRAC 27128**：BAC/Aérospatiale 面向 Air France 的技术规格（英文 414 页，1977 年 3 月）和标准版规格（英文 303 页，1973 年 7 月）。**TRAC 27129** 为双语 18 章技术通告和 TSF270 投入服务性能资料；**TRAC 27130** 为 1970 TSS standards。单件[19810617/40 目录](https://www.siv.archives-nationales.culture.gouv.fr/siv/rechercheconsultation/consultation/ir/pdfUD.action?irId=FRAN_IR_006463&udId=d_40)还列 **TRAC 27132** 标准版第二版（1972 年 11 月，293 页）和重量附件。**TRAC 27131** 是[1962 联合方案](https://francearchives.gouv.fr/en/facomponent/4cd553d88a5bf0645bdfc37a62ddb3eef0a83440)，含中程与远程构型、后续 1976/78 更新。法国档案主机本轮不可达，以上仍为目录，不是规格正文。
- 同一法国目录还列 **TRAC 28103**：Air France 于 1976 年 1 月编制的三页 *Technical data and general description of Concorde*。目前未找到数字副本或内容；只能作为待申请记录，不能当作新增尺寸来源。
- Aerospace Bristol 的[官方档案页](https://aerospacebristol.org/archives)说明阅览需预约、每次最多两小时。TNA Discovery 列有 [ET3/3/78](https://discovery.nationalarchives.gov.uk/details/r/fc680554-2986-4c54-ac48-9cecc7f28168)（1963–72 systems/structures、windows/seals，部分材料可能保密）、[ET3/3/81](https://discovery.nationalarchives.gov.uk/details/r/6d2823b6-88c2-44bc-bcd6-ed31e1a24070)（1964–76 structures/visors/windows）、[ET3/3/52](https://discovery.nationalarchives.gov.uk/details/r/b02f522a-72fc-4ff9-b08f-d58d592026bd)（1967–78 客舱规格及布置）。[PH1/C519C](https://discovery.nationalarchives.gov.uk/details/r/fc00de9a-6315-4d30-bb14-72a0ceb9be67)和 C519F 是 Concorde “01” 门结构照片/负片，属预生产视觉线索，不是量产尺寸图。查看与复制条件应先问持有人。
- BAE **ET2/CONC/3《Concorde Engineering Notes》** 在 [TNA Discovery 记录](https://discovery.nationalarchives.gov.uk/details/r/efded9c4-085e-446c-a177-9f09674e5693)中标为有数字扫描，但本轮网页返回 Restricted，扫描许可、取得方式和内容都未核实。

线索记录：[TRAC 27132 二版标准规格](https://www.siv.archives-nationales.culture.gouv.fr/siv/rechercheconsultation/consultation/ir/pdfUD.action?irId=FRAN_IR_006463&udId=d_40)、[TRAC 27135](https://www.siv.archives-nationales.culture.gouv.fr/siv/rechercheconsultation/consultation/ir/pdfUD.action?irId=FRAN_IR_006463&udId=d_43)、[TRAC 27136](https://www.siv.archives-nationales.culture.gouv.fr/siv/rechercheconsultation/consultation/ir/pdfUD.action?irId=FRAN_IR_006463&udId=d_44)，以及 [TRAC 27129](https://francearchives.gouv.fr/en/facomponent/4ef87d28aee137a51a22d9f7221331dc9f1d74d3)。BAC档案另见[ET3/3/78](https://discovery.nationalarchives.gov.uk/details/r/fc680554-2986-4c54-ac48-9cecc7f28168)、[ET3/3/81](https://discovery.nationalarchives.gov.uk/details/r/6d2823b6-88c2-44bc-bcd6-ed31e1a24070)、[ET3/3/52](https://discovery.nationalarchives.gov.uk/details/r/b02f522a-72fc-4ff9-b08f-d58d592026bd)、[PH1/C519C门结构底片](https://discovery.nationalarchives.gov.uk/details/r/fc00de9a-6315-4d30-bb14-72a0ceb9be67)、[ET2/CONC/3笔记](https://discovery.nationalarchives.gov.uk/details/r/efded9c4-085e-446c-a177-9f09674e5693)。以上都为查档线索，不等于图纸内容已取得。
