@echo off
setlocal
where py.exe >nul 2>nul
if errorlevel 1 (
    python.exe -X utf8 "%~dp0build.py" %*
) else (
    py.exe -3 -X utf8 "%~dp0build.py" %*
)
set "result=%errorlevel%"
if "%~1"=="" pause
exit /b %result%
