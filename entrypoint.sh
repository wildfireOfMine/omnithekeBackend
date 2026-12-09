#!/bin/sh
set -e

echo "Aplicando migraciones"
python manage.py migrate --noinput

echo "Creando o comprobando administrador"

python manage.py shell -c '
from django.contrib.auth import get_user_model
from django.db import transaction
from usersApp.models import Administrador

User = get_user_model()

with transaction.atomic():

    usuario, creado = User.objects.get_or_create(
        username="admin",
        defaults={
            "email": "admin@yopmail.com",
            "rol": "admin",
            "is_staff": True,
            "is_superuser": True,
            "is_active": True,
        }
    )

    usuario.rol = "admin"
    usuario.is_staff = True
    usuario.is_superuser = True
    usuario.is_active = True
    usuario.email = "admin@yopmail.com"

    if creado:
        usuario.set_password("admin")

    usuario.save()

    Administrador.objects.get_or_create(
        usuarioBase=usuario,
        defaults={
            "nombre": "Administrador",
            "primerApellido": "Principal",
            "segundoApellido": "Sistema",
            "pais": "España",
            "correo": "admin@yopmail.com",
            "telefono": "600000000",
        }
    )

    print("Administrador preparado correctamente.")
'
echo "Iniciando Django..."
exec "$@"