from django.tasks import task
from django.utils import timezone
from appointmentsApp.models import Cita

@task
def penalizar_citas_pasadas():
    ahora = timezone.now()

    citasActualizadas = Cita.objects.filter(fechaFin__lt=ahora, estado="pendiente").update(estado="no_asistio")

    return f"{citasActualizadas} citas actualizadas"