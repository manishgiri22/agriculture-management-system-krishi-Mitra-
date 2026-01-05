from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from farm_management.models import Farm
from crop_management.models import Crop
from expense_management.models import Expense
from sales_management.models import Sale
from ecommerce.models import Product, Order


@login_required
def index(request):
    """Main dashboard view."""
    user = request.user
    
    if user.is_farmer():
        return farmer_dashboard(request)
    elif user.is_buyer():
        return buyer_dashboard(request)
    else:
        return admin_dashboard(request)


def farmer_dashboard(request):
    """Dashboard for farmers."""
    # Farms
    total_farms = Farm.objects.filter(farmer=request.user).count()
    
    # Crops
    crops = Crop.objects.filter(farm__farmer=request.user)
    total_crops = crops.count()
    active_crops = crops.filter(status__in=['planted', 'growing', 'flowering']).count()
    harvest_ready = crops.filter(status__in=['harvesting', 'harvested']).count()
    
    # Expenses - Current Month
    current_month = timezone.now().month
    current_year = timezone.now().year
    monthly_expenses = Expense.objects.filter(
        farmer=request.user,
        date__year=current_year,
        date__month=current_month
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Sales - Current Month
    monthly_sales = Sale.objects.filter(
        farmer=request.user,
        sale_date__year=current_year,
        sale_date__month=current_month
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Net Profit
    net_profit = monthly_sales - monthly_expenses
    
    # Recent Activity
    recent_expenses = Expense.objects.filter(farmer=request.user)[:5]
    recent_sales = Sale.objects.filter(farmer=request.user)[:5]
    recent_crops = crops[:5]
    
    # Alerts
    alerts = []
    for crop in crops.filter(status__in=['planted', 'growing', 'flowering']):
        if crop.is_harvest_ready():
            alerts.append({
                'type': 'harvest',
                'message': f'{crop.name} is ready for harvest!',
                'crop': crop,
            })
    
    # Products
    total_products = Product.objects.filter(farmer=request.user).count()
    published_products = Product.objects.filter(farmer=request.user, status='published').count()
    
    # Orders
    orders = Order.objects.filter(farmer=request.user)
    pending_orders = orders.filter(status='pending').count()
    recent_orders = orders[:5]
    
    context = {
        'total_farms': total_farms,
        'total_crops': total_crops,
        'active_crops': active_crops,
        'harvest_ready': harvest_ready,
        'monthly_expenses': monthly_expenses,
        'monthly_sales': monthly_sales,
        'net_profit': net_profit,
        'recent_expenses': recent_expenses,
        'recent_sales': recent_sales,
        'recent_crops': recent_crops,
        'alerts': alerts,
        'total_products': total_products,
        'published_products': published_products,
        'pending_orders': pending_orders,
        'recent_orders': recent_orders,
    }
    
    return render(request, 'dashboard/farmer_dashboard.html', context)


def buyer_dashboard(request):
    """Dashboard for buyers."""
    from ecommerce.models import Product
    
    # Orders
    total_orders = Order.objects.filter(buyer=request.user).count()
    pending_orders = Order.objects.filter(buyer=request.user, status__in=['pending', 'confirmed', 'processing']).count()
    completed_orders = Order.objects.filter(buyer=request.user, status='delivered').count()
    
    # Cart
    cart_items = request.user.cart.count()
    
    # Recent Orders
    recent_orders = Order.objects.filter(buyer=request.user)[:5]
    
    # Published Products (from admin panel - status='published')
    published_products = Product.objects.filter(status='published', quantity__gt=0).select_related('farmer', 'category', 'crop').order_by('-is_featured', '-created_at')[:8]
    featured_products = Product.objects.filter(status='published', is_featured=True, quantity__gt=0).select_related('farmer', 'category')[:4]
    
    context = {
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'completed_orders': completed_orders,
        'cart_items': cart_items,
        'recent_orders': recent_orders,
        'published_products': published_products,
        'featured_products': featured_products,
    }
    
    return render(request, 'dashboard/buyer_dashboard.html', context)


def admin_dashboard(request):
    """Dashboard for admins."""
    from accounts.models import User
    
    # Overall Stats
    total_farmers = User.objects.filter(role='farmer').count()
    total_buyers = User.objects.filter(role='buyer').count()
    total_farms = Farm.objects.count()
    total_crops = Crop.objects.count()
    total_products = Product.objects.filter(status='published').count()
    total_orders = Order.objects.count()
    
    # Revenue
    total_sales = Sale.objects.aggregate(total=Sum('amount'))['total'] or 0
    total_expenses = Expense.objects.aggregate(total=Sum('amount'))['total'] or 0
    
    context = {
        'total_farmers': total_farmers,
        'total_buyers': total_buyers,
        'total_farms': total_farms,
        'total_crops': total_crops,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_sales': total_sales,
        'total_expenses': total_expenses,
    }
    
    return render(request, 'dashboard/admin_dashboard.html', context)

