@echo off
REM Force push to GitHub with HTTPS
cd /d "C:\Users\ACER\Downloads\CURATER\curate-ai"

REM Set up HTTPS credential helper
"C:\Program Files\Git\cmd\git.exe" config --global credential.helper manager-core

REM Try to push
echo Attempting to push main branch to GitHub...
"C:\Program Files\Git\cmd\git.exe" push -u origin main

REM Check result
if %errorlevel% equ 0 (
    echo.
    echo ✓ Push successful!
    "C:\Program Files\Git\cmd\git.exe" log -1 --oneline
    echo.
    echo Repository: https://github.com/neetish711/Curate-ai
) else (
    echo.
    echo ✗ Push failed with error code %errorlevel%
    echo To complete the push manually:
    echo 1. Go to https://github.com/settings/tokens/new
    echo 2. Create a Personal Access Token with 'repo' scope
    echo 3. Run: git push -u origin main
    echo 4. When prompted, enter your GitHub username and paste the token as password
)

pause
