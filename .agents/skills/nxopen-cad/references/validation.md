# 几何检查、截图诊断与版本管理 · KB-09/10/12

## 检查顺序

1. `INPUT_ERROR`：单位、有限数、必填项、ID 唯一性、截面顺序、轮廓闭合、版本和来源。未知值不变成零。
2. `ENVIRONMENT_ERROR` / `SESSION_ERROR`：许可证、绑定、会话、工作与显示部件、加载状态。先排除部分加载和旧会话。
3. `API_ERROR` / `REBUILD_ERROR`：核查提交回执、特征类型、父子关系、抑制、警告和更新错误。脚本退出码只是证据之一。
4. `REFERENCE_ERROR`：对比保存引用与重开后实际路径、子件数量、坐标和未加载数。
5. `GEOMETRY_ERROR`：核对实体/片体、面/边、体积、面积、关键截面、极值和对称性。片体不能以体积验收。保存后独立复测，出现差异按字段或接口报告旧值、新值、公差、原因、批准状态。

## 干涉和连续性（已实测部分）

`part.AnalysisManager.CreateSimpleInterferenceObject()`，显式设 `InterferenceType = t.InterferenceMethod.InterferenceSolid`，两侧 `SetValue(occurrence_body, None, N.Point3d(0.,0.,0.))`，调用 `PerformCheck()` 后销毁检查对象。按当前枚举分别登记 NoInterference、OnlyEdgesOrFacesInterfere、InterferenceExists、CanNotPerformCheck。不能把无法判断当作无干涉。小装配应覆盖 n(n-1)/2 对；大型装配可先以含安全余量的包围盒筛选。

- G0：两侧外边界双向取样，比对最近距离，另测接口内部。NX `uf.Eval.Initialize`、`AskLimits`、`EvaluateUnitVectors`；用 `uf.Modeling.AskMinimumDist(tag,0,0,[0.,0.,0.],1,point)` 测到裁切后几何。记录原始距离和位置。面内 UV 网格须排除裁切域外点。
- G1：以 `AskFaceParm` 和 `AskFaceProps(...)[5]` 获取匹配点两侧法向；统一法向方向，点积限制到 [-1,1] 再 acos，报告角度峰值及位置。不要将安装面天然夹角混同为连续蒙皮折角。
- 台阶：端面贴合也可能有外缘内缩。沿指定截面和方向比较外轮廓，标明采样线；两点的结果不是整圈公差。
- `PARTIAL`：采样不能证明全域连续。G2 需比较相同切向的法曲率、曲率梳或等效指标；单面、斑马纹或 G1 均不足以证明 G2。

## 截图与三视图

先核对图像翻转、鼻尾端点、是否含探针、坐标朝向、标注比例和像素分辨率。扫描可能有不同的横纵比例。使用回读实例投影，保留采样行、误差与另一半翼交叉检查。图像拟合不是独立实机测量。遇到截图白缝，先比较部件姿态，再做同视角分色、遮挡和仅主体投影，最后在 NX 原生边上加密复测。不要按一张截图直接补面。

## 可复现性（PROPOSAL）

脚本、参数和测试用例文本化；几何包、软件版本、构建记录、输入及依赖哈希同版本归档。普通回归不得覆盖基线。无 NX 的离线校验不替代 NX 重开；只有从干净目录生成所有依赖并通过回读，才能称为纯源码复现。未经许可不提交、推送或上传文件。
