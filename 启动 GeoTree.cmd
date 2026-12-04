@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Starting GeoTree...
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Please install Python or add it to PATH.
  pause
  exit /b 1
)
python -X utf8 "%~dp0scripts\start_geotree.py"
if errorlevel 1 (
  echo.
  echo GeoTree could not start. See the message above.
  pause
  exit /b 1
)
echo GeoTree is ready. You may close this window.
ping 127.0.0.1 -n 4 >nul
exit /b 0
