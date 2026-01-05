from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django import forms
from .models import Category, Product, Cart, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'product_count', 'created_at']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'description']
    list_per_page = 25
    
    def product_count(self, obj):
        count = obj.products.count()
        return format_html('<span style="color: #2F7D32; font-weight: bold;">{}</span>', count)
    product_count.short_description = 'Products'


class ProductAdminForm(forms.ModelForm):
    """Custom admin form for Product that includes slug field."""
    
    class Meta:
        model = Product
        fields = '__all__'
        widgets = {
            'slug': forms.TextInput(attrs={'readonly': True, 'style': 'background-color: #f0f0f0;'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make slug readonly in the form
        if 'slug' in self.fields:
            self.fields['slug'].widget.attrs['readonly'] = True
            self.fields['slug'].help_text = 'Auto-generated from product name. Leave blank to auto-generate.'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductAdminForm
    list_display = ['product_image', 'name', 'farmer_link', 'category', 'price_display', 'quantity', 'status', 'is_featured', 'status_badge', 'created_at']
    list_filter = ['status', 'category', 'is_featured', 'created_at']
    search_fields = ['name', 'description', 'farmer__username', 'farmer__email']
    # Note: slug is auto-generated in model's save() method, so we don't use prepopulated_fields
    list_per_page = 25
    list_editable = ['status', 'is_featured']
    readonly_fields = ['slug', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'farmer', 'category', 'crop')
        }),
        ('Pricing & Inventory', {
            'fields': ('price', 'quantity', 'unit')
        }),
        ('Media', {
            'fields': ('image',)
        }),
        ('Status & Settings', {
            'fields': ('status', 'is_featured')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def product_image(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="border-radius: 4px; object-fit: cover;" />', obj.image.url)
        return format_html('<div style="width: 50px; height: 50px; background: #e0e0e0; border-radius: 4px; display: flex; align-items: center; justify-content: center;">🌾</div>')
    product_image.short_description = 'Image'
    
    def farmer_link(self, obj):
        if obj.farmer:
            url = reverse('admin:accounts_user_change', args=[obj.farmer.pk])
            return format_html('<a href="{}" style="color: #2F7D32; font-weight: 500;">{}</a>', url, obj.farmer.username)
        return '-'
    farmer_link.short_description = 'Farmer'
    
    def price_display(self, obj):
        return format_html('<span style="color: #2F7D32; font-weight: bold;">₹{}/{}</span>', obj.price, obj.unit)
    price_display.short_description = 'Price'
    
    def status_badge(self, obj):
        colors = {
            'published': '#28a745',
            'draft': '#6c757d',
            'out_of_stock': '#dc3545'
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    actions = ['make_published', 'make_draft', 'mark_featured']
    
    def make_published(self, request, queryset):
        updated = queryset.update(status='published')
        self.message_user(request, f'{updated} product(s) marked as published.')
    make_published.short_description = 'Mark selected as Published'
    
    def make_draft(self, request, queryset):
        updated = queryset.update(status='draft')
        self.message_user(request, f'{updated} product(s) marked as draft.')
    make_draft.short_description = 'Mark selected as Draft'
    
    def mark_featured(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, f'{updated} product(s) marked as featured.')
    mark_featured.short_description = 'Mark selected as Featured'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'price', 'total']
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'buyer_link', 'farmer_link', 'total_amount_display', 'status_badge', 'payment_status_badge', 'item_count', 'created_at']
    list_filter = ['status', 'payment_status', 'created_at']
    search_fields = ['order_number', 'buyer__username', 'farmer__username', 'buyer__email']
    readonly_fields = ['order_number', 'created_at', 'updated_at']
    inlines = [OrderItemInline]
    list_per_page = 25
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'buyer', 'farmer', 'total_amount')
        }),
        ('Status', {
            'fields': ('status', 'payment_status')
        }),
        ('Shipping', {
            'fields': ('shipping_address', 'phone', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_confirmed', 'mark_processing', 'mark_delivered', 'mark_paid']
    
    def buyer_link(self, obj):
        if obj.buyer:
            url = reverse('admin:accounts_user_change', args=[obj.buyer.pk])
            return format_html('<a href="{}" style="color: #2F7D32;">{}</a>', url, obj.buyer.username)
        return '-'
    buyer_link.short_description = 'Buyer'
    
    def farmer_link(self, obj):
        if obj.farmer:
            url = reverse('admin:accounts_user_change', args=[obj.farmer.pk])
            return format_html('<a href="{}" style="color: #2F7D32;">{}</a>', url, obj.farmer.username)
        return '-'
    farmer_link.short_description = 'Farmer'
    
    def total_amount_display(self, obj):
        return format_html('<span style="color: #2F7D32; font-weight: bold; font-size: 16px;">₹{}</span>', obj.total_amount)
    total_amount_display.short_description = 'Total'
    
    def status_badge(self, obj):
        colors = {
            'pending': '#ffc107',
            'confirmed': '#17a2b8',
            'processing': '#007bff',
            'shipped': '#6f42c1',
            'delivered': '#28a745',
            'cancelled': '#dc3545'
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def payment_status_badge(self, obj):
        colors = {
            'paid': '#28a745',
            'partial': '#ffc107',
            'pending': '#dc3545',
            'refunded': '#6c757d'
        }
        color = colors.get(obj.payment_status, '#6c757d')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            color, obj.get_payment_status_display()
        )
    payment_status_badge.short_description = 'Payment'
    
    def item_count(self, obj):
        count = obj.items.count()
        return format_html('<span style="color: #2F7D32; font-weight: bold;">{} item(s)</span>', count)
    item_count.short_description = 'Items'
    
    def mark_confirmed(self, request, queryset):
        updated = queryset.update(status='confirmed')
        self.message_user(request, f'{updated} order(s) marked as confirmed.')
    mark_confirmed.short_description = 'Mark selected as Confirmed'
    
    def mark_processing(self, request, queryset):
        updated = queryset.update(status='processing')
        self.message_user(request, f'{updated} order(s) marked as processing.')
    mark_processing.short_description = 'Mark selected as Processing'
    
    def mark_delivered(self, request, queryset):
        updated = queryset.update(status='delivered')
        self.message_user(request, f'{updated} order(s) marked as delivered.')
    mark_delivered.short_description = 'Mark selected as Delivered'
    
    def mark_paid(self, request, queryset):
        updated = queryset.update(payment_status='paid')
        self.message_user(request, f'{updated} order(s) marked as paid.')
    mark_paid.short_description = 'Mark selected as Paid'


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['buyer_link', 'product_link', 'quantity', 'total_price', 'created_at']
    list_filter = ['created_at']
    search_fields = ['buyer__username', 'product__name']
    list_per_page = 25
    
    def buyer_link(self, obj):
        url = reverse('admin:accounts_user_change', args=[obj.buyer.pk])
        return format_html('<a href="{}" style="color: #2F7D32;">{}</a>', url, obj.buyer.username)
    buyer_link.short_description = 'Buyer'
    
    def product_link(self, obj):
        url = reverse('admin:ecommerce_product_change', args=[obj.product.pk])
        return format_html('<a href="{}" style="color: #2F7D32;">{}</a>', url, obj.product.name)
    product_link.short_description = 'Product'
    
    def total_price(self, obj):
        return format_html('<span style="color: #2F7D32; font-weight: bold;">₹{}</span>', obj.get_total_price())
    total_price.short_description = 'Total Price'

