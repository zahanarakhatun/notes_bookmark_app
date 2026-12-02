from django.contrib import admin
from .models import Item

# Register your models here.


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'item_type', 'owner', 'is_pinned', 'updated_at')
    list_filter = ('item_type', 'is_pinned', 'created_at')
    search_fields = ('title', 'content', 'tags', 'owner__username')