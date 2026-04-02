@echo off
REM Install Git and push to GitHub

echo Installing Git for Windows...
winget install --id Git.Git -e --accept-source-agreements

REM Wait for installation
timeout /t 5

cd /d C:\Users\ACER\Downloads\CURATER\curate-ai

echo.
echo Configuring Git...
"C:\Program Files\Git\bin\git.exe" config user.name "Developer"
"C:\Program Files\Git\bin\git.exe" config user.email "dev@example.com"

echo.
echo Initializing repository...
"C:\Program Files\Git\bin\git.exe" init

echo.
echo Adding remote...
"C:\Program Files\Git\bin\git.exe" remote add origin https://github.com/neetish711/Curate-ai.git

echo.
echo Staging files...
"C:\Program Files\Git\bin\git.exe" add .

echo.
echo Creating commit...
"C:\Program Files\Git\bin\git.exe" commit -m "Add production-grade multi-agent architecture: Router Agent + 5 Specialists, Prompt Manager (8 sections), Memory System, Admin Panel with LLM config"

echo.
echo Setting up main branch...
"C:\Program Files\Git\bin\git.exe" branch -M main

echo.
echo Pushing to GitHub...
"C:\Program Files\Git\bin\git.exe" push -u origin main

echo.
echo ========================================
echo Success! Code pushed to GitHub!
echo Repository: https://github.com/neetish711/Curate-ai
echo ========================================
pause
