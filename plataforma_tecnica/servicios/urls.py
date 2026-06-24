from django.urls import path
from . import views  # Aquí SÍ funciona porque views.py está en la misma carpeta

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('api/servicios/', views.gestionar_servicios, name='gestionar_servicios'),
    path('api/usuarios/registrar/', views.api_registrar_usuario, name='registrar_usuario'),
    path('api/usuarios/login/', views.api_login_real, name='login_real'),
]