"""Migra colecciones y atributos heredados al esquema íntegramente en español.

La migración conserva los identificadores y valores de los documentos. Si detecta
colisiones entre una clave antigua y su equivalente en español, se detiene para
evitar sobrescribir información. Ejecutar una copia de seguridad antes de usar.
"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from viasos.db import obtener_base_datos, comprobar_base_datos

RENOMBRES_COLECCIONES = {"users":"usuarios", "profiles":"perfiles", "contacts":"contactos", "faqs":"preguntas", "notifications":"notificaciones", "support":"soporte", "admin_logs":"registros_admin", "login_attempts":"intentos_acceso"}
RENOMBRES_CAMPOS = {
"user_id":"usuario_id", "name":"nombre", "surname":"apellido", "email":"correo_electronico", "normalized_email":"correo_normalizado", "password_hash":"hash_contrasena", "secret_question":"pregunta_secreta", "secret_answer_hash":"hash_respuesta_secreta", "role":"rol", "status":"estado", "created_at":"fecha_creacion", "updated_at":"fecha_actualizacion", "expires_at":"fecha_expiracion", "locked_until":"bloqueado_hasta", "count":"cantidad", "personal":"datos_personales", "medical":"datos_medicos", "privacy":"privacidad", "birth_date":"fecha_nacimiento", "phone":"telefono", "address":"direccion", "photo":"fotografia", "allergies":"alergias", "conditions":"enfermedades", "medications":"medicamentos", "blood_type":"grupo_sanguineo", "other":"otros_antecedentes", "position":"posicion", "relationship":"parentesco", "description":"descripcion", "normalized_name":"nombre_normalizado", "slot":"cupo", "suspended_by_admin":"suspendido_por_administrador", "admin_previous_status":"estado_anterior_administrador", "suspended_by_owner":"suspendido_por_titular", "text":"texto", "read":"leido", "subject":"asunto", "body":"mensaje", "reply":"respuesta", "actor_id":"administrador_id", "actor_email":"correo_administrador", "action":"accion", "target_type":"tipo_objetivo", "target_id":"identificador_objetivo", "key":"clave", "value":"valor", "question":"pregunta", "answer":"respuesta", "published":"publicado", "mode":"modalidad"}
VALORES = {"active":"activo", "suspended":"suspendido", "user":"usuario", "admin":"administrador", "pending":"pendiente", "in_review":"en_revision", "resolved":"resuelto"}

def transformar_documento(documento):
    """Renombra recursivamente claves y valores controlados del esquema."""
    if isinstance(documento, list):
        return [transformar_documento(elemento) for elemento in documento]
    if not isinstance(documento, dict):
        return VALORES.get(documento, documento) if isinstance(documento, str) else documento
    resultado = {}
    for clave, valor in documento.items():
        nueva = RENOMBRES_CAMPOS.get(clave, clave)
        if nueva in resultado:
            raise RuntimeError(f"Colisión de campos al migrar '{clave}' a '{nueva}'. No se modificaron los documentos.")
        resultado[nueva] = transformar_documento(valor)
    return resultado

base = obtener_base_datos()
comprobar_base_datos()

# El módulo de configuración del sistema (modalidad WhatsApp) fue retirado.
# Estas colecciones solo contenían esa preferencia y ya no forman parte de ViaSOS.
for coleccion_obsoleta in ("configuracion", "settings"):
    if coleccion_obsoleta in base.list_collection_names():
        base[coleccion_obsoleta].drop()
        print(f"Colección obsoleta eliminada: {coleccion_obsoleta}")

# Primera pasada: validar todas las transformaciones antes de escribir cambios.
# Esto evita una migración parcial si existe una colisión de atributos.
for nombre in base.list_collection_names():
    for documento in base[nombre].find({}):
        transformar_documento(documento)

# Segunda pasada: renombrar las colecciones heredadas. Si ambas existen,
# se conservan los documentos del destino y se agregan los identificadores faltantes.
for anterior, nuevo in RENOMBRES_COLECCIONES.items():
    existentes = base.list_collection_names()
    if anterior not in existentes or anterior == nuevo:
        continue
    if nuevo not in existentes:
        base[anterior].rename(nuevo)
    else:
        for documento in base[anterior].find({}):
            if base[nuevo].find_one({"_id": documento.get("_id")}) is None:
                base[nuevo].insert_one(documento)
        base[anterior].drop()
    print(f"Colección migrada: {anterior} -> {nuevo}")

# Antes de cambiar nombres de atributos se eliminan índices heredados que
# apuntan a campos ingleses. El iniciador los reconstruye con crear_indices.py.
for nombre in base.list_collection_names():
    coleccion = base[nombre]
    for indice, detalle in coleccion.index_information().items():
        if indice == "_id_":
            continue
        campos_indice = {campo for campo, _orden in detalle.get("key", [])}
        if campos_indice.intersection(RENOMBRES_CAMPOS):
            coleccion.drop_index(indice)
            print(f"Índice heredado eliminado para reconstrucción: {nombre}.{indice}")

# Tercera pasada: reemplazar los documentos por su estructura en español.
for nombre in base.list_collection_names():
    coleccion = base[nombre]
    for documento in coleccion.find({}):
        transformado = transformar_documento(documento)
        if transformado != documento:
            coleccion.replace_one({"_id": documento["_id"]}, transformado)
    print(f"Atributos revisados: {nombre}")
print("Migración al esquema en español completada.")
