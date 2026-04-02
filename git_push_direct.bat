@echo off
REM Direct batch script to push to GitHub
setlocal enabledelayedexpansion

cd /d "C:\Users\ACER\Downloads\CURATER\curate-ai"

REM Set up credentials
"C:\Program Files\Git\cmd\git.exe" config --global credential.helper wincred >nul 2>&1

REM Try push with explicit output
echo Pushing to GitHub...
"C:\Program Files\Git\cmd\git.exe" push -u origin main --verbose

if !errorlevel! equ 0 (
    echo.
    echo Push completed successfully!
    "C:\Program Files\Git\cmd\git.exe" log -1 --pretty=format:"Commit: %%H%%nAuthor: %%an%%nMessage: %%s"
    echo.
    echo View at: https://github.com/neetish711/Curate-ai
) else (
    echo.
    echo Push encountered an error (code !errorlevel!)
    echo This might be because:
    echo - Authentication required: Create a Personal Access Token
    echo - Network issue: Check your internet connection
    echo - Branch protection: Repository requires review
)

endlocal
