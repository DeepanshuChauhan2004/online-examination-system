from django.contrib import admin
from django.utils.html import format_html
from .models import CustomUser

class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'display_role', 'is_active', 'is_staff', 'is_superuser')

    def display_role(self, obj):
        if obj.is_superuser:
            return format_html('<span style="color: green;">Superuser</span>')
        elif obj.role:
            return format_html('<span style="color: blue;">{}</span>', obj.role.capitalize())
        return format_html('<span style="color: red;">Not Set</span>')

    display_role.short_description = 'Role'

# ✅ Just register directly if never registered before
admin.site.register(CustomUser, CustomUserAdmin)
