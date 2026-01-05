# Setup Guide for Krishi Mitra

## Quick Start

1. **Activate Virtual Environment**
   ```bash
   # Windows PowerShell
   .\venv\Scripts\Activate.ps1
   
   # Windows CMD
   venv\Scripts\activate.bat
   
   # Linux/Mac
   source venv/bin/activate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create Environment File**
   - Copy `.env.example` to `.env`
   - Update `SECRET_KEY` with a secure random string

4. **Run Migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create Superuser**
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create an admin user.

6. **Run Development Server**
   ```bash
   python manage.py runserver
   ```

7. **Access the Application**
   - Main site: http://127.0.0.1:8000
   - Admin panel: http://127.0.0.1:8000/admin

## Initial Setup Steps

### 1. Create Categories (for E-commerce)
   - Login as admin
   - Go to Admin panel
   - Navigate to E-commerce > Categories
   - Create categories like: Vegetables, Fruits, Grains, etc.

### 2. Register as Farmer
   - Go to Register as Farmer
   - Fill in the registration form
   - Login with your credentials

### 3. Create Your First Farm
   - After login, go to Farms
   - Click "Add Farm"
   - Fill in farm details

### 4. Add Crops
   - Go to Crops
   - Click "Add Crop"
   - Select your farm and fill crop details

### 5. Record Expenses
   - Go to Expenses
   - Click "Add Expense"
   - Record your farm expenses

### 6. List Products
   - Go to Products
   - Click "Add Product"
   - Create product listings for your produce

## Testing the E-commerce Flow

1. **Register as Buyer**
   - Logout from farmer account
   - Register as Buyer
   - Login with buyer credentials

2. **Browse Products**
   - Go to Shop
   - Browse available products

3. **Add to Cart**
   - Click on a product
   - Add desired quantity to cart

4. **Checkout**
   - Go to Cart
   - Click "Proceed to Checkout"
   - Fill shipping details
   - Place order

5. **View Orders**
   - Go to Orders
   - View order status and details

## Common Issues

### Issue: "No farms yet" when trying to add crops
**Solution**: Create a farm first before adding crops.

### Issue: "No products available" in shop
**Solution**: 
- Make sure products are created by farmers
- Products must have status "Published"
- Products must have quantity > 0

### Issue: Static files not loading
**Solution**: 
- Run `python manage.py collectstatic` (for production)
- Check STATIC_URL and STATICFILES_DIRS in settings.py

### Issue: Media files not displaying
**Solution**:
- Check MEDIA_URL and MEDIA_ROOT in settings.py
- Ensure media directory exists
- Check file permissions

## Database Reset

If you need to reset the database:

```bash
# Delete database file
rm db.sqlite3

# Delete migrations (keep __init__.py files)
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete
find . -path "*/migrations/*.pyc" -delete

# Recreate migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser again
python manage.py createsuperuser
```

## Production Deployment Checklist

- [ ] Set DEBUG = False
- [ ] Configure SECRET_KEY securely
- [ ] Set up PostgreSQL database
- [ ] Configure ALLOWED_HOSTS
- [ ] Set up static file serving (WhiteNoise or CDN)
- [ ] Configure media file storage (AWS S3 or similar)
- [ ] Set up SSL/HTTPS
- [ ] Configure email backend
- [ ] Set up logging
- [ ] Run collectstatic
- [ ] Set up backup strategy

