# Krishi Mitra - Start Server Script
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Krishi Mitra - Starting Server" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Activate virtual environment
if (Test-Path "venv\Scripts\Activate.ps1") {
    & "venv\Scripts\Activate.ps1"
    Write-Host "Virtual environment activated" -ForegroundColor Cyan
} else {
    Write-Host "Warning: Virtual environment not found!" -ForegroundColor Yellow
}

Write-Host ""

# Check if database exists
if (-not (Test-Path "db.sqlite3")) {
    Write-Host "Creating database and migrations..." -ForegroundColor Yellow
    python manage.py makemigrations
    python manage.py migrate
    Write-Host ""
    Write-Host "Database created successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next: Create a superuser with: python manage.py createsuperuser" -ForegroundColor Cyan
    Write-Host ""
}

# Check for issues
Write-Host "Checking for issues..." -ForegroundColor Yellow
python manage.py check
Write-Host ""

# Run server
Write-Host "Starting Django development server..." -ForegroundColor Green
Write-Host ""
Write-Host "Server will be available at: http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "Admin panel: http://127.0.0.1:8000/admin" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python manage.py runserver

