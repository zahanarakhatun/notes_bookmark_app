from django.conf import settings
from django.db import models

# Create your models here.


class Item(models.Model):
    class ItemType(models.TextChoices):
        NOTE = 'note', 'Note'
        BOOKMARK = 'bookmark', 'Bookmark'

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='vault_items',
    )
    item_type = models.CharField(
        max_length=20,
        choices=ItemType.choices,
        default=ItemType.NOTE,
    )
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True)
    url = models.URLField(blank=True, null=True)
    tags = models.CharField(max_length=255, blank=True, help_text='Comma-separated tags')
    is_pinned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_pinned', '-updated_at']

    def __str__(self):
        return f'[{self.get_item_type_display()}] {self.title}'