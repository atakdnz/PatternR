@echo off
echo ========================================
echo DTD Texture Classifier - Setup Script
echo ========================================
echo.

echo [1/5] Checking prerequisites...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 16+ from https://nodejs.org/
    pause
    exit /b 1
)

echo Prerequisites OK!
echo.

echo [2/5] Installing Python dependencies...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)
echo.

echo [3/5] Downloading DTD dataset...
python download_dataset.py
if errorlevel 1 (
    echo ERROR: Failed to download dataset
    pause
    exit /b 1
)
echo.

echo [4/5] Training model (this may take 10-15 minutes)...
python train_model.py
if errorlevel 1 (
    echo ERROR: Failed to train model
    pause
    exit /b 1
)
cd ..
echo.

echo [5/5] Installing frontend dependencies...
cd frontend
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install frontend dependencies
    pause
    exit /b 1
)
cd ..
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the application:
echo 1. Open terminal 1 and run: cd backend ^&^& python app.py
echo 2. Open terminal 2 and run: cd frontend ^&^& npm start
echo.
echo Or use start.bat to launch both automatically
echo.
pause
