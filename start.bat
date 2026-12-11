@echo off
cd /d "%~dp0"
echo Installiere/pruefe Pakete ...
py -m pip install -q -r requirements.txt 2>nul || python -m pip install -q -r requirements.txt
echo Starte KI-Profilegenerator im Browser ...
py -m streamlit run app.py 2>nul || python -m streamlit run app.py
pause
