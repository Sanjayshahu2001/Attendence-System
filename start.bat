@echo off
echo Starting Employee Attendance System...
echo.
echo Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

echo.
echo Checking MongoDB connection...
mongosh --eval "db.runCommand('ping')" >nul 2>&1
if %errorlevel% neq 0 (
    echo MongoDB is not running
    echo Please start MongoDB service and try again
    echo.
    echo To start MongoDB on Windows:
    echo net start MongoDB
    pause
    exit /b 1
)

echo.
echo Installing Python dependencies...
cd server
pip install -r requirements.txt

echo.
echo Starting the application...
echo The application will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the application
echo.
python app.py

pause
