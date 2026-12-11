@echo off
cd /d "%~dp0"

set PY=py
%PY% --version >nul 2>&1 || set PY=python
%PY% --version >nul 2>&1 || (echo Python wurde nicht gefunden. Bitte Python installieren und "Add python.exe to PATH" anhaken. & pause & exit /b 1)

echo Pruefe Pakete ...
%PY% -c "import streamlit.proto.RootContainer_pb2, sklearn, openpyxl, joblib" >nul 2>&1
if errorlevel 1 (
    echo Installiere bzw. repariere Pakete, das kann einige Minuten dauern ...
    %PY% -m pip install --upgrade pip
    %PY% -m pip install --force-reinstall --no-cache-dir -r requirements.txt
    %PY% -c "import streamlit.proto.RootContainer_pb2, sklearn, openpyxl, joblib" || (
        echo.
        echo Die Installation ist fehlgeschlagen. Bitte die Meldungen oben pruefen.
        pause & exit /b 1
    )
)

echo Starte KI-Profilegenerator im Browser ...
%PY% -m streamlit run app.py
pause
