@echo off
setlocal
title Check-in game - allow the VR headset
net session >nul 2>&1
if %errorlevel%==0 goto admin
echo.
echo  This lets your VR headset open the game on this computer.
echo  It allows only the game, only port 8443, only from your own home network.
echo  Windows now asks for permission: choose Yes.
echo.
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
exit /b
:admin
set EXE=
for /d %%d in ("%~dp0tools\python\cpython-3.12.*") do set "EXE=%%d\python.exe"
if not exist "%EXE%" echo  First run "1 Install.bat". & pause & exit /b 1
netsh advfirewall firewall delete rule name="Check-in VR game" >nul 2>&1
netsh advfirewall firewall add rule name="Check-in VR game" dir=in action=allow protocol=TCP localport=8443 remoteip=localsubnet profile=any program="%EXE%"
echo.
echo  Done. In the headset, open the address from the black game window.
echo  To undo this later, delete the rule "Check-in VR game" in Windows Defender Firewall.
echo.
pause
