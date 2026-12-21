@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -m src.cem2d_python.gui
) else (
    python -m src.cem2d_python.gui
)
if errorlevel 1 (
    echo.
    echo BCEM could not start. Install Python 3 with Tkinter.
    echo Ensure this file is inside the extracted BCEM project folder.
    pause
)
endlocal
