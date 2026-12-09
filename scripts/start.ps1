$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Starting StockPilot (this may take a few minutes the first time)..." -ForegroundColor Cyan
docker compose up -d --build

Write-Host "Waiting for the backend to become ready..." -ForegroundColor Cyan
for ($i = 0; $i -lt 90; $i++) {
    try {
        $response = Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:8000/health/ready" -TimeoutSec 3
        if ($response.StatusCode -eq 200) { break }
    } catch {
        Start-Sleep -Seconds 2
    }
}

Write-Host "Applying database updates..." -ForegroundColor Cyan
docker compose exec -T web python manage.py migrate --noinput

Write-Host "Preparing demo data..." -ForegroundColor Cyan
docker compose exec -T web python manage.py seed_demo

Write-Host ""
Write-Host "StockPilot is ready." -ForegroundColor Green
Write-Host "Open: http://localhost:5173" -ForegroundColor Green
Write-Host "Login: demo@example.com / Str0ngPass!123" -ForegroundColor Green
Start-Process "http://localhost:5173"
