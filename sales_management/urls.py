from django.urls import path
from . import views

app_name = 'sales_management'

urlpatterns = [
    path('', views.sale_list, name='sale_list'),
    path('create/', views.sale_create, name='sale_create'),
    path('<int:pk>/update/', views.sale_update, name='sale_update'),
    path('<int:pk>/delete/', views.sale_delete, name='sale_delete'),
    path('summary/', views.sale_summary, name='sale_summary'),
]

