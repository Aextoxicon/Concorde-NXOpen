# 当前窗口与 MCP · KB-11

`PARTIAL` Siemens NX MCP 1.30.0 + NX 2606.6001：桥接器标记该版本未全面测试。模型在屏幕上可见不代表允许修改。不要代替用户切换面板的 Auto、Ask me first 或 Allow agent to change。权限不足就停下，不能改用另一路径绕过。

1. 使用可用的 MCP 客户端查询 `nx_get_status`。核对 `interactive`、`session_id`、`work`、`display`、路径、部件 ID、单位、modified 和 engineer_busy。多个工作对象用 `nx_list_parts` 和显式 `part` 消歧。工作件与显示件不一致时先确认用户要改的对象。没有 MCP 工具时说明缺失，不擅自改宿主配置。
2. 先 `nx_find_tools` → `nx_get_tool_schemas`，以实时 schema 为准；按需通过 `nx_invoke_read` 或 `nx_invoke` 调用。文件操作限定在桥接器允许的工作区，不将临时预览引用误保存到正式装配。除非用户明确要求，测试只在授权测试件上进行，不保存。
3. 每次写前重新核对工作件和选择目标。写请求使用唯一 operation_id，发送后按 `mutation_outcome` 判断未开始、已提交、回滚或未知。超时查 `nx_get_operation` 和当前模型，再决定是否可重试。切换部件、人工编辑或改变拓扑后重新获取引用，尤其是面和边。
4. 实测链：`nx_create_spline` 五条开放三次样条 → `nx_create_loft(solid=false)` → 读取片体面引用 → `nx_create_thicken(offset1=1,offset2=-1)` → `nx_create_primitive` 圆柱 subtract 指定目标 → 在新孔壁查上边缘 → `nx_create_blend` → 用 `nx_get_feature` 读实际偏置表达式后 `nx_edit_feature` 改为 ±1.5。实测孔与圆角保留，不能硬编码旧会话 ID、表达式编号或尺寸。
5. 回读 `nx_get_model_summary`、`nx_list_objects`、`nx_get_feature`、`nx_measure_bounds(precision=exact)`，实体再用 `nx_measure_mass`。看父子依赖、实体类型、孔壁半径、错误和警告。默认快速包围盒可能显著偏大。孔识别 `through=null` 不能当识别器确认贯通。

实测失败：样条定义字段被拒绝，隐藏片体遇部分加载，见 `failures.md`。实时插入独立组件成功过，但完整装配约束和实时高级曲面仍未系统验证。
