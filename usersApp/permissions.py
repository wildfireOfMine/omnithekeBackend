from rest_framework.permissions import BasePermission
from usersApp.models import Paciente, Doctor
from appointmentsApp.models import Cita

class SinPenalizar(BasePermission):
    message = {
        "codigo": "pacientePenalizado",
        "detalle": "No puedes realizar esta acción porque tienes una penalización activa."
    }

    def has_permission(self, request, view):

        usuario = request.user

        if usuario.rol != "paciente":
            return True
        else:
            try:
                paciente = Paciente.objects.get(usuarioBase=usuario)
                if paciente.penalizado:
                    return False
                else:
                    return True
            except Paciente.DoesNotExist:
                return False

class UnaCitaPorDoctor(BasePermission):
    message = {
        "codigo": "citaExistente",
        "detalle": "Ya tienes una cita pendiente o confirmada con este doctor."
    }

    def has_permission(self, request, view):
        if request.user.rol == "paciente":
            print(view.kwargs["pk"])
            paciente = Paciente.objects.get(usuarioBase=request.user)

            doctor = Doctor.objects.get(pk=view.kwargs["pk"])
            print(doctor)

            print(Cita.objects.filter(paciente=paciente, calendario__doctor=doctor, estado__in=["pendiente", "confirmada"]))
            print(Cita.objects.filter(paciente=paciente, calendario__doctor=doctor, estado__in=["pendiente", "confirmada"]).exists())
            return not Cita.objects.filter(paciente=paciente, calendario__doctor=doctor, estado__in=["pendiente", "confirmada"]).exists()
        else:
            return True

class ComprobandoCitaExistente(BasePermission):

    def has_permission(self, request, view):
        paciente = Paciente.objects.get(usuarioBase=request.user)
        doctor = request.data["doctor"]

        return not Cita.objects.filter(paciente=paciente, calendario__doctor=doctor, estado__in=["pendiente", "confirmada"]).exists()