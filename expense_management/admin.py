from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['description', 'farmer_link', 'category_badge', 'crop_link', 'amount_display', 'date', 'created_at']
    list_filter = ['category', 'date', 'created_at']
    search_fields = ['description', 'farmer__username', 'crop__name']
    date_hierarchy = 'date'
    list_per_page = 25
    
    fieldsets = (
        ('Expense Information', {
            'fields': ('farmer', 'crop', 'category', 'description', 'amount', 'date')
        }),
        ('Media & Notes', {
            'fields': ('receipt', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']
    
    def farmer_link(self, obj):
        url = reverse('admin:accounts_user_change', args=[obj.farmer.pk])
        return format_html('<a href="{}" style="color: #2F7D32; font-weight: 500;">{}</a>', url, obj.farmer.username)
    farmer_link.short_description = 'Farmer'
    
    def crop_link(self, obj):
        if obj.crop:
            url = reverse('admin:crop_management_crop_change', args=[obj.crop.pk])
            return format_html('<a href="{}" style="color: #2F7D32;">{}</a>', url, obj.crop.name)
        return '-'
    crop_link.short_description = 'Crop'
    
    def category_badge(self, obj):
        return format_html(
            '<span style="background: #6c757d; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            obj.get_category_display()
        )
    category_badge.short_description = 'Category'
    
    def amount_display(self, obj):
        return format_html('<span style="color: #dc3545; font-weight: bold; font-size: 14px;">₹{}</span>', obj.amount)
    amount_display.short_description = 'Amount'

