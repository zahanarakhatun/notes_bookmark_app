from django.shortcuts import render
from django.db.models import Q
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Item
from .serializers import ItemSerializer
# Create your views here.



class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class ItemViewSet(viewsets.ModelViewSet):
    serializer_class = ItemSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        queryset = Item.objects.filter(owner=self.request.user)
        item_type = self.request.query_params.get('type', '').strip()
        search_query = self.request.query_params.get('q', '').strip()

        if item_type in dict(Item.ItemType.choices):
            queryset = queryset.filter(item_type=item_type)

        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query)
                | Q(content__icontains=search_query)
                | Q(tags__icontains=search_query)
                | Q(url__icontains=search_query)
            )

        return queryset

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['post'])
    def toggle_pin(self, request, pk=None):
        item = self.get_object()
        item.is_pinned = not item.is_pinned
        item.save(update_fields=['is_pinned', 'updated_at'])
        serializer = self.get_serializer(item)
        return Response(serializer.data, status=status.HTTP_200_OK)



    def dashboard_view(request):
     return render(request, 'vault/dashboard.html')