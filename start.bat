@echo off
cd /d "%~dp0"

rem Python finden (py-Launcher oder python)
set PY=py
%PY% --version >nul 2>&1 || set PY=python
%PY% --version >nul 2>&1 || (echo Python wurde nicht gefunden. Bitte Python installieren und "Add python.exe to PATH" anhaken. & pause & exit /b 1)

rem Eigene Paketumgebung im Programmordner (kurze Pfade, keine Konflikte)
if not exist ".venv\Scripts\python.exe" (
    echo Lege Paketumgebung .venv an ...
    %PY% -m venv .venv || (echo Anlegen der Umgebung fehlgeschlagen. & pause & exit /b 1)
)
set VPY=.venv\Scripts\python.exe

echo Pruefe Pakete ...
%VPY% -c "import streamlit.proto.RootContainer_pb2, sklearn, openpyxl, joblib" >nul 2>&1
if errorlevel 1 (
    echo Installiere Pakete, das kann einige Minuten dauern ...
    %VPY% -m pip install --upgrade pip
    %VPY% -m pip install -r requirements.txt
    %VPY% -c "import streamlit.proto.RootContainer_pb2, sklearn, openpyxl, joblib" || (
        echo.
        echo Die Installation ist fehlgeschlagen. Bitte die Meldungen oben pruefen.
        pause & exit /b 1
    )
)

echo Starte KI-Profilegenerator im Browser ...
%VPY% -m streamlit run app.py
pause
