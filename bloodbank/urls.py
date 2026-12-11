from django.urls import path
from . import views

urlpatterns = [
    path('', views.bloodbank_home, name='bloodbank_home'),
    path('donors/', views.donor_list, name='bloodbank_donor_list'),
    path('donors/add/', views.donor_create, name='bloodbank_donor_create'),
    path('donors/<int:pk>/edit/', views.donor_edit, name='bloodbank_donor_edit'),
    path('donors/<int:pk>/delete/', views.donor_delete, name='bloodbank_donor_delete'),
    path('units/', views.unit_list, name='bloodbank_unit_list'),
    path('units/add/', views.unit_create, name='bloodbank_unit_create'),
    path('units/<int:pk>/edit/', views.unit_edit, name='bloodbank_unit_edit'),
    path('units/<int:pk>/delete/', views.unit_delete, name='bloodbank_unit_delete'),
    path('requests/add/', views.request_create, name='bloodbank_request_create'),
    path('requests/<int:pk>/issue/', views.request_issue, name='bloodbank_request_issue'),
    path('requests/<int:pk>/cancel/', views.request_cancel, name='bloodbank_request_cancel'),
]
