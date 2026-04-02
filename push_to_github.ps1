# Install Git and push to GitHub

# 1. Install Git using winget
Write-Host "Installing Git for Windows..." -ForegroundColor Green
winget install --id Git.Git -e --accept-source-agreements
Write-Host "Git installation complete!" -ForegroundColor Green

# 2. Refresh PATH
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

# 3. Navigate to project
cd "C:\Users\ACER\Downloads\CURATER\curate-ai"

# 4. Initialize git if needed
if (!(Test-Path .git)) {
    Write-Host "Initializing Git repository..." -ForegroundColor Cyan
    & "C:\Program Files\Git\bin\git.exe" init
}

# 5. Add remote if not exists
Write-Host "Setting up GitHub remote..." -ForegroundColor Cyan
& "C:\Program Files\Git\bin\git.exe" remote add origin https://github.com/neetish711/Curate-ai.git 2>$null

# 6. Configure Git user (one-time)
Write-Host "Configuring Git user..." -ForegroundColor Cyan
& "C:\Program Files\Git\bin\git.exe" config user.name "Your Name"
& "C:\Program Files\Git\bin\git.exe" config user.email "your.email@example.com"

# 7. Add all files
Write-Host "Staging all files..." -ForegroundColor Cyan
& "C:\Program Files\Git\bin\git.exe" add .

# 8. Create commit
Write-Host "Creating commit..." -ForegroundColor Cyan
& "C:\Program Files\Git\bin\git.exe" commit -m "Add production-grade multi-agent architecture with 6 agents, prompt manager, memory system, and admin panel"

# 9. Create main branch if it doesn't exist
Write-Host "Setting up main branch..." -ForegroundColor Cyan
& "C:\Program Files\Git\bin\git.exe" branch -M main

# 10. Push to GitHub
Write-Host "Pushing to GitHub..." -ForegroundColor Green
& "C:\Program Files\Git\bin\git.exe" push -u origin main

Write-Host "Success! Code pushed to GitHub!" -ForegroundColor Green
Write-Host "Repository: https://github.com/neetish711/Curate-ai" -ForegroundColor Yellow
