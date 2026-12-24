@echo off
rem Builds "dist\A Night Among the Trees 3.exe". Needs Python 3.12 from python.org.
cd /d "%~dp0"
py -3.12 -m pip install -r requirements.txt || goto failed
py -3.12 -m unittest discover tests || goto failed
py -3.12 -m PyInstaller --noconfirm game.spec || goto failed
echo Done: dist\A Night Among the Trees 3.exe
pause
exit /b 0
:failed
echo The build stopped because of the error above.
pause
exit /b 1
