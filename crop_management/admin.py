from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Crop


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ['name', 'farm_link', 'status_badge', 'area_display', 'planting_date', 'expected_harvest_date', 'harvest_status', 'created_at']
    list_filter = ['status', 'planting_date', 'created_at']
    search_fields = ['name', 'variety', 'farm__name', 'farm__farmer__username']
    date_hierarchy = 'planting_date'
    list_per_page = 25
    
    fieldsets = (
        ('Crop Information', {
            'fields': ('farm', 'name', 'variety', 'area', 'status')
        }),
        ('Dates', {
            'fields': ('planting_date', 'expected_harvest_date', 'actual_harvest_date')
        }),
        ('Yield Information', {
            'fields': ('expected_yield', 'actual_yield')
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
    
    def farm_link(self, obj):
        url = reverse('admin:farm_management_farm_change', args=[obj.farm.pk])
        return format_html('<a href="{}" style="color: #2F7D32; font-weight: 500;">{}</a>', url, obj.farm.name)
    farm_link.short_description = 'Farm'
    
    def status_badge(self, obj):
        colors = {
            'planned': '#6c757d',
            'planted': '#17a2b8',
            'growing': '#28a745',
            'flowering': '#ffc107',
            'harvesting': '#fd7e14',
            'harvested': '#20c997',
            'sold': '#6f42c1'
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 600;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def area_display(self, obj):
        return format_html('<span style="color: #2F7D32; font-weight: bold;">{} acres</span>', obj.area)
    area_display.short_description = 'Area'
    
    def harvest_status(self, obj):
        if obj.is_harvest_ready():
            return format_html('<span style="color: #ffc107; font-weight: bold;">⚠️ Ready</span>')
        days = obj.days_until_harvest()
        if days > 0:
            return format_html('<span style="color: #6c757d;">{} days</span>', days)
        return '-'
    harvest_status.short_description = 'Harvest'

