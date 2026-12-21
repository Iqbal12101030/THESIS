@echo off
cd /d "%~dp0"
py -3 -m src.cem2d_python.gui
if errorlevel 1 pause
