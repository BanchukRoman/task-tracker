from django.contrib import admin

from .models import Habit


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "frequency", "is_active", "created_at")
    list_filter = ("frequency", "is_active", "created_at")
    search_fields = ("title", "description", "user__username", "user__email")
    list_select_related = ("user",)
    readonly_fields = ("created_at",)
