from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from firebase_admin import firestore  # <-- 1. Importa esto

# 2. Inicializa la base de datos aquí (afuera o adentro de la función)
db = firestore.client()

@api_view(['GET', 'POST'])
def gestionar_servicios(request):
    # Ya puedes usar 'db' directamente sin el settings.db
    # Ejemplo: 
    # servicios_ref = db.collection('servicios')
    
    if request.method == 'POST':
        # Tu lógica para guardar el servicio...
        return Response({"mensaje": "Servicio creado con éxito"})