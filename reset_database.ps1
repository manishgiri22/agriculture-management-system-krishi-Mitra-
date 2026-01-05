# Reset Database Script for Krishi Mitra
# This script will reset the database and migrations

Write-Host "=== Krishi Mitra Database Reset ===" -ForegroundColor Green
Write-Host ""

# Check if database exists
if (Test-Path db.sqlite3) {
    Write-Host "Stopping any Django processes..." -ForegroundColor Yellow
    Get-Process python -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "*python*" } | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
    
    Write-Host "Deleting database..." -ForegroundColor Yellow
    Remove-Item db.sqlite3 -Force -ErrorAction SilentlyContinue
    Write-Host "Database deleted." -ForegroundColor Green
} else {
    Write-Host "No database file found." -ForegroundColor Yellow
}

# Delete migration files (except __init__.py)
Write-Host "Deleting migration files..." -ForegroundColor Yellow
$migrationFiles = Get-ChildItem -Path . -Recurse -Filter "*.py" | Where-Object { 
    $_.Directory.Name -eq "migrations" -and $_.Name -ne "__init__.py" 
}

if ($migrationFiles) {
    $migrationFiles | Remove-Item -Force
    Write-Host "Migration files deleted." -ForegroundColor Green
} else {
    Write-Host "No migration files to delete." -ForegroundColor Yellow
}

# Create migrations
Write-Host ""
Write-Host "Creating migrations..." -ForegroundColor Yellow
python manage.py makemigrations

if ($LASTEXITCODE -eq 0) {
    Write-Host "Migrations created successfully." -ForegroundColor Green
    
    # Apply migrations
    Write-Host ""
    Write-Host "Applying migrations..." -ForegroundColor Yellow
    python manage.py migrate
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Migrations applied successfully." -ForegroundColor Green
        Write-Host ""
        Write-Host "=== Database Reset Complete ===" -ForegroundColor Green
        Write-Host ""
        Write-Host "Next steps:" -ForegroundColor Cyan
        Write-Host "1. Create a superuser: python manage.py createsuperuser" -ForegroundColor White
        Write-Host "2. Run the server: python manage.py runserver" -ForegroundColor White
    } else {
        Write-Host "Error applying migrations!" -ForegroundColor Red
    }
} else {
    Write-Host "Error creating migrations!" -ForegroundColor Red
}

