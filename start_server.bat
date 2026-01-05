@echo off
echo ========================================
echo   Krishi Mitra - Starting Server
echo ========================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if database exists
if not exist db.sqlite3 (
    echo Creating database and migrations...
    python manage.py makemigrations
    python manage.py migrate
    echo.
    echo Database created successfully!
    echo.
)

REM Run server
echo Starting Django development server...
echo.
echo Server will be available at: http://127.0.0.1:8000
echo Admin panel: http://127.0.0.1:8000/admin
echo.
echo Press Ctrl+C to stop the server
echo.
python manage.py runserver

pause

