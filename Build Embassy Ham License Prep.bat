@echo off
title Build Embassy Ham License Prep
cd /d "%~dp0"
echo.
echo  ==== Building Embassy Ham License Prep.exe ====
echo.
where npm >nul 2>nul || (echo Node.js is not installed. Get the LTS version from https://nodejs.org, then run this again. & pause & exit /b 1)
echo [1/3] Downloading what the app needs (a few minutes the first time)...
call npm install --ignore-scripts --no-audit --no-fund
if errorlevel 1 (echo. & echo Download failed - check your internet connection and run this again. & pause & exit /b 1)
echo.
echo [2/3] Building the .exe (a few minutes)...
call npx electron-builder --win portable
if not exist "dist\Embassy Ham License Prep.exe" (echo. & echo The build failed - send Claude a screenshot of the red text above. & pause & exit /b 1)
copy /y "dist\Embassy Ham License Prep.exe" "Embassy Ham License Prep.exe" >nul
echo.
echo [3/3] Creating the desktop icon...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$app = (Get-Location).Path;" ^
  "$s = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Embassy Ham License Prep.lnk'));" ^
  "$s.TargetPath = Join-Path $app 'Embassy Ham License Prep.exe';" ^
  "$s.WorkingDirectory = $app;" ^
  "$s.IconLocation = (Join-Path $app 'assets\icon.ico') + ',0';" ^
  "$s.Description = 'Embassy Ham License Prep';" ^
  "$s.Save()"
echo.
echo  Done! "Embassy Ham License Prep.exe" is in this folder and the icon is on your desktop.
echo  Starting Embassy Ham License Prep...
start "" "Embassy Ham License Prep.exe"
timeout /t 4 >nul
