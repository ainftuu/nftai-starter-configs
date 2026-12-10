<#
.SYNOPSIS
  NFTAI Quick Doctor for Windows PowerShell (includes UTF-8 no-BOM fixer for ~/.codex/config.toml).
.EXAMPLE
  .\scripts\doctor.ps1
  .\scripts\doctor.ps1 -Live
  .\scripts\doctor.ps1 -FixCodexBom
#>

[CmdletBinding()]
param(
    [switch]$Live,
    [switch]$FixCodexBom,
    [switch]$ExportRedacted
)

$ErrorActionPreference = "Stop"

# Optional pure PowerShell UTF-8 BOM fixer (works even if Python is not installed)
$codexCfg = Join-Path $env:USERPROFILE ".codex\config.toml"
if ($FixCodexBom -and (Test-Path $codexCfg)) {
    $bytes = [System.IO.File]::ReadAllBytes($codexCfg)
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) {
        Copy-Item $codexCfg "$codexCfg.bak" -Force
        [System.IO.File]::WriteAllBytes($codexCfg, $bytes[3..($bytes.Length - 1)])
        Write-Host "[OK  ] Stripped UTF-8 BOM from $codexCfg (backup: $codexCfg.bak)" -ForegroundColor Green
    } else {
        Write-Host "[OK  ] $codexCfg already has no UTF-8 BOM." -ForegroundColor Green
    }
}

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) { $python = Get-Command py -ErrorAction SilentlyContinue }

if ($python) {
    $argsList = @((Join-Path $PSScriptRoot "doctor.py"))
    if ($Live) { $argsList += "--live" }
    if ($FixCodexBom) { $argsList += "--fix-codex-bom" }
    if ($ExportRedacted) { $argsList += "--export-redacted" }
    & $python.Source @argsList
    exit $LASTEXITCODE
}

Write-Host "[WARN] Python not found; running basic PowerShell checks..." -ForegroundColor Yellow
foreach ($v in @("ANTHROPIC_BASE_URL", "OPENAI_BASE_URL", "GOOGLE_GEMINI_BASE_URL")) {
    $val = [Environment]::GetEnvironmentVariable($v)
    Write-Host ("  {0} = {1}" -f $v, $(if ($val) { $val } else { "(unset)" }))
}

if ($Live -and $env:NFTAI_API_KEY) {
    curl.exe --fail-with-body --max-time 20 -A "nftai-starter-doctor/1.0" `
      -H "Authorization: Bearer $env:NFTAI_API_KEY" `
      https://api.nftai.fun/v1/models
}
