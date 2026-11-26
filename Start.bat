@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Utiliser le paquet autonome des Releases ou preparer Python selon README.md.
 pause
 exit /b 1
)
.venv\Scripts\python.exe launch.py
