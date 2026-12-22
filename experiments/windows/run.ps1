[CmdletBinding()]
param(
    [string]$NxRoot = $env:UGII_BASE_DIR,
    [string]$OutputDir = (Join-Path $PSScriptRoot '../../build/windows-run'),
    [switch]$Mesh
)
$ErrorActionPreference = 'Stop'
$nx = (Resolve-Path -LiteralPath (Join-Path $NxRoot 'NXBIN/run_journal.exe')).Path
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDir)
if (Test-Path -LiteralPath $out) { throw 'Choose a new -OutputDir.' }
$base = Join-Path $out 'base'
$assembly = Join-Path $out 'assembly'
New-Item -ItemType Directory -Path $assembly | Out-Null
& (Join-Path $root 'scripts/build.ps1') -NxRoot $NxRoot -OutputDir $base
$shell = Join-Path $assembly 'CW_Fuselage.prt'
$main = Join-Path $assembly 'Concorde_Windows.prt'
$verify = Join-Path $PSScriptRoot 'check.py'
& $nx -nx (Join-Path $PSScriptRoot 'windows.py') -args (Join-Path $base 'C43_Fuselage.prt') $shell rows assembly
if ($LASTEXITCODE -or !(Test-Path $main)) { throw 'Window construction failed' }
& $nx -nx $verify -args $shell edit
if ($LASTEXITCODE) { throw 'Expression regression failed' }
$mode = if ($Mesh) { 'mesh' } else { 'verify' }
& $nx -nx $verify -args $main $mode
if ($LASTEXITCODE -or !(Test-Path (Join-Path $assembly 'windows.json'))) { throw 'Assembly verification failed' }
Write-Output $main
