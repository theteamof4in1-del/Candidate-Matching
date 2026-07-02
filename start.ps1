# AI Talent Match Engine — Complete Setup & Run Guide
# Run this script to set up and launch the entire platform

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AI Talent Match Engine — Setup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# ── 1. Install Python dependencies ─────────────────────────────────────────
Write-Host "[1/4] Installing Python dependencies..." -ForegroundColor Yellow
Set-Location "$PSScriptRoot\backend"
pip install -r requirements.txt --quiet
Write-Host "    ✅ Python dependencies installed" -ForegroundColor Green
Write-Host ""

# ── 2. Generate synthetic dataset ──────────────────────────────────────────
Write-Host "[2/4] Generating synthetic 100k candidate dataset..." -ForegroundColor Yellow
if (-Not (Test-Path "data\candidates.jsonl")) {
    python data\generate_dataset.py 100000
    Write-Host "    ✅ Dataset generated: data\candidates.jsonl" -ForegroundColor Green
} else {
    Write-Host "    ℹ️  Dataset already exists, skipping generation" -ForegroundColor Blue
}
Write-Host ""

# ── 3. Install frontend dependencies ───────────────────────────────────────
Write-Host "[3/4] Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location "$PSScriptRoot\frontend"
npm install --silent
Write-Host "    ✅ Frontend dependencies installed" -ForegroundColor Green
Write-Host ""

# ── 4. Launch both servers ─────────────────────────────────────────────────
Write-Host "[4/4] Starting servers..." -ForegroundColor Yellow
Write-Host ""
Write-Host "  📡 Backend API: http://localhost:8000" -ForegroundColor Cyan
Write-Host "  🌐 Frontend UI: http://localhost:5173" -ForegroundColor Cyan
Write-Host ""
Write-Host "  NOTE: First startup may take 3-5 minutes while the system" -ForegroundColor Yellow
Write-Host "        loads 100k candidates and builds FAISS + BM25 indexes." -ForegroundColor Yellow
Write-Host ""

# Start backend in background
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\backend'; uvicorn main:app --host 0.0.0.0 --port 8000 --reload" -WindowStyle Normal

# Wait a moment then open frontend
Start-Sleep -Seconds 3
Set-Location "$PSScriptRoot\frontend"
npm run dev
