import json
from channels.generic.websocket import WebsocketConsumer
from channels.generic.websocket import AsyncJsonWebsocketConsumer

class TestConsumer(WebsocketConsumer):

    def connect(self):
        print("HOLA")
        self.accept()
        print("CONEXIÓN ACEPTADA")

        self.send(text_data=json.dumps({
            "mensaje": "Conexión aceptada"
        }))


    def disconnect(self, close_code):
        print("ADIÓS")

class CitasRecepcionistaConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):
        print(self)
        print(self.__dict__)
        usuario = self.scope["user"]

        if usuario.is_authenticated and usuario.rol == "recepcionista":

            self.grupoCitas = "recepcionistas"

            await self.channel_layer.group_add(self.grupoCitas, self.channel_name)
            await self.accept()

            print(f"Recepcionista conectado: {usuario.pk}")
        else:
            await self.close()

    async def disconnect(self, close_code):
        if hasattr(self, "grupoCitas"):
            await self.channel_layer.group_discard(self.grupoCitas, self.channel_name)

    async def cita_actualizada(self, event):
        print(event)
        print(self)

        await self.send_json({
            "tipo": event["tipo"],
            "cita_id": event["cita_id"]
        })

class CitasDoctorConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):
        print(self)
        print(self.__dict__)
        usuario = self.scope["user"]

        if usuario.is_authenticated and usuario.rol == "doctor":

            self.grupoCitas = f"citas_usuario_{usuario.pk}"

            await self.channel_layer.group_add(self.grupoCitas, self.channel_name)
            await self.accept()

            print(f"Doctor conectado: {usuario.pk}")
        else:
            await self.close()

    async def disconnect(self, close_code):
        if hasattr(self, "grupoCitas"):
            await self.channel_layer.group_discard(self.grupoCitas, self.channel_name)

    async def cita_actualizada(self, event):
        print(event)
        print(self)

        await self.send_json({
            "tipo": event["tipo"],
            "cita_id": event["cita_id"]
        })