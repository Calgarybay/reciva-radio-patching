@echo off
REM Reciva Radio Patching Tool - Windows Wrapper
REM Runs the Python patching utility

setlocal enabledelayedexpansion

REM Try to find Python
for %%A in (python3.exe python.exe) do (
    for %%B in (%%A) do set "PYTHON=%%~$PATH:B"
    if defined PYTHON goto :found
)

echo Error: Python not found. Please install Python 3.6+
echo Download from: https://www.python.org/downloads/
exit /b 1

:found
"%PYTHON%" "%~dp0patch-tool.py" %*
