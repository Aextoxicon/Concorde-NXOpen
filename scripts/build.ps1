[CmdletBinding()]
param(
    [string]$NxRoot = $env:UGII_BASE_DIR,
    [string]$OutputDir = (Join-Path $PSScriptRoot '../build'),
    [switch]$Package
)
$ErrorActionPreference = 'Stop'
if (!$NxRoot) { throw 'Set UGII_BASE_DIR or supply -NxRoot pointing to the NX installation.' }
$nx = (Resolve-Path -LiteralPath (Join-Path $NxRoot 'NXBIN/run_journal.exe')).Path
$root = Split-Path -Parent $PSScriptRoot
$out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDir)
if (Test-Path -LiteralPath $out) {
    if (!(Test-Path -LiteralPath $out -PathType Container) -or (Get-ChildItem -LiteralPath $out -Force)) {
        throw 'Choose a new or empty -OutputDir; no files have been removed.'
    }
}
foreach ($stage in 'build','verify') {
    & $nx -nx (Join-Path $root "src/$stage.py") -args $out
    if ($LASTEXITCODE -ne 0) { throw "NX $stage failed: $LASTEXITCODE" }
    if (@(Get-ChildItem -LiteralPath $out -Filter '*.prt' -File).Count -ne 15) { throw 'Expected 15 PRT files' }
}
$report = Join-Path $out 'verification.json'
if (!(Test-Path -LiteralPath $report -PathType Leaf)) { throw 'No verification report' }
if ($Package) {
    $files = @(Get-ChildItem -LiteralPath $out -Filter '*.prt' -File | Select-Object -ExpandProperty FullName)
    Compress-Archive -LiteralPath ($files + @($report)) -DestinationPath (Join-Path $out 'Concorde_V4_3.zip')
}
Write-Output (Join-Path $out 'Concorde_V4_3.prt')
