#!/usr/bin/env powershell

$ErrorActionPreference = "Continue"
$git = "C:\Program Files\Git\cmd\git.exe"
$workdir = "C:\Users\ACER\Downloads\CURATER\curate-ai"

Write-Host "=== Git Push Status ===" -ForegroundColor Cyan
Write-Host "Working Directory: $workdir" -ForegroundColor Gray
Write-Host ""

# Change directory
Set-Location $workdir

# Show current status
Write-Host "Current branch:" -ForegroundColor Yellow
$output = & $git rev-parse --abbrev-ref HEAD 2>&1
Write-Host $output

Write-Host ""
Write-Host "Remote configuration:" -ForegroundColor Yellow
$output = & $git remote -v 2>&1
Write-Host $output

Write-Host ""
Write-Host "Attempting push to GitHub..." -ForegroundColor Yellow
Write-Host ""

# Attempt push with output capture
$output = & $git push -u origin main -v 2>&1
Write-Host "Push output:"
Write-Host $output -ForegroundColor Green

Write-Host ""
Write-Host "=== Verification ===" -ForegroundColor Cyan

# Check tracking branch
$output = & $git rev-parse --abbrev-ref --symbolic-full-name "@{u}" 2>&1
Write-Host "Tracking branch: $output"

# Check last commit
$output = & $git log -1 --oneline 2>&1
Write-Host "Last commit: $output"

Write-Host ""
Write-Host "Repository URL:"
Write-Host "https://github.com/neetish711/Curate-ai" -ForegroundColor Cyan

Write-Host ""
Write-Host "[OK] Script completed" -ForegroundColor Green
