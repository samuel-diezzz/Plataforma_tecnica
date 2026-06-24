from django.contrib import admin
from django.urls import path, include  # Incluimos 'include'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('servicios.urls')),  # Esto le pasa el control a las URLs de tu app
]