from django.shortcuts import render
from usersApp.models import Paciente, Doctor, Recepcionista
from appointmentsApp.models import Cita, Horario, Calendario
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework.filters import SearchFilter
from rest_framework.response import Response
from rest_framework.views import APIView
from appointmentsApp.serializers import CitaSerializer, HorarioSerializer, CalendarioSerializer, HorariosDisponiblesSerializer
from rest_framework import generics
from rest_framework import permissions, status
from datetime import datetime, time, timedelta
from django.utils import timezone
from django.db import transaction
from django.db.models import Case, DateTimeField, When, Value, IntegerField, F
from django.core.mail import send_mail
from datetime import datetime
from usersApp.permissions import SinPenalizar, ComprobandoCitaExistente
from django.utils.timezone import make_aware, get_current_timezone
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.db import transaction

# Create your views here.

class crearCalendarioView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="POST de tu Calendario como Doctor",
        description="Crea tu propio Calendario como Doctor",
    )
    def post(self, request):
        usuario = request.user
        doctor = Doctor.objects.get(usuarioBase_id=usuario.pk)
        data = {"doctor":doctor.pk}
        serializador = CalendarioSerializer(data=data)
        if serializador.is_valid():
            serializador.save()
            return Response(serializador.data, status=status.HTTP_201_CREATED)
        else:
            print(serializador.errors);
            return Response(serializador.errors, status=status.HTTP_400_BAD_REQUEST)

class conseguirCalendarioView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="GET de tu Calendario como Doctor",
        description="Consigue tu propio Calendario como Doctor",
    )
    def get(self, request):
        usuario = request.user
        doctor = Doctor.objects.get(usuarioBase_id=usuario.pk)
        calendario = 0
        try:
            calendario = doctor.calendario
        except Calendario.DoesNotExist:
            calendario = None
        if calendario:
            return Response({"mensaje":True})
        else:
            return Response({"mensaje":False})


@extend_schema(
        summary="GET de Citas de un Paciente",
        description="GET de todas las Citas de un Paciente",
        responses=CitaSerializer(many=True),
)
class todasCitasPacienteView(generics.ListAPIView):

    permission_classes = [IsAuthenticated]
    
    queryset = Cita.objects.select_related("especialidad").all()

    serializer_class = CitaSerializer

    def get_queryset(self):
        return (
            Cita.objects.filter(paciente__usuarioBase=self.request.user)
            .annotate(
                prioridad=Case(
                    When(estado="pendiente", then=Value(0)),
                    default=Value(1),
                    output_field=IntegerField(),
                ),
                orden_pendiente=Case(
                    When(estado="pendiente", then=F("fechaInicio")),
                    default=Value(None),
                    output_field=DateTimeField(),
                ),
                orden_resto=Case(
                    When(estado="pendiente", then=Value(None)),
                    default=F("horaCreacion"),
                    output_field=DateTimeField(),
                ),
            )
            .order_by("prioridad", "-orden_pendiente", "orden_resto",)
        )

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    filterset_fields = [
        "estado",
        "calendario__doctor__especialidad",
    ]

    search_fields = [
        "motivo",
        "calendario__doctor__nombre",
        "calendario__doctor__primerApellido",
        "calendario__doctor__segundoApellido",
    ]

class conseguirCitaView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        cita = Cita.objects.get(pk=pk)
        serializador = CitaSerializer(cita)
        return Response(serializador.data, status=status.HTTP_201_CREATED)

class cancelarCitaView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
            summary="PATCH de una Cita",
            description="Cancela una cita cambiando su estado",
    )
    def patch(self, request, pk):
        cita = Cita.objects.get(pk=pk)
        serializador = CitaSerializer(cita, data=request.data, partial=True)
        if serializador.is_valid():
            serializador.save()

            paciente = cita.paciente
            if paciente.citas.filter(estado="no_asistio").count() >= 3:
                print("USUARIO PROCEDIENDO A SER SANCIONADO")
                recepcionistas = Recepcionista.objects.all()

                correos = list(recepcionistas.values_list("usuarioBase__email", flat=True))
                numeroFaltas = paciente.citas.filter(estado="no_asistio").count()

                if correos:
                    send_mail(
                        subject="Aviso de paciente",
                        message=(
                            f"Hola,\n"
                            f"Hay un usuario que ha amontonado una cantidad de {paciente.citas.filter(estado="no_asistio").count()}\n",
                            f"Ese usuario es {paciente.nombre} {paciente.primerApellido} {paciente.segundoApellido} con \n" 
                            f"el DNI {paciente.documentoIdentidad}, y el teléfono {paciente.telefono}\n"
                            "Contacte con el paciente y haga las medidas que crea necesarias.\n"
                            "Si crees que se han confundido, ignora este correo."
                        ),
                        from_email=None,
                        recipient_list=correos,
                        fail_silently=False,
                        html_message=f"""
                        <!DOCTYPE html>
                        <html lang="es">
                        <head>
                            <meta charset="UTF-8">
                            <meta name="viewport" content="width=device-width, initial-scale=1.0">
                            <title>Aviso de paciente</title>
                        </head>
                        <body style="margin: 0; padding: 30px 15px; background-color: #f3f6fa; font-family: Arial, sans-serif; color: #263445;">

                            <div style="max-width: 600px; margin: auto; background-color: #ffffff; border-radius: 12px; overflow: hidden; border: 1px solid #e1e7ef;">

                                <div style="background-color: #176b87; padding: 25px 30px; color: white;">
                                    <h1 style="margin: 0; font-size: 23px;">Omnitheke</h1>
                                    <p style="margin: 8px 0 0; font-size: 14px;">
                                        Sistema de gestión sanitaria
                                    </p>
                                </div>

                                <div style="padding: 30px;">

                                    <div style="background-color: #fff3e0; border-left: 5px solid #e69527; padding: 15px; border-radius: 5px; margin-bottom: 25px;">
                                        <h2 style="margin: 0 0 8px; color: #a65c00; font-size: 18px;">
                                            Aviso de faltas de asistencia
                                        </h2>
                                        <p style="margin: 0; font-size: 14px; color: #76501d;">
                                            Se ha detectado un paciente con tres o más citas no asistidas.
                                        </p>
                                    </div>

                                    <p style="font-size: 15px;">Hola,</p>

                                    <p style="font-size: 15px; line-height: 1.6;">
                                        Se ha detectado que un paciente ha acumulado
                                        <strong style="color: #c46b12;">{numeroFaltas} faltas de asistencia</strong>.
                                        A continuación, se muestran sus datos:
                                    </p>

                                    <div style="background-color: #f7f9fc; padding: 20px; border-radius: 8px; margin: 20px 0;">
                                        <h3 style="margin: 0 0 15px; color: #176b87; font-size: 16px;">
                                            Datos del paciente
                                        </h3>

                                        <p style="margin: 8px 0; font-size: 14px;">
                                            <strong>Nombre:</strong>
                                            {paciente.nombre} {paciente.primerApellido} {paciente.segundoApellido}
                                        </p>

                                        <p style="margin: 8px 0; font-size: 14px;">
                                            <strong>DNI:</strong> {paciente.documentoIdentidad}
                                        </p>

                                        <p style="margin: 8px 0; font-size: 14px;">
                                            <strong>Teléfono:</strong> {paciente.telefono}
                                        </p>

                                        <p style="margin: 8px 0; font-size: 14px;">
                                            <strong>Faltas acumuladas:</strong> {numeroFaltas}
                                        </p>
                                    </div>

                                    <p style="font-size: 14px; line-height: 1.6;">
                                        Por favor, contacte con el paciente y valore las medidas
                                        que considere oportunas.
                                    </p>

                                    <p style="font-size: 14px; line-height: 1.6;">
                                        Si considera que se trata de un error, puede ignorar este aviso
                                        tras comprobar la información.
                                    </p>

                                </div>

                                <div style="background-color: #f3f6fa; padding: 18px 30px; text-align: center;">
                                    <p style="margin: 0; color: #778596; font-size: 12px;">
                                        Este mensaje ha sido generado automáticamente por Omnitheke.
                                    </p>
                                    <p style="margin: 6px 0 0; color: #778596; font-size: 12px;">
                                        Por favor, no responda directamente a este correo.
                                    </p>
                                </div>

                            </div>

                        </body>
                        </html>
                        """
                    )

            return Response(serializador.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializador.errors, status=status.HTTP_400_BAD_REQUEST)

class crearCitaView(APIView):
    permission_classes = [IsAuthenticated, SinPenalizar, ComprobandoCitaExistente]

    @extend_schema(
        summary="POST de una cita",
        description="Crea una cita en la BD",
        request=CitaSerializer,
        responses=CitaSerializer(many=True),
    )
    def post(self, request):
        print(request.data)
        print(self.request.user.paciente)
        print(Calendario.objects.get(doctor_id=request.data["doctor"]).pk)
        
        request.data["calendario"] = Calendario.objects.get(doctor_id=request.data["doctor"]).pk
        request.data["paciente"] = self.request.user.paciente.id
        request.data.pop("doctor")
        
        serializador = CitaSerializer(data=request.data)
        if serializador.is_valid():
            cita = serializador.save()

            channelLayer = get_channel_layer()

            async_to_sync(channelLayer.group_send)(
                "recepcionistas",
                {
                    "type": "cita.actualizada",
                    "tipo": "nueva_cita",
                    "cita_id": cita.id,
                }
            )

            send_mail(
                subject="Nueva cita médica - Omnitheke",
                message=f"""
            Hola, {cita.paciente.nombre}.
            Tiene una nueva cita médica en Omnitheke con el doctor {cita.calendario.doctor.nombre}, el día {cita.fechaInicio.strftime("%d/%m/%Y")} a las {cita.fechaInicio.strftime("%H:%M")} por un caso de \"{cita.motivo}\".

            Gracias por utilizar Omnitheke.
            """,
                from_email=None,
                recipient_list=[cita.paciente.correo],
            )
            return Response(serializador.data, status=status.HTTP_201_CREATED)
        else:
            print(serializador.errors);
            return Response(serializador.errors, status=status.HTTP_400_BAD_REQUEST)

class confirmarCitaView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="PATCH de una cita",
        description="Confirma una cita en la BD",
        request=CitaSerializer,
        responses=CitaSerializer(many=True),
    )
    def patch(self, request, pk):
        cita = Cita.objects.get(pk=pk)

        serializador = CitaSerializer(cita, data=request.data, partial=True)
        if serializador.is_valid():
            cita = serializador.save()

            usuarioId = cita.calendario.doctor.usuarioBase_id
            channelLayer = get_channel_layer()

            def notificarCita():
                async_to_sync(channelLayer.group_send)(
                    f"citas_usuario_{usuarioId}",
                    {
                        "type": "cita.actualizada",
                        "tipo": "cita_aprobada",
                        "cita_id": cita.pk
                    }
                )

            transaction.on_commit(notificarCita)

            return Response(serializador.data, status=status.HTTP_200_OK)
        else:
            print(serializador.errors);
            return Response(serializador.errors, status=status.HTTP_400_BAD_REQUEST)

@extend_schema(
    summary="GET de tus Citas como Doctor de Hoy",
    description="Consigue las citas que tienes programadas para hoy",
    responses=CitaSerializer(many=True),
)
class citasDeTuDoctorView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    
    serializer_class = CitaSerializer


    def get_queryset(self):
        usuarioId = self.request.user
        fechaHoy = timezone.localdate()

        return Cita.objects.filter(fechaInicio__date=fechaHoy, calendario__doctor__usuarioBase=usuarioId)

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]
    
    filterset_fields = [
        "estado",
        "calendario__doctor__especialidad",
    ]
    
    search_fields = [
        "motivo",
        "paciente__nombre",
        "paciente__primerApellido",
        "paciente__segundoApellido",
    ]

@extend_schema(
    summary="GET de todas las Citas ",
    description="Consigue las citas que están programadas para hoy generalmente",
    responses=CitaSerializer(many=True),
)
class todasLasCitasParaHoyView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    
    serializer_class = CitaSerializer


    def get_queryset(self):
        fechaHoy = timezone.localdate()

        return Cita.objects.filter(fechaInicio__date=fechaHoy).annotate(
            ordenEstado=Case(
                When(estado="pendiente", then=Value(0)),
                When(estado="confirmada", then=Value(1)),
                When(estado="completada", then=Value(2)),
                default=Value(3),
                output_field=IntegerField()
            )
        ).order_by("ordenEstado", "fechaInicio")

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]
    
    filterset_fields = [
        "estado",
        "calendario__doctor__especialidad",
    ]
    
    search_fields = [
        "motivo",
        "paciente__nombre",
        "paciente__primerApellido",
        "paciente__segundoApellido",
    ]


class misHorariosView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="GET de mis Horarios",
        description="Consigue tus propios horarios",
        request=HorarioSerializer,
        responses=HorarioSerializer(many=True),
    )
    def get(self, request):
        horarios = Horario.objects.filter(calendario__doctor__usuarioBase=self.request.user).order_by("diaSemana")
        serializador = HorarioSerializer(horarios, many=True)
        return Response(serializador.data)


class horariosView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="GET de los Horarios de un Doctor",
        description="Consigue los horarios de un Doctor",
        request=HorarioSerializer,
        responses=HorarioSerializer(many=True),
    )
    def get(self, request, pk):
        horarios = Horario.objects.filter(calendario__doctor=pk)
        serializador = HorarioSerializer(horarios, many=True)
        return Response(serializador.data)

class crearHorariosView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="POST de Horarios en tu Calendario como Doctor",
        description="Crea tu propio Horario dentro de tu Calendario como Doctor",
    )
    @transaction.atomic
    def put(self, request):
        usuario = request.user
        doctor = Doctor.objects.get(usuarioBase_id=usuario.pk)
        calendario = Calendario.objects.get(doctor=doctor)

        data = request.data.copy()
        for horario in data:
            horario["calendario"] = calendario.pk
        print(data)
        
        serializador = HorarioSerializer(data=data, many=True, partial=False)
        
        if serializador.is_valid():
            Horario.objects.filter(calendario=calendario).delete()
            serializador.save()
            print(serializador.data)
            return Response(serializador.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializador.errors, status=status.HTTP_400_BAD_REQUEST)

class horasDisponiblesView(APIView):
    permission_classes = [IsAuthenticated, SinPenalizar]

    @extend_schema(
        summary="GET de Horas Disponibles en el Calendario de un Doctor",
        description="Consigue las horas disponibles en el Calendario de un Doctor",
        request=HorariosDisponiblesSerializer,
        responses=HorariosDisponiblesSerializer(many=True)
    )
    def get(self, request, pk, fecha):

        fechaEscogida = datetime.strptime(fecha, "%Y-%m-%d").date()
        diaSemana = fechaEscogida.weekday()

        horario = Horario.objects.filter(calendario__doctor_id=pk, diaSemana=diaSemana).first()

        if not horario:
            return Response([])
        else:
            citas = Cita.objects.filter(calendario=horario.calendario,fechaInicio__date=fechaEscogida).exclude(estado="cancelada")

            horasDisponibles = []
            horaInicio = horario.horaInicio.hour
            horaFin = horario.horaFin.hour

            horaActual = timezone.localtime()

            for hora in range(horaInicio, horaFin):

                inicioSlot = datetime.combine(fechaEscogida, time(hour=hora))
                inicioSlot = timezone.make_aware(inicioSlot, timezone.get_current_timezone())

                finSlot = inicioSlot + timedelta(hours=1)

                if inicioSlot > horaActual:
                    citaOcupada = citas.filter(fechaInicio__lt=finSlot, fechaFin__gt=inicioSlot).exists()

                    if not citaOcupada:
                        horasDisponibles.append(f"{hora:02d}:00")

            return Response(horasDisponibles)
    
