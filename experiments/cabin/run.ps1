[CmdletBinding()]
param(
    [string]$NxRoot = $env:UGII_BASE_DIR,
    [string]$OutputDir = (Join-Path $PSScriptRoot '../../build/cabin-detail'),
    [switch]$Mesh,
    [switch]$PortFit
)
$ErrorActionPreference = 'Stop'
$nx = (Resolve-Path -LiteralPath (Join-Path $NxRoot 'NXBIN/run_journal.exe')).Path
$out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDir)
if (Test-Path -LiteralPath $out) { throw 'Please choose a new -OutputDir.' }
$pilot = Join-Path $out 'window-build'
& (Join-Path $PSScriptRoot '../windows/run.ps1') -NxRoot $NxRoot -OutputDir $pilot
$source = Join-Path $pilot 'assembly'
$dest = Join-Path $out 'assembly'
$variant = if ($PortFit) { 'port-fit' } else { $null }
$options = @()
if ($variant) { $options += $variant }
foreach ($stage in 'L','R','rows','shell','doors','assembly') {
    & $nx -nx (Join-Path $PSScriptRoot 'cabin.py') -args $source $dest $stage @options
    if ($LASTEXITCODE) { throw "Cabin stage failed: $stage" }
}
$mode = if ($Mesh) { 'mesh' } else { 'verify' }
& $nx -nx (Join-Path $PSScriptRoot 'inspect_cabin.py') -args $dest $mode @options
if ($LASTEXITCODE -or !(Test-Path (Join-Path $out 'audit.json'))) { throw 'Cabin audit failed' }
if ($PortFit) { Write-Output (Join-Path $dest 'Concorde_PortFit.prt') }
else { Write-Output (Join-Path $dest 'Concorde_Cabin.prt') }
