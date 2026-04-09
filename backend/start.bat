@echo off
REM Trading Platform Backend - Quick Start Script (Windows)
REM This script sets up and runs the trading platform backend

setlocal enabledelayedexpansion

echo.
echo 🚀 Trading Platform Backend - Quick Start
echo ==========================================
echo.

REM Check Python version
echo 📋 Checking Python version...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python not found. Please install Python 3.11+
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✓ Python %PYTHON_VERSION%
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)

echo.

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat
echo ✓ Virtual environment activated
echo.

REM Install dependencies
echo 📥 Installing dependencies...
python -m pip install --upgrade pip setuptools wheel >nul 2>&1
pip install -r requirements.txt >nul 2>&1
echo ✓ Dependencies installed
echo.

REM Check for .env file
if not exist ".env" (
    echo ⚙️  Creating .env file from template...
    copy .env.example .env >nul
    echo ⚠ .env file created. Please edit it with your configuration:
    echo   .env
    echo.
    echo ⚠ Key variables to configure:
    echo   - DATABASE_URL ^(PostgreSQL connection string^)
    echo   - REDIS_URL ^(Redis connection string^)
    echo   - CORS_ORIGINS ^(Allowed domains^)
    echo.
    set /p CONTINUE="Continue with development database? (y/n): "
    if /i "!CONTINUE!"=="y" (
        REM Set up for local development with SQLite
        (
            for /f "delims=" %%i in (.env.example) do (
                if "%%i"=="DATABASE_URL=postgresql://user:password@localhost:5432/trading_db" (
                    echo DATABASE_URL=sqlite:///./trading.db
                ) else (
                    echo %%i
                )
            )
        ) > .env.tmp
        move /y .env.tmp .env >nul
        echo ✓ Configured for local SQLite database
    )
) else (
    echo ✓ .env file exists
)

echo.
echo 🌐 Starting application...
echo ==========================================
echo.
echo ✓ Application ready!
echo.
echo API Documentation:
echo   📚 Swagger UI: http://localhost:8000/docs
echo   📖 ReDoc: http://localhost:8000/redoc
echo.
echo Health Check:
echo   🏥 http://localhost:8000/api/v1/health
echo.
echo Press Ctrl+C to stop the server
echo.

REM Run the application
python main.py

pause
