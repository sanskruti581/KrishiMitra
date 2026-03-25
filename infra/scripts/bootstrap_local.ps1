Param(
    [switch]$SkipDocker,
    [switch]$SkipBackendTests
)

$ErrorActionPreference = "Stop"

Write-Host "KrushiMitra local bootstrap starting..." -ForegroundColor Green

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created root .env from .env.example" -ForegroundColor Yellow
}

if (-not (Test-Path "backend\.env")) {
    Copy-Item "backend\.env.example" "backend\.env"
    Write-Host "Created backend .env from backend/.env.example" -ForegroundColor Yellow
}

if (-not $SkipDocker) {
    Write-Host "Starting Docker services..." -ForegroundColor Cyan
    docker compose up -d --build
}

Write-Host "Running Alembic migrations..." -ForegroundColor Cyan
Push-Location backend
try {
    python -m alembic upgrade head
}
finally {
    Pop-Location
}

Write-Host "Seeding demo data..." -ForegroundColor Cyan
python infra\scripts\seed_demo_data.py

if (-not $SkipBackendTests) {
    Write-Host "Running backend tests..." -ForegroundColor Cyan
    python -m pytest backend\app\tests
}

Write-Host "Bootstrap complete." -ForegroundColor Green
