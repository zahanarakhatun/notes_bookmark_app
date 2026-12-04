from rest_framework import serializers
from .models import Item


class ItemSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source='owner.username')

    class Meta:
        model = Item
        fields = [
            'id',
            'owner',
            'item_type',
            'title',
            'content',
            'url',
            'tags',
            'is_pinned',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'owner', 'created_at', 'updated_at']

    def validate(self, attrs):
        item_type = attrs.get('item_type', getattr(self.instance, 'item_type', Item.ItemType.NOTE))
        url = attrs.get('url', getattr(self.instance, 'url', None))
        content = attrs.get('content', getattr(self.instance, 'content', ''))

        if item_type == Item.ItemType.BOOKMARK and not url:
            raise serializers.ValidationError({'url': 'Bookmark আইটেমের জন্য একটি বৈধ URL প্রয়োজন।'})

        if item_type == Item.ItemType.NOTE and not content and not url:
            raise serializers.ValidationError({'content': 'Note আইটেমে অন্তত কিছু লেখা থাকা দরকার।'})

        return attrs