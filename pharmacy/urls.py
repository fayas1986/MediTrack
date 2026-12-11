from django.urls import path
from . import views

urlpatterns = [
    path('', views.pharmacy_home, name='pharmacy_home'),
    path('dispense/', views.dispense_create, name='pharmacy_dispense'),
    path('dispense/<int:pk>/edit/', views.dispense_edit, name='pharmacy_dispense_edit'),
    path('dispense/<int:pk>/delete/', views.dispense_delete, name='pharmacy_dispense_delete'),
    path('restock/', views.restock_medicine, name='pharmacy_restock'),
]
