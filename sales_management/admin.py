from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Sale


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['product_name', 'farmer_link', 'buyer_name', 'quantity_display', 'amount_display', 'payment_status_badge', 'sale_date', 'created_at']
    list_filter = ['payment_status', 'sale_date', 'created_at']
    search_fields = ['product_name', 'buyer_name', 'buyer_email', 'farmer__username']
    date_hierarchy = 'sale_date'
    list_per_page = 25
    
    fieldsets = (
        ('Sale Information', {
            'fields': ('farmer', 'crop', 'product_name', 'sale_date')
        }),
        ('Buyer Information', {
            'fields': ('buyer_name', 'buyer_phone', 'buyer_email')
        }),
        ('Pricing', {
            'fields': ('quantity', 'unit_price', 'amount')
        }),
        ('Payment', {
            'fields': ('payment_status', 'paid_amount')
        }),
        ('Notes', {
            'fields': ('notes',)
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
    
    def quantity_display(self, obj):
        return format_html('<span style="color: #6c757d;">{} kg</span>', obj.quantity)
    quantity_display.short_description = 'Quantity'
    
    def amount_display(self, obj):
        return format_html('<span style="color: #28a745; font-weight: bold; font-size: 14px;">₹{}</span>', obj.amount)
    amount_display.short_description = 'Amount'
    
    def payment_status_badge(self, obj):
        colors = {
            'paid': '#28a745',
            'partial': '#ffc107',
            'pending': '#dc3545'
        }
        color = colors.get(obj.payment_status, '#6c757d')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            color, obj.get_payment_status_display()
        )
    payment_status_badge.short_description = 'Payment'
    
    actions = ['mark_paid', 'mark_partial', 'mark_pending']
    
    def mark_paid(self, request, queryset):
        updated = queryset.update(payment_status='paid')
        self.message_user(request, f'{updated} sale(s) marked as paid.')
    mark_paid.short_description = 'Mark selected as Paid'
    
    def mark_partial(self, request, queryset):
        updated = queryset.update(payment_status='partial')
        self.message_user(request, f'{updated} sale(s) marked as partial.')
    mark_partial.short_description = 'Mark selected as Partial'
    
    def mark_pending(self, request, queryset):
        updated = queryset.update(payment_status='pending')
        self.message_user(request, f'{updated} sale(s) marked as pending.')
    mark_pending.short_description = 'Mark selected as Pending'

