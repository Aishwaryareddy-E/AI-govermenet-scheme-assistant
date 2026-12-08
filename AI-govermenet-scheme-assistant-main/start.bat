@echo off
REM Kills previous instances and starts both servers

echo Starting Government Scheme Chatbot...
echo.

REM Start Backend
echo [1/2] Starting FastAPI backend on port 8000...
start "Backend - FastAPI" cmd /k "cd /d %~dp0 && venv\Scripts\activate.bat && uvicorn src.api.main:app --host 0.0.0.0 --port 8000"

REM Wait for backend
timeout /t 8 /nobreak >nul

REM Start Frontend
echo [2/2] Starting Streamlit frontend on port 8501...
start "Frontend - Streamlit" cmd /k "cd /d %~dp0 && venv\Scripts\activate.bat && streamlit run app.py --server.port 8501"

echo.
echo ============================================
echo   Chatbot is starting!
echo   Open in browser: http://localhost:8501
echo ============================================
echo.
pause
