@echo off
setlocal
cd /d "%~dp0"
set PY=python
where py >nul 2>nul
if not errorlevel 1 set PY=py -3
%PY% -c "import numpy" >nul 2>nul
if errorlevel 1 (
    echo Installing NumPy, which makes BCEM run faster. This happens once and needs internet.
    %PY% -m pip install --disable-pip-version-check --only-binary :all: --retries 1 --timeout 15 numpy
    if errorlevel 1 echo NumPy could not be installed. BCEM still works with the same results, but runs are slower.
)
%PY% -m src.bcem.gui
if errorlevel 1 (
    echo.
    echo BCEM could not start. Install Python 3 with Tkinter.
    echo Ensure this file is inside the extracted BCEM project folder.
    pause
)
endlocal
