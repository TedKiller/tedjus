param(
  [switch]$Antigravity,
  [switch]$Claude,
  [switch]$All,
  [switch]$SkipCommunityMcps,
  [switch]$SkipTests,
  [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

$PyCmd = $null
foreach ($cand in @("python", "py")) {
  $found = Get-Command $cand -ErrorAction SilentlyContinue
  if ($found -and $found.Source -notmatch "WindowsApps") {
    $PyCmd = $found.Source
    break
  }
}
if (-not $PyCmd) {
  Write-Error "Python >= 3.10 não encontrado no PATH."
  exit 1
}

$ArgsList = @((Join-Path $ScriptDir "install.py"))
if ($Antigravity) { $ArgsList += "--antigravity" }
elseif ($Claude) { $ArgsList += "--claude" }
elseif ($All) { $ArgsList += "--all" }
if ($SkipCommunityMcps) { $ArgsList += "--skip-community-mcps" }
if ($SkipTests) { $ArgsList += "--skip-tests" }
if ($DryRun) { $ArgsList += "--dry-run" }

& $PyCmd @ArgsList
exit $LASTEXITCODE
