@echo off
echo ============================================
echo   PharmaCare - Pharmacy Management System
echo ============================================
echo.
echo Initializing database...
py -3 database.py
echo.
echo Starting server at http://127.0.0.1:5000
echo Press CTRL+C to stop.
echo.
py -3 app.py
pause
