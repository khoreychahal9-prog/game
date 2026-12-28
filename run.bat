
@echo off
setlocal
cd /d "%~dp0"

set "GAME=bin\ReactionGame-windows-x64.exe"

if not exist "%GAME%" (
    echo Game executable not found.
    pause
    exit /b 1
)

"%GAME%"
set "RESULT=%ERRORLEVEL%"

pause
exit /b %RESULT%
