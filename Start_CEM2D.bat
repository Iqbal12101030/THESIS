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
    echo CEM2D could not start. Python 3 with Tkinter is required.
    echo Try: python -m src.cem2d_python.gui
    pause
)
endlocal
