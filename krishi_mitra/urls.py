"""
URL configuration for krishi_mitra project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('dashboard.urls')),
    path('accounts/', include('accounts.urls')),
    path('farms/', include('farm_management.urls')),
    path('crops/', include('crop_management.urls')),
    path('expenses/', include('expense_management.urls')),
    path('sales/', include('sales_management.urls')),
    path('shop/', include('ecommerce.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

