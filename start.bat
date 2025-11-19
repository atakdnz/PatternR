@echo off
echo Starting DTD Texture Classifier...
echo.
echo Backend will start on http://localhost:5000
echo Frontend will start on http://localhost:3000
echo.
echo Press Ctrl+C in each window to stop the servers
echo.

start "Backend Server" cmd /k "cd backend && python app.py"
timeout /t 3 /nobreak >nul
start "Frontend Server" cmd /k "cd frontend && npm start"

echo.
echo Both servers are starting in separate windows...
echo The app will open automatically in your browser
echo.
