@echo off
cd /d "%~dp0"
echo started > build-started.txt
echo Working folder: %CD%
set PYTHONUTF8=1
python -c "import sys" >nul 2>nul
if %errorlevel%==0 (set PY=python) else (set PY=py)
echo Using: %PY%
%PY% --version
echo.
echo Running build, output also saved to build-log.txt
%PY% build.py > build-log.txt 2>&1
set RESULT=%errorlevel%
type build-log.txt
echo.
echo Build finished with exit code %RESULT%
pause
