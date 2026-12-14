@echo off
setlocal
cd /d "%~dp0"
echo === Installing build tools ===
python -m pip install --upgrade pip pyinstaller openpyxl || goto :err
echo === Building MyInventory.exe ===
python -m PyInstaller --noconfirm --clean --noconsole --onefile --name MyInventory --icon assets\logo.ico ^
  --add-data "web;web" --add-data "assets;assets" --hidden-import openpyxl main.py || goto :err
set ISCC="%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist %ISCC% set ISCC="%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if exist %ISCC% (
  echo === Building installer ===
  %ISCC% installer.iss || goto :err
  echo.
  echo DONE: dist\MyInventory_Setup.exe  ^(installer^)  and  dist\MyInventory.exe  ^(portable^)
) else (
  echo.
  echo DONE: dist\MyInventory.exe
  echo For a Setup installer, install Inno Setup 6 from https://jrsoftware.org/isdl.php and run this file again.
)
pause & exit /b 0
:err
echo.
echo BUILD FAILED - see messages above.
pause & exit /b 1
