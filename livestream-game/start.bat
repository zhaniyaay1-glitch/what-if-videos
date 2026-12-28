@echo off
chcp 65001 >nul
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js is needed. Install the LTS version from https://nodejs.org and open this file again.
  pause
  exit /b 1
)
if not exist node_modules (
  echo First start: preparing the game, about a minute...
  call npm install --omit=dev --ignore-scripts
  if errorlevel 1 (
    echo Could not download the parts. Check the internet connection and open this file again.
    pause
    exit /b 1
  )
)
node server.js
pause
