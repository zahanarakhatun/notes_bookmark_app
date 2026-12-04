from django.contrib import admin
from django.urls import include, path
from vault.dashboard_views import dashboard_view

urlpatterns = [
    path('', dashboard_view, name='vault-home'),
    path('admin/', admin.site.urls),
    path('api/', include('vault.urls')),
    path('api-auth/', include('rest_framework.urls')),
]