@echo off
echo ============================================
echo   Government Scheme Chatbot - Setup
echo ============================================
echo.

REM Check Python
echo [1/5] Checking Python...
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python is not installed.
    echo Download from: https://www.python.org/downloads/
    echo IMPORTANT: Check "Add Python to PATH" during install.
    pause
    exit /b 1
)
python --version

echo.
echo [2/5] Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)

echo.
echo [3/5] Activating and installing dependencies...
call venv\Scripts\activate.bat
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install --no-deps sentence-transformers
pip install -r requirements.txt

echo.
echo [4/5] Creating .env file...
if not exist .env (
    echo GROQ_API_KEY=your_groq_api_key_here > .env
    echo Created .env file. Please edit it and add your Groq API key.
) else (
    echo .env file already exists.
)

echo.
echo [5/5] Building knowledge base...
python scripts\build_index.py

echo.
echo ============================================
echo   Setup complete!
echo ============================================
echo.
echo Now run start.bat to launch the chatbot.
pause