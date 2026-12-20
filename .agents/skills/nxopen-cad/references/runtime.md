# NX 运行与接口探索 · KB-01/02

`VERIFIED` Windows、Designcenter NX 2606.6001、NXOpen Python。其他版本重新核对。先确认现有安装与授权，不自动改 PATH、许可证、用户目录或全局偏好。

## 独立进程

PowerShell 示例：`$skillRoot` 是本包绝对路径，`$part` 是已保存 PRT，`$report` 是新 JSON 路径。若 UGII_BASE_DIR 未设置，使用已确认的 NX 安装根目录，不假定固定盘符。

```powershell
$runner = Join-Path $env:UGII_BASE_DIR 'NXBIN\run_journal.exe'
$journal = Join-Path $skillRoot 'scripts\inspect_prt.py'
& $runner -nx $journal -args $part $report
if ($LASTEXITCODE -ne 0) { throw 'NX journal failed' }
```

批处理里 `NXOpen.Session.GetSession()` 是新的会话，不是桌面工作件。`Parts.Work` 初始可为空。明确 `OpenBaseDisplay`，读 `NumberUnloadedParts`，`Dispose()` 状态对象。新建用 `Parts.NewDisplay(新路径, NXOpen.Part.Units.Millimeters)`。在工作件创建截面前确认 Work 与目标相同。保存新装配时避免连带保存用户组件。进程退出成功并不保证建模合格。

本包只读检查脚本：只在独立批处理使用，拒绝已有报告；验证是否加载、递归读取叶组件、按装配实例测包围盒，列出抑制状态。没有执行强制重建、干涉或 G2 检查，不能替代完整回归。报告包含本机路径，发布前脱敏。

## 验证版本绑定

在同一 NX 版本的最小 Journal 中查 `type(obj)`、`dir(obj)`、`getattr(obj.method,'__doc__',None)`。内置函数的 `inspect.signature` 可能失败。只打印相关字段；查枚举后用小样验证。普通 Python 适合做 JSON、数值和网格分析，不能假定可直接加载 NXOpen。不能把另一语言示例逐字当成本机绑定。

`VERIFIED` 该版本坐标用 `NXOpen.Point3d(*map(float, xyz))`、`NXOpen.Vector3d(0.,0.,0.)`。毫米与米显式换算，不能凭文件名判断。`NXOpen.Utilities` 在本机直接导入失败；用生成的 Tag 在工作件 Curves 集合中查找，核查结果唯一。
