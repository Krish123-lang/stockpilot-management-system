$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$folder = Join-Path $PSScriptRoot "..\backups"
New-Item -ItemType Directory -Force $folder | Out-Null
$name = "stockpilot-$(Get-Date -Format yyyyMMdd-HHmmss).sql"
$path = Join-Path $folder $name

Write-Host "Backing up database to $path" -ForegroundColor Cyan
docker compose exec -T db pg_dump -U stockpilot stockpilot > $path
Write-Host "Backup complete: $path" -ForegroundColor Green
