@echo off
setlocal
cd /d "%~dp0"
title Check-in game - keep this window open
if not exist .venv echo  First run "1 Install.bat". & pause & exit /b 1
set HF_HOME=%~dp0models\hub
set HF_HUB_OFFLINE=1
set PYTHONUTF8=1
set MODE=--cards
if exist models\stt_kk\tokenizer.json set MODE=
start "" /b cmd /c "timeout /t 3 >nul & start http://localhost:8080"
.venv\Scripts\python.exe server.py %MODE%
pause
