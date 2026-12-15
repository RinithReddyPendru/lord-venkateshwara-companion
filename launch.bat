@echo off
cd /d "%~dp0"
if exist "C:\Python314\pythonw.exe" (
    start "" "C:\Python314\pythonw.exe" main.py
) else (
    start "" pythonw main.py 2>nul || python main.py
)
exit
