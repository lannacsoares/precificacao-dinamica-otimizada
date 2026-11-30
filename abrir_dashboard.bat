@echo off
rem Abre o simulador e dashboard. Dois cliques e deixe a janela aberta.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" echo Nao achei o ambiente .venv nesta pasta. Veja o README. & pause & exit /b 1
if not "%~1"=="--sem-navegador" start "" /min cmd /c "ping -n 8 127.0.0.1 >nul & start http://127.0.0.1:8501"
echo.
echo Dashboard em http://127.0.0.1:8501
echo Deixe esta janela aberta durante a apresentacao. Para encerrar, feche a janela.
echo.
".venv\Scripts\python.exe" -m streamlit run app\simulador.py --server.headless true --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false
pause
