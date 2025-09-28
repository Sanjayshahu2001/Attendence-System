#!/bin/bash

echo "Starting Employee Attendance System..."
echo

# Check Python installation
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed or not in PATH"
    echo "Please install Python 3.8+ and try again"
    exit 1
fi

python3 --version

# Check MongoDB connection
echo
echo "Checking MongoDB connection..."
if ! mongosh --eval "db.runCommand('ping')" &> /dev/null; then
    echo "MongoDB is not running"
    echo "Please start MongoDB service and try again"
    echo
    echo "To start MongoDB:"
    echo "  Ubuntu/Debian: sudo systemctl start mongod"
    echo "  macOS: brew services start mongodb/brew/mongodb-community"
    exit 1
fi

echo "MongoDB is running"

# Install dependencies
echo
echo "Installing Python dependencies..."
cd server
pip3 install -r requirements.txt

# Start the application
echo
echo "Starting the application..."
echo "The application will be available at: http://localhost:5000"
echo
echo "Press Ctrl+C to stop the application"
echo

python3 app.py
