import re
from datetime import date, datetime
from django.contrib.auth.hashers import make_password, check_password

PARENTESCOS_CONTACTO = ("Padre", "Madre", "Hermano(a)", "Otro familiar")
GRUPOS_SANGUINEOS = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", "No sabe / No informado")
PATRON_NOMBRE = re.compile(r"^[^\W\d_]+(?:[ '\-’][^\W\d_]+)*$", re.UNICODE)
PATRON_CORREO = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
PATRON_TELEFONO_CHILENO = re.compile(r"^(?:\+?56)?9\d{8}$")

LIMITES_CAMPOS = {
    "telefono": 20, "direccion": 160, "fecha_nacimiento": 10,
    "alergias": 250, "enfermedades": 250, "medicamentos": 250,
    "grupo_sanguineo": 24, "otros_antecedentes": 1000,
    "nombre_contacto": 100, "asunto": 120, "mensaje": 2000, "respuesta": 2000,
}

def generar_hash_contrasena(raw):
    """Gestiona la operación generar hash contrasena dentro de ViaSOS."""
    return make_password(raw)

def verificar_contrasena(raw, encoded):
    """Gestiona la operación verificar contrasena dentro de ViaSOS."""
    return check_password(raw, encoded)

def validar_nombre_persona(value, maximum=100):
    """Gestiona la operación validar nombre persona dentro de ViaSOS."""
    value = (value or "").strip()
    return bool(value and len(value) <= maximum and PATRON_NOMBRE.fullmatch(value))

def normalizar_correo(value):
    """Gestiona la operación normalizar correo dentro de ViaSOS."""
    return (value or "").strip().casefold()

def validar_correo(value):
    """Gestiona la operación validar correo dentro de ViaSOS."""
    value = normalizar_correo(value)
    return len(value) <= 254 and bool(PATRON_CORREO.fullmatch(value))

def normalizar_telefono_chileno(phone):
    """Acepta móvil chileno 9XXXXXXXX, 569XXXXXXXX o +569XXXXXXXX."""
    raw = (phone or "").strip()
    if not raw:
        return ""
    if not re.fullmatch(r"\+?[0-9\s().-]+", raw):
        return None
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 9 and digits.startswith("9"):
        return "+56" + digits
    if len(digits) == 11 and digits.startswith("569"):
        return "+" + digits
    return None

def validar_telefono_chileno(phone):
    """Gestiona la operación valid chilean phone dentro de ViaSOS."""
    return normalizar_telefono_chileno(phone) is not None and bool(normalizar_telefono_chileno(phone))

def interpretar_fecha_nacimiento(value, today=None):
    """Fecha opcional ISO YYYY-MM-DD; devuelve date o None. Rechaza fechas futuras."""
    value = (value or "").strip()
    if not value:
        return None
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise ValueError("La fecha de nacimiento no es válida. Selecciona una fecha del calendario.")
    if parsed.isoformat() != value:
        raise ValueError("La fecha de nacimiento debe tener un formato válido.")
    if parsed > (today or date.today()):
        raise ValueError("La fecha de nacimiento no puede ser futura.")
    return parsed

def limpiar_texto(value, maximum, required=False, allow_newlines=False):
    """Gestiona la operación limpiar texto dentro de ViaSOS."""
    if not isinstance(value, str):
        raise ValueError("El formato de uno de los campos no es válido.")
    value = value.strip()
    if required and not value:
        raise ValueError("Completa todos los campos obligatorios.")
    if len(value) > maximum:
        raise ValueError(f"El texto supera el máximo permitido de {maximum} caracteres.")
    if any(ord(ch) < 32 and ch not in ("\n", "\t") for ch in value):
        raise ValueError("El texto contiene caracteres no permitidos.")
    if not allow_newlines and ("\n" in value or "\r" in value):
        raise ValueError("El campo contiene saltos de línea no permitidos.")
    return value
