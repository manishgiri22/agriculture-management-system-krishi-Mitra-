from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['user_avatar', 'username', 'email', 'role_badge', 'phone', 'stats', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'is_staff', 'is_superuser', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone']
    readonly_fields = ['date_joined', 'last_login', 'user_stats']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'address', 'profile_picture')}),
        ('Statistics', {'fields': ('user_stats',)}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'address', 'profile_picture')}),
    )
    list_per_page = 25
    date_hierarchy = 'date_joined'
    
    def user_avatar(self, obj):
        if obj.profile_picture:
            return format_html('<img src="{}" width="40" height="40" style="border-radius: 50%; object-fit: cover;" />', obj.profile_picture.url)
        return format_html('<div style="width: 40px; height: 40px; background: #2F7D32; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold;">{}</div>', obj.username[0].upper() if obj.username else 'U')
    user_avatar.short_description = 'Avatar'
    
    def role_badge(self, obj):
        colors = {
            'farmer': '#2F7D32',
            'buyer': '#4FC3F7',
            'admin': '#6D4C41'
        }
        color = colors.get(obj.role, '#6c757d')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            color, obj.get_role_display()
        )
    role_badge.short_description = 'Role'
    
    def stats(self, obj):
        if obj.is_farmer():
            farms = obj.farms.count()
            products = obj.products.count()
            return format_html(
                '<div style="font-size: 11px;">Farms: <strong style="color: #2F7D32;">{}</strong> | Products: <strong style="color: #2F7D32;">{}</strong></div>',
                farms, products
            )
        elif obj.is_buyer():
            orders = obj.orders.count()
            cart = obj.cart.count()
            return format_html(
                '<div style="font-size: 11px;">Orders: <strong style="color: #4FC3F7;">{}</strong> | Cart: <strong style="color: #4FC3F7;">{}</strong></div>',
                orders, cart
            )
        return '-'
    stats.short_description = 'Statistics'
    
    def user_stats(self, obj):
        if obj.pk:
            stats_html = '<div style="padding: 15px; background: #f8f9fa; border-radius: 8px; margin-top: 10px;">'
            if obj.is_farmer():
                farms = obj.farms.count()
                crops = sum(farm.crops.count() for farm in obj.farms.all())
                products = obj.products.count()
                expenses = obj.expenses.count()
                sales = obj.sales.count()
                stats_html += f'<p><strong>Farms:</strong> {farms}</p>'
                stats_html += f'<p><strong>Crops:</strong> {crops}</p>'
                stats_html += f'<p><strong>Products:</strong> {products}</p>'
                stats_html += f'<p><strong>Expenses:</strong> {expenses}</p>'
                stats_html += f'<p><strong>Sales:</strong> {sales}</p>'
            elif obj.is_buyer():
                orders = obj.orders.count()
                cart = obj.cart.count()
                stats_html += f'<p><strong>Orders:</strong> {orders}</p>'
                stats_html += f'<p><strong>Cart Items:</strong> {cart}</p>'
            stats_html += '</div>'
            return format_html(stats_html)
        return 'Save user first to see statistics'
    user_stats.short_description = 'User Statistics'

