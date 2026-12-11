from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from accounts import views as account_views
from reports import views as report_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', report_views.dashboard_view, name='index'),
    path('login/', account_views.login_view, name='login'),
    path('register/', account_views.register_view, name='register'),
    path('logout/', account_views.logout_view, name='logout'),
    path('settings/', account_views.settings_view, name='settings'),
    path('edit-profile/', account_views.settings_view, name='edit_profile'),

    path('accounts/', include('accounts.urls')),
    path('departments/', include('departments.urls')),
    path('patients/', include('patients.urls')),
    path('admissions/', include('admissions.urls')),
    path('appointments/', include('consultations.urls')),
    path('consultations/', RedirectView.as_view(pattern_name='consultation_list', permanent=False)),
    path('reports/', include('reports.urls')),
    path('billing/', include('billing.urls')),
    path('inventory/', include('inventory.urls')),
    path('pharmacy/', include('pharmacy.urls')),
    path('blood-bank/', include('bloodbank.urls')),
]
