@echo off
setlocal
cd /d "%~dp0"
echo ===== MyInventory v2.5 build =====
echo [1/3] Installing build tools...
python -m pip install -r requirements-build.txt || goto :err
echo [2/3] Building MyInventory.exe...
python -m PyInstaller --noconfirm --clean --noconsole --onefile --name MyInventory --icon assets\logo.ico ^
  --add-data "web;web" --add-data "assets;assets" --hidden-import openpyxl --hidden-import defusedxml main.py || goto :err
set ISCC="%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist %ISCC% set ISCC="%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist %ISCC% set ISCC="%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if exist %ISCC% (
  echo [3/3] Building installer...
  %ISCC% installer.iss || goto :err
  echo.
  echo DONE.  Give people:  dist\MyInventory_Setup_v2.5.exe
  echo        ^(portable copy without installing: dist\MyInventory.exe^)
) else (
  echo.
  echo MyInventory.exe is ready in dist\ but the SETUP INSTALLER was not built.
  echo Install "Inno Setup 6" from https://jrsoftware.org/isdl.php and run this file again.
)
pause & exit /b 0
:err
echo.
echo BUILD FAILED - see the messages above.
pause & exit /b 1
