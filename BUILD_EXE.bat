@echo off
setlocal
cd /d "%~dp0"
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py -m PyInstaller --noconfirm --clean --onefile --windowed --name SteamDarkChecker steam_dark_checker.py
 echo.
 echo Executavel criado em: dist\SteamDarkChecker.exe
pause
