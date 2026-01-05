from django.urls import path
from . import views

app_name = 'farm_management'

urlpatterns = [
    path('', views.farm_list, name='farm_list'),
    path('create/', views.farm_create, name='farm_create'),
    path('<int:pk>/', views.farm_detail, name='farm_detail'),
    path('<int:pk>/update/', views.farm_update, name='farm_update'),
    path('<int:pk>/delete/', views.farm_delete, name='farm_delete'),
]

