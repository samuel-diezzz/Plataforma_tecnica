import os
import uuid
from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
import firebase_admin
from firebase_admin import credentials, firestore

# ==========================================
# CONEXIÓN GLOBAL A FIREBASE CLOUD FIRESTORE
# ==========================================
# Buscamos el archivo de credenciales en la raíz de tu proyecto
ruta_credenciales = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'firebase-sdk.json')

if not firebase_admin._apps:
    cred = credentials.Certificate(ruta_credenciales)
    firebase_admin.initialize_app(cred)

# Esta es la variable global 'db' que usan todas las funciones
db = firestore.client()


# ==========================================
# VISTA PRINCIPAL (Renders del Frontend)
# ==========================================
def landing_page(request):
    """Carga la interfaz HTML con login, registro y dashboard"""
    return render(request, 'servicios/landing.html')


# ==========================================
# APIS PARA SERVICIOS / PRODUCTOS (CRUD)
# ==========================================
@api_view(['GET', 'POST'])
def gestionar_servicios(request):
    """Obtiene o registra servicios en la colección de Firestore"""
    servicios_ref = db.collection('servicios')

    if request.method == 'GET':
        try:
            docs = servicios_ref.stream()
            lista_servicios = []
            for doc in docs:
                datos = doc.to_dict()
                datos['id'] = doc.id  # Adjuntamos el ID único de Firebase
                lista_servicios.append(datos)
            return Response(lista_servicios, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    elif request.method == 'POST':
        try:
            data = request.data
            nuevo_servicio = {
                "nombre": data.get("nombre"),
                "precio": data.get("precio"),
                "descripcion": data.get("descripcion", "")
            }
            # Guardamos en la nube
            doc_ref = servicios_ref.add(nuevo_servicio)
            return Response({"mensaje": "Creado con éxito", "id": doc_ref[1].id}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# ==========================================
# APIS PARA USUARIOS (Registro y Login Reales)
# ==========================================
@api_view(['POST'])
def api_registrar_usuario(request):
    """Guarda un usuario de forma real en la colección usuarios_plataforma"""
    try:
        data = request.data
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        if not username or not email or not password:
            return Response({"error": "Todos los campos son obligatorios"}, status=status.HTTP_400_BAD_REQUEST)

        usuarios_ref = db.collection('usuarios_plataforma')
        
        # Verificar si el usuario ya existe
        query = usuarios_ref.where('username', '==', str(username).strip()).stream()
        if len(list(query)) > 0:
            return Response({"error": "El nombre de usuario ya está en uso"}, status=status.HTTP_400_BAD_REQUEST)

        nuevo_usuario = {
            "username": str(username).strip(),
            "email": str(email).strip(),
            "password": str(password)
        }
        
        # Guardamos en la nube de forma segura
        usuarios_ref.add(nuevo_usuario)
        return Response({"mensaje": "Usuario creado con éxito"}, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def api_login_real(request):
    """Valida las credenciales ingresadas consultando Firebase"""
    try:
        data = request.data
        username = data.get('username')
        password = data.get('password')

        if not username or not password:
            return Response({"error": "Faltan campos"}, status=status.HTTP_400_BAD_REQUEST)

        usuarios_ref = db.collection('usuarios_plataforma')
        query = usuarios_ref.where('username', '==', str(username).strip()).where('password', '==', str(password)).stream()
        usuarios = [doc.to_dict() for doc in query]

        if len(usuarios) > 0:
            token_real = str(uuid.uuid4())
            return Response({
                "mensaje": "Login exitoso",
                "token": token_real,
                "username": username
            }, status=status.HTTP_200_OK)
        
        return Response({"error": "Usuario o contraseña incorrectos"}, status=status.HTTP_401_UNAUTHORIZED)
            
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)