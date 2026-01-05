from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Farm


@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ['name', 'farmer_link', 'location', 'area_display', 'soil_type_badge', 'crop_count', 'created_at']
    list_filter = ['soil_type', 'created_at']
    search_fields = ['name', 'location', 'farmer__username']
    list_per_page = 25
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Farm Information', {
            'fields': ('farmer', 'name', 'location', 'area', 'soil_type')
        }),
        ('Description', {
            'fields': ('description',)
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
    
    def area_display(self, obj):
        return format_html('<span style="color: #2F7D32; font-weight: bold;">{} acres</span>', obj.area)
    area_display.short_description = 'Area'
    
    def soil_type_badge(self, obj):
        return format_html(
            '<span style="background: #6D4C41; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            obj.get_soil_type_display()
        )
    soil_type_badge.short_description = 'Soil Type'
    
    def crop_count(self, obj):
        count = obj.crops.count()
        return format_html('<span style="color: #2F7D32; font-weight: bold;">{} crop(s)</span>', count)
    crop_count.short_description = 'Crops'

