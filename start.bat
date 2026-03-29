@echo off
echo.
echo  ===========================================
echo    StockSage AI  v1.0.0
echo    XGBoost · Ollama · Upstox · Streamlit
echo  ===========================================
echo.

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Download from https://python.org
    pause
    exit /b 1
)

if not exist venv (
    echo [INFO] Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

echo [INFO] Installing dependencies...
pip install -r requirements.txt -q

echo.
echo [INFO] Launching StockSage AI at http://localhost:8501
echo.

streamlit run app.py
pause
