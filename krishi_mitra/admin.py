from django.contrib import admin
from django.contrib.admin import AdminSite
from django.db.models import Count, Q
from accounts.models import User
from farm_management.models import Farm
from crop_management.models import Crop
from ecommerce.models import Product


class KrishiMitraAdminSite(AdminSite):
    site_header = "Krishi Mitra Administration"
    site_title = "Krishi Mitra Admin"
    index_title = "Welcome to Krishi Mitra Admin Panel"
    
    def index(self, request, extra_context=None):
        """
        Display the main admin index page with statistics.
        """
        extra_context = extra_context or {}
        
        # Calculate statistics
        try:
            total_users = User.objects.count()
            total_farms = Farm.objects.count()
            active_crops = Crop.objects.filter(status__in=['planted', 'growing', 'flowering']).count()
            published_products = Product.objects.filter(status='published').count()
        except:
            total_users = 0
            total_farms = 0
            active_crops = 0
            published_products = 0
        
        extra_context.update({
            'total_users': total_users,
            'total_farms': total_farms,
            'active_crops': active_crops,
            'published_products': published_products,
        })
        
        return super().index(request, extra_context)


# Use default admin site for now
# admin_site = KrishiMitraAdminSite(name='krishimitra_admin')

