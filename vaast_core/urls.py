from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from vaast_core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/verify/', views.grafana_auth_verify, name='grafana_auth_verify'),
    path('status/', views.system_status, name='system_status'),
    path('', views.shell_home, name='home'),
]

for prefix, urlconf in getattr(settings, 'VAAST_PLUGIN_URLS', []):
    urlpatterns.append(path(prefix, include(urlconf)))
