# Quick Fix for Migration Error

## The Problem
You're seeing this error:
```
InconsistentMigrationHistory: Migration admin.0001_initial is applied before its dependency accounts.0001_initial on database 'default'.
```

This happens because Django admin migrations were applied before the accounts app migration, but admin depends on the accounts User model.

## Quick Solution

### Step 1: Stop Django Server
If you have `python manage.py runserver` running, stop it (Ctrl+C).

### Step 2: Run the Reset Script
```powershell
.\reset_database.ps1
```

This will:
- Stop any running Django processes
- Delete the database
- Delete all migration files
- Create fresh migrations
- Apply migrations

### Step 3: Create Superuser
```powershell
python manage.py createsuperuser
```

### Step 4: Run Server
```powershell
python manage.py runserver
```

## Manual Fix (if script doesn't work)

1. **Stop Django server** (Ctrl+C if running)

2. **Delete database:**
   ```powershell
   Remove-Item db.sqlite3 -Force
   ```

3. **Delete migration files:**
   ```powershell
   Get-ChildItem -Path . -Recurse -Filter "*.py" | Where-Object { 
       $_.Directory.Name -eq "migrations" -and $_.Name -ne "__init__.py" 
   } | Remove-Item -Force
   ```

4. **Create migrations:**
   ```powershell
   python manage.py makemigrations
   ```

5. **Apply migrations:**
   ```powershell
   python manage.py migrate
   ```

6. **Create superuser:**
   ```powershell
   python manage.py createsuperuser
   ```

## Alternative: Fake the Migration (if you have data to keep)

If you want to keep existing data, you can fake the accounts migration:

```powershell
python manage.py migrate accounts 0001_initial --fake
python manage.py migrate
```

But since this is a new project, it's better to just reset everything.

