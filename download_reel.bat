@echo off
rem Copy an Instagram reel link, then double-click this file. (Or drag-run it and paste when asked.)
cd /d "%~dp0"
python tools\ig_download.py %*
echo.
pause
