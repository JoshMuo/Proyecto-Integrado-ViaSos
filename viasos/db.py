import os
from functools import lru_cache
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

@lru_cache(maxsize=1)
def obtener_cliente():
    """Gestiona la operación obtener cliente dentro de ViaSOS."""
    uri = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017/")
    return MongoClient(uri, serverSelectionTimeoutMS=2500)

def obtener_base_datos():
    """Gestiona la operación obtener base datos dentro de ViaSOS."""
    name = os.getenv("MONGODB_DATABASE", "viasos")
    return obtener_cliente()[name]

def comprobar_base_datos():
    """Gestiona la operación comprobar base datos dentro de ViaSOS."""
    obtener_cliente().admin.command("ping")
    return True


def crear_indices():
    """Crea índices de forma repetible y detiene el inicio si existen registros duplicados."""
    database = obtener_base_datos()
    # Normaliza los correos y nombres heredados antes de crear índices únicos.
    for user in database.usuarios.find({}, {"correo_electronico": 1, "correo_normalizado": 1}):
        email = str(user.get("correo_electronico", "")).strip().casefold()
        if email and user.get("correo_normalizado") != email:
            database.usuarios.update_one({"_id": user["_id"]}, {"$set": {"correo_normalizado": email}})
    for qr in database.qrs.find({}, {"nombre": 1, "nombre_normalizado": 1}):
        normalized = " ".join(str(qr.get("nombre", "")).split()).casefold()
        if normalized and qr.get("nombre_normalizado") != normalized:
            database.qrs.update_one({"_id": qr["_id"]}, {"$set": {"nombre_normalizado": normalized}})
    # Reordena las posiciones de los contactos de cada titular antes de crear el índice único.
    owner_ids = database.contactos.distinct("usuario_id")
    for owner_id in owner_ids:
        contacts = list(database.contactos.find({"usuario_id": owner_id}).sort([("posicion", 1), ("fecha_creacion", 1)]))
        if len(contacts) > 3:
            raise RuntimeError(
                f"El usuario {owner_id} tiene más de tres contactos. Corrige esos datos antes de iniciar ViaSOS."
            )
        for position, contact in enumerate(contacts, 1):
            if contact.get("posicion") != position:
                database.contactos.update_one({"_id": contact["_id"]}, {"$set": {"posicion": position}})
    qr_owners = database.qrs.distinct("usuario_id")
    for owner_id in qr_owners:
        owner_qrs = list(database.qrs.find({"usuario_id": owner_id}).sort("fecha_creacion", 1))
        if len(owner_qrs) > 3:
            raise RuntimeError(
                f"El usuario {owner_id} tiene más de tres QR. Corrige esos registros antes de iniciar ViaSOS."
            )
        for slot, qr in enumerate(owner_qrs, 1):
            if qr.get("cupo") != slot:
                database.qrs.update_one({"_id": qr["_id"]}, {"$set": {"cupo": slot}})
    try:
        database.usuarios.create_index("correo_normalizado", unique=True, sparse=True, name="uniq_usuario_email_normalizado")
        database.qrs.create_index([("usuario_id", 1), ("nombre_normalizado", 1)], unique=True, name="uniq_qr_nombre_por_usuario")
        database.qrs.create_index([("usuario_id", 1), ("cupo", 1)], unique=True, name="uniq_qr_slot_por_usuario")
        database.contactos.create_index([("usuario_id", 1), ("posicion", 1)], unique=True, name="uniq_contacto_posicion_usuario")
        database.notificaciones.create_index([("usuario_id", 1), ("fecha_creacion", -1)], name="idx_notificaciones_usuario_fecha")
        database.soporte.create_index([("usuario_id", 1), ("fecha_creacion", -1)], name="idx_soporte_usuario_fecha")
        database.registros_admin.create_index([("fecha_creacion", -1)], name="idx_registros_admin_fecha")
        database.registros_admin.create_index("fecha_expiracion", expireAfterSeconds=0, name="ttl_registros_admin")
        database.intentos_acceso.create_index("fecha_expiracion", expireAfterSeconds=0, name="ttl_intentos_acceso")
    except Exception as exc:
        if getattr(exc, "code", None) == 11000:
            raise RuntimeError(
                "No se pudieron crear índices únicos: hay correos, nombres QR o posiciones de contactos duplicados. "
                "Revisa y corrige esos registros antes de iniciar ViaSOS."
            ) from exc
        raise
