# Krishi Mitra - Agriculture Management System

Krishi Mitra is a comprehensive digital agriculture ecosystem designed to help farmers manage their farms, track crops, record expenses, manage sales, and sell products online.

## Features

### For Farmers
- **Farm Management**: Create and manage multiple farms with details like location, area, and soil type
- **Crop Management**: Track crops from planting to harvest with lifecycle stages
- **Expense Tracking**: Record and categorize expenses (seeds, fertilizer, labor, etc.)
- **Sales Management**: Track sales, buyers, and payment status
- **E-commerce**: List products online and receive orders from buyers
- **Dashboard**: View KPIs, analytics, and insights

### For Buyers
- **Product Browsing**: Browse and search for farm products
- **Shopping Cart**: Add products to cart and manage quantities
- **Order Management**: Place orders and track order status
- **Dashboard**: View order history and cart items

## Tech Stack

- **Backend**: Django 5.0.1
- **Frontend**: Django Templates + HTML5
- **Styling**: Tailwind CSS (via CDN)
- **Database**: SQLite (development), PostgreSQL (production)
- **Authentication**: Django Auth with role-based access

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "Krishi mitra"
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and set your SECRET_KEY
   ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Open browser: http://127.0.0.1:8000
   - Admin panel: http://127.0.0.1:8000/admin

## Project Structure

```
krishi_mitra/
├── accounts/          # User authentication and profiles
├── dashboard/         # Main dashboard views
├── farm_management/   # Farm CRUD operations
├── crop_management/  # Crop lifecycle management
├── expense_management/ # Expense tracking
├── sales_management/  # Sales records
├── ecommerce/        # Product listing and orders
├── templates/        # HTML templates
├── static/           # Static files (CSS, JS, images)
├── media/           # User uploaded files
└── krishi_mitra/    # Project settings
```

## User Roles

1. **Farmer**: Can manage farms, crops, expenses, sales, and products
2. **Buyer**: Can browse products, add to cart, and place orders
3. **Admin**: Full system access

## Key Models

- **User**: Custom user model with role-based access
- **Farm**: Farm details (location, area, soil type)
- **Crop**: Crop information with lifecycle stages
- **Expense**: Categorized expense records
- **Sale**: Sales records with payment tracking
- **Product**: E-commerce product listings
- **Order**: Order management with status tracking

## Color Palette

- **Primary Green**: #2F7D32 (growth, agriculture)
- **Light Green**: #81C784 (freshness)
- **Earth Brown**: #6D4C41 (soil, roots)
- **Sky Blue**: #4FC3F7 (water, sustainability)

## Development

### Running Tests
```bash
python manage.py test
```

### Collecting Static Files
```bash
python manage.py collectstatic
```

## Production Deployment

1. Set `DEBUG = False` in settings.py
2. Configure PostgreSQL database
3. Set up proper SECRET_KEY
4. Configure ALLOWED_HOSTS
5. Set up static file serving
6. Configure media file storage

## License

This project is part of the Krishi Mitra Agriculture Management System.

## Support

For issues and questions, please contact the development team.

