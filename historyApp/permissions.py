from rest_framework.permissions import BasePermission
from usersApp.models import Paciente, Doctor
from historyApp.models import Consulta

class ConsultaPropia(BasePermission):
    message = {
            "codigo": "consultaPropia",
            "detalle": "No es tu consulta, no puedes ver la del resto."
        }
    
    def has_permission(self, request, view):
    
        usuario = request.user
    
        if usuario.rol == "paciente" or usuario.rol == "doctor":
            return True
        else:
            return False

    def has_object_permission(self, request, view, obj):
        usuario = request.user
        usuarioEscogido = False
        if usuario.rol == "paciente":
            usuarioEscogido = obj.paciente.usuarioBase_id == usuario.pk

        elif usuario.rol == "doctor":
            usuarioEscogido = obj.doctor.usuarioBase_id == usuario.pk
        print(usuarioEscogido)
        return usuarioEscogido