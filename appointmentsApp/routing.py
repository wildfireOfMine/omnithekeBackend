from django.urls import path
from . import consumers

websocket_urlpatterns = [
    path("ws/test/", consumers.TestConsumer.as_asgi()),
    path("ws/citasRecepcionista/", consumers.CitasRecepcionistaConsumer.as_asgi()),
    path("ws/citasDoctor/", consumers.CitasDoctorConsumer.as_asgi()),
]