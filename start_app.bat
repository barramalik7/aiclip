@echo off
if not exist .venv (
    echo [ERROR] Virtual environment .venv not found.
    echo Please create it first using: python -m venv .venv
    pause
    exit /b
)

echo [INFO] Activating virtual environment...
call .venv\Scripts\activate.bat

echo [INFO] Moving to src directory...
cd src

echo [INFO] Starting Streamlit...
streamlit run app.py

pause
