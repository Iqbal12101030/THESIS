@echo off
cd /d "%~dp0"
set PY=python
where py >nul 2>nul
if not errorlevel 1 set PY=py -3
%PY% -m unittest discover -s tests -p "test_cem2d*.py" -v
pause
