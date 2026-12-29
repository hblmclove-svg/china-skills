@echo off
setlocal
cd /d "%~dp0"

REM china-publisher 起点批量上传入口（Windows）
REM 双击启动 GUI；带参数时转给 CLI，例如 start-qidian.bat check chapters

where py >nul 2>nul && set "PYEXE=py"
if not defined PYEXE where python >nul 2>nul && set "PYEXE=python"
if not defined PYEXE (
    echo [ERROR] Python not found. Install Python 3.10+ and check "Add to PATH".
    pause
    exit /b 1
)

%PYEXE% -c "import sys, tkinter; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python 3.10+ with tkinter is required.
    pause
    exit /b 1
)

%PYEXE% -c "import playwright" >nul 2>nul
if errorlevel 1 (
    echo [INFO] Installing dependencies...
    %PYEXE% -m pip install -r requirements.txt || exit /b 1
)
%PYEXE% -m playwright install chromium || exit /b 1

if "%~1"=="" (
    %PYEXE% qidian_gui.py
) else (
    %PYEXE% qidian_publisher.py %*
)
exit /b %errorlevel%
