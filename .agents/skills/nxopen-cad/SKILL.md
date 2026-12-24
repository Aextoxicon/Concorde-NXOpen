---
name: nxopen-cad
description: "用于 Siemens Designcenter NX / NXOpen Python Journal / Siemens NX MCP 的零件与装配建模、自由曲面、模型交换、故障排查、几何检查和防退化。适用于 Concorde 及其他 NX 项目，不用于一般 Python 或游戏任务。"
---

# NXOpen 建模与验证

先分清是咨询、只读检查、试验还是修改正式模型。咨询不自动建模。按任务从下表选择资料，路径相对本 Skill 目录，用文件读取工具按需读取。不要把示例尺寸、软件版本或历史测试结果当成当前状态。

| 要做什么 | 先读什么 |
|---|---|
| 批处理、Python 绑定、运行失败 | `references/runtime.md` |
| 实时操作用户当前 NX 窗口、MCP 能力或报错 | `references/live-mcp.md` |
| 样条、截面、放样、抽壳、裁切、整流 | `references/surfaces.md` |
| 装配、镜像、坐标转换、缺件、Parasolid | `references/assembly.md` |
| 几何验收、接缝、连续性、三视图、版本回归 | `references/validation.md` |
| 遇到报错或几何异常 | `references/failures.md`，按症状查 |
| Concorde 实例、历史指标或复现范围 | `references/concorde.md`，仅该案例需要 |
| 公开航空来源、机号/构型和证据分级 | `../aviation-research/SKILL.md` |
| Bing/网页/图片检索 | `../browser-research/SKILL.md` |
| 图片比例尺、透视校正、轮廓或曲率测量 | `../image-metrology/SKILL.md` |
| 批处理读回单件或装配 | 读 `scripts/inspect_prt.py` 后按 `references/runtime.md` 调用 |

## 执行规则

1. 确认目标文件、单位、坐标、构型、输出目录和在用文档。优先核对用户指定的正确基线。复杂生成与大规模验证默认使用独立 NXOpen 批处理；需要实时观看、读取当前装配或修改未保存内容时用已获授权的实时 MCP，不能用磁盘副本冒充当前会话。
2. 修改前简述特征顺序、依赖和验收指标。优先新版本、独立文件名、保留原件；不可替用户打开编辑授权、保存未确认改动或关闭用户文档。清理需明确授权、核对实际引用、排除在用文件并验证可恢复副本。
3. 按阶段回读。API 返回、特征生成、几何正确分开判断。先验证最小样件，再放大到整机。首次失败先定位，禁止原参数盲重试；写操作结果不明时先查询会话和产物。
4. 保存后在独立会话重新加载，核对缺件、实体/片体、特征状态、包络和关键接口。说明实测、失败、未测、残余风险以及应打开的主文件。只完成部分检查时不标为全面通过。
5. 图片驱动的形状先完成来源与投影评估。轮廓折点不等于表面曲率；无法区分平面和微曲面时保留独立候选。不得把当前可用的浏览器、个人路径或预建 CAD 当成 V4.3 源码构建依赖。

知识状态：`VERIFIED` 仅限指定环境及案例；`PARTIAL` 局部验证；`FAILED` 具体失败；`DOCUMENTED` 文档依据；`PROPOSAL` 待试；`DEPRECATED` 已替代。几何证据另用 `FACT / INFERENCE / CAD_PROPOSAL / UNKNOWN`，未知数保持 null；算法成功不提升尺寸可信度。
