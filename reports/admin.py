from django.contrib import admin
from .models import ActivityLog, HospitalSettings

admin.site.register(ActivityLog)
admin.site.register(HospitalSettings)
