@echo off
setlocal
cd /d "%~dp0"
title Check-in game - install
echo.
echo  This installs the game program into this folder only: about 250 MB.
echo  Nothing else on the computer is changed. To remove it, delete this folder.
echo.
pause
if not exist tools mkdir tools
if exist tools\uv.exe goto have
echo  Downloading the installer tool uv 0.11.32 ...
curl.exe -L --fail -o tools\uv.zip https://github.com/astral-sh/uv/releases/download/0.11.32/uv-x86_64-pc-windows-msvc.zip || goto bad
certutil -hashfile tools\uv.zip SHA256 | findstr /i "acfde570451cfdb8689fa159a138ee805ba4e241c466432750302c86254b0984" >nul || goto tampered
tar.exe -xf tools\uv.zip -C tools || goto bad
del tools\uv.zip
:have
set UV_PYTHON_INSTALL_DIR=%~dp0tools\python
set UV_CACHE_DIR=%~dp0tools\cache
if not exist .venv tools\uv.exe venv .venv --python 3.12 --managed-python || goto bad
if not exist tools\tmp mkdir tools\tmp
set TMP=%~dp0tools\tmp
set TEMP=%~dp0tools\tmp
set UV_CONCURRENT_INSTALLS=1
set TRY=0
:again
set /a TRY+=1
tools\uv.exe pip install --python .venv\Scripts\python.exe anthropic==2.25.0 pydantic==2.14.4 cryptography==51.0.1 numpy==2.5.5 soundfile==0.14.0 && goto ready
if %TRY% GEQ 15 goto bad
timeout /t 5 /nobreak >nul
goto again
:ready
echo.
echo  Done. Now open "3 Start game.bat".
echo  For spoken talk with the AI characters, first run "2 Install AI voices.bat".
echo.
pause
exit /b 0
:tampered
del tools\uv.zip
echo  The downloaded file is not the expected one, so it was deleted. Nothing was installed.
pause
exit /b 1
:bad
echo.
echo  Something went wrong. Check the internet connection and try again.
pause
exit /b 1
