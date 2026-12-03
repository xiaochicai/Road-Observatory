@echo off
cd /d "%~dp0"
set "PLATFORM_PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%PLATFORM_PYTHON%" set "PLATFORM_PYTHON=%~dp0..\..\Platform\.venv\Scripts\python.exe"
if not exist "%PLATFORM_PYTHON%" (
    echo Python environment missing. Follow the setup steps in Platform\README.md.
    exit /b 1
)
"%PLATFORM_PYTHON%" "%~dp0launch.py"
if errorlevel 1 pause
