import secrets
import re
from datetime import datetime
from django.utils import timezone

def fecha_hora_actual():
    """Gestiona la operación fecha hora actual dentro de ViaSOS."""
    return timezone.now()

def nuevo_token():
    """Gestiona la operación nuevo token dentro de ViaSOS."""
    return secrets.token_urlsafe(24)

def limpiar_datos_usuario(user):
    """Gestiona la operación limpiar datos usuario dentro de ViaSOS."""
    if not user:
        return None
    user = dict(user)
    user.pop("hash_contrasena", None)
    user.pop("hash_respuesta_secreta", None)
    user.pop("pregunta_secreta", None)
    user.pop("correo_normalizado", None)
    user.pop("_id", None)
    return user


def normalizar_telefono_sms(telefono):
    """Limpia un teléfono para un enlace sms:, conservando un + inicial."""
    original = str(telefono or "").strip()
    digitos = re.sub(r"\\D", "", original)
    if not digitos:
        return ""
    return ("+" if original.startswith("+") else "") + digitos
