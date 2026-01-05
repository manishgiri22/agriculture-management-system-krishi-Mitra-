# Fix Migration Issue

## Problem
The error occurs because Django admin migrations were applied before the accounts app migrations, but the accounts app uses a custom User model that admin depends on.

## Solution: Reset Database

Since this is a new project, the easiest solution is to reset the database:

### Option 1: Delete Database and Start Fresh (Recommended)

1. **Delete the database file:**
   ```powershell
   Remove-Item db.sqlite3
   ```

2. **Delete all migration files (except __init__.py):**
   ```powershell
   # Delete migration files but keep __init__.py
   Get-ChildItem -Path . -Recurse -Filter "*.py" | Where-Object { $_.Directory.Name -eq "migrations" -and $_.Name -ne "__init__.py" } | Remove-Item
   ```

3. **Create fresh migrations:**
   ```powershell
   python manage.py makemigrations
   ```

4. **Apply migrations:**
   ```powershell
   python manage.py migrate
   ```

5. **Create superuser:**
   ```powershell
   python manage.py createsuperuser
   ```

### Option 2: Fake the Initial Migration

If you want to keep existing data:

1. **Fake the accounts migration:**
   ```powershell
   python manage.py migrate accounts 0001_initial --fake
   ```

2. **Then run normal migrations:**
   ```powershell
   python manage.py migrate
   ```

## Quick Fix Script

Run this PowerShell script to reset everything:

```powershell
# Delete database
if (Test-Path db.sqlite3) { Remove-Item db.sqlite3 }

# Delete migration files
Get-ChildItem -Path . -Recurse -Filter "*.py" | Where-Object { 
    $_.Directory.Name -eq "migrations" -and $_.Name -ne "__init__.py" 
} | Remove-Item

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

