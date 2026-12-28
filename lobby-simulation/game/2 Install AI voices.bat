@echo off
setlocal
cd /d "%~dp0"
title Check-in game - AI voices
if not exist .venv echo  First run "1 Install.bat". & pause & exit /b 1
echo.
echo  This downloads the free Kazakh speech models and the graphics card software.
echo  About 10 GB of internet traffic, and about 12 GB on this disk.
echo  The voice model may be used for study and research, not for business.
echo.
pause
set UV_CACHE_DIR=%~dp0tools\cache
set HF_HOME=%~dp0models\hub
set HF_HUB_DISABLE_SYMLINKS_WARNING=1
rem Windows sometimes locks a new small program file for a moment, so every step is tried again
if not exist tools\tmp mkdir tools\tmp
set TMP=%~dp0tools\tmp
set TEMP=%~dp0tools\tmp
set UV_CONCURRENT_INSTALLS=1
set TRY=0
:step1
set /a TRY+=1
echo  Step 1 of 3: graphics card software, try %TRY% of 15
tools\uv.exe pip install --python .venv\Scripts\python.exe --torch-backend=auto torch==2.16.0 torchaudio==2.11.1 && goto step1done
if %TRY% GEQ 15 goto bad
timeout /t 5 /nobreak >nul
goto step1
:step1done
set TRY=0
:step2
set /a TRY+=1
echo  Step 2 of 3: speech programs, try %TRY% of 15
tools\uv.exe pip install --python .venv\Scripts\python.exe omnivoice==0.2.1 transformers==5.27.1 accelerate==1.16.0 faster-whisper==1.2.1 ctranslate2==4.9.5 nvidia-cublas-cu12==12.9.2.10 && goto step2done
if %TRY% GEQ 15 goto bad
timeout /t 5 /nobreak >nul
goto step2
:step2done
echo  Step 3 of 3: Kazakh speech models, about 6 GB
.venv\Scripts\python.exe get_voices.py || goto bad
echo.
echo  Done. Now open "3 Start game.bat".
pause
exit /b 0
:bad
echo.
echo  Something went wrong. Run this file again: it continues where it stopped.
pause
exit /b 1
