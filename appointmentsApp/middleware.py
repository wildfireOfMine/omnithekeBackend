
from urllib.parse import parse_qs
from channels.middleware import BaseMiddleware
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.authentication import JWTAuthentication


@database_sync_to_async
def obtenerUsuario(token):
    autenticacion = JWTAuthentication()

    try:
        tokenValidado = autenticacion.get_validated_token(token)
        return autenticacion.get_user(tokenValidado)
    except Exception:
        return AnonymousUser()

class JWTAuthMiddleware(BaseMiddleware):

    async def __call__(self, scope, receive, send):
        parametros = parse_qs(scope["query_string"].decode("utf-8"))

        tokens = parametros.get("token", [])
        usuario = AnonymousUser()

        if tokens:
            usuario = await obtenerUsuario(tokens[0])

        scope["user"] = usuario

        return await super().__call__(scope, receive, send)


def JWTAuthMiddlewareStack(inner):
    return JWTAuthMiddleware(inner)