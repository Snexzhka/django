from django.contrib import admin

from .models import News


@admin.register(News)
class AdminNew(admin.ModelAdmin):
    list_display = ["pk", "title", "description", "published_at"]
