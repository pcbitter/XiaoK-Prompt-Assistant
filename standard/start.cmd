@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "P=.venv\Scripts\python.exe"
if exist "%P%" goto check
py -3 -m venv .venv || python -m venv .venv || goto fail
:check
"%P%" -c "import sys,struct;assert sys.version_info >= (3,11) and struct.calcsize('P')==8" || goto fail
"%P%" -c "import numpy,PIL,onnxruntime" 2>nul && goto model
"%P%" -m pip install --no-cache-dir -r requirements.txt && goto model
echo Trying CPU runtime...
"%P%" -m pip uninstall -y onnxruntime-directml
"%P%" -m pip install --no-cache-dir -r requirements-cpu.txt || goto fail
:model
"%P%" -B download_model.py || goto fail
"%P%" -B app.py || goto fail
exit /b 0
:fail
echo Check Python 3.11-3.14 x64, network and model files. See README.md.
pause
exit /b 1
