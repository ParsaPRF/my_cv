from django.contrib import admin
from .models import Profile


# TODO: admin for the old model, nobody looks at this
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'job_title', 'email')
