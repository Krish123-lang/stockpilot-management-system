param(
    [Parameter(Mandatory = $true)]
    [string]$BackupFile
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path $BackupFile)) { throw "Backup file not found: $BackupFile" }

Write-Host "WARNING: this replaces all data in the current database." -ForegroundColor Yellow
$confirmation = Read-Host "Type YES to continue"
if ($confirmation -ne "YES") { Write-Host "Cancelled."; exit }

Write-Host "Restoring $BackupFile" -ForegroundColor Cyan
Get-Content $BackupFile | docker compose exec -T db psql -U stockpilot stockpilot
Write-Host "Restore complete." -ForegroundColor Green
