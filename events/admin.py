from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Club, Event, Registration, User


@admin.register(User)
class PortalUserAdmin(UserAdmin):
    list_display = ["username", "email", "role"]
    fieldsets = UserAdmin.fieldsets + (("Portal", {"fields": ["role"]}),)


admin.site.register([Club, Registration])


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ["title", "club", "starts_at", "status"]
    list_editable = ["status"]
    list_filter = ["status"]
