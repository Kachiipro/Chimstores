from django.contrib import admin
from .models import User
# Register your models here.

class CustomUserAdmin(admin.ModelAdmin):
    model = User
    list_display = ('username', 'email', 'is_staff', 'created_at')
    
admin.site.register(User, CustomUserAdmin)