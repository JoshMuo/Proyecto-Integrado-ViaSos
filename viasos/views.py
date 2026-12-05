import os, io, re, hashlib, secrets
from datetime import datetime, timedelta
import qrcode
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.http import HttpResponse, HttpResponseForbidden, Http404
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST, require_http_methods
from django.utils import timezone
from django.views.decorators.cache import never_cache
from .db import obtener_base_datos, comprobar_base_datos
from .security import (generar_hash_contrasena, verificar_contrasena, validar_nombre_persona, validar_correo, normalizar_correo,
                       normalizar_telefono_chileno, interpretar_fecha_nacimiento, limpiar_texto, PARENTESCOS_CONTACTO, GRUPOS_SANGUINEOS)
from .utils import nuevo_token, limpiar_datos_usuario, fecha_hora_actual, normalizar_telefono_sms

def usuario_actual(request):
    """Obtiene la cuenta autenticada desde la sesión y comprueba que siga activa."""
    uid = request.session.get("id_usuario")
    if not uid:
        return None
    usuario = obtener_base_datos().usuarios.find_one({"_id": uid, "estado": "activo"})
    if not usuario:
        request.session.flush()
        return None
    return usuario

def inicio(request):
    """Muestra la página pública de inicio de ViaSOS."""
    return render(request, "home.html", {"user": usuario_actual(request)})

def registrar_cuenta(request):
    """Valida los datos del formulario, crea la cuenta y genera su perfil inicial."""
    allowed_questions = {
        "¿Cuál es el nombre de tu primera mascota?",
        "¿En qué ciudad naciste?",
        "¿Cuál es el nombre de tu primera escuela?",
    }
    if request.method == "POST":
        nombre = request.POST.get("nombre", "").strip()
        apellido = request.POST.get("apellido", "").strip()
        correo = normalizar_correo(request.POST.get("correo_electronico", ""))
        contrasena = request.POST.get("contrasena", "")
        confirmacion = request.POST.get("confirmar_contrasena", "")
        pregunta_secreta = request.POST.get("pregunta_secreta", "").strip()
        respuesta_secreta = request.POST.get("respuesta_secreta", "").strip().casefold()
        coincidencia_personal = any(
            len(term.strip()) >= 3 and term.strip().casefold() in contrasena.casefold()
            for term in (nombre, apellido, correo.split("@")[0]) if term.strip()
        )
        contrasena_valida = (
            12 <= len(contrasena) <= 128
            and re.search(r"[A-Z]", contrasena) and re.search(r"[a-z]", contrasena)
            and re.search(r"[0-9]", contrasena) and re.search(r"[^A-Za-z0-9]", contrasena)
            and not coincidencia_personal
        )
        error_validacion = None
        if not all([nombre, apellido, correo, contrasena, pregunta_secreta, respuesta_secreta]) or request.POST.get("acepta_terminos") != "on":
            error_validacion = "Completa los campos obligatorios y acepta los términos y la política de privacidad."
        elif not validar_nombre_persona(nombre, 50) or not validar_nombre_persona(apellido, 60):
            error_validacion = "Nombre y apellido deben contener solo letras y separadores habituales."
        elif not validar_correo(correo):
            error_validacion = "Ingresa un correo electrónico válido."
        elif len(respuesta_secreta) > 100:
            error_validacion = "La respuesta secreta supera el máximo de 100 caracteres."
        elif pregunta_secreta not in allowed_questions:
            error_validacion = "Selecciona una pregunta de seguridad disponible."
        elif contrasena != confirmacion:
            error_validacion = "Las contraseñas no coinciden."
        elif not contrasena_valida:
            error_validacion = "La contraseña debe tener 12 caracteres, mayúsculas, minúsculas, números y símbolos, sin datos personales evidentes."
        if error_validacion:
            messages.error(request, error_validacion)
        else:
            db = obtener_base_datos()
            identificador_usuario = nuevo_token()
            usuario_insertado = False
            try:
                if db.usuarios.find_one({"correo_normalizado": correo}) or db.usuarios.find_one({"correo_electronico": correo}):
                    messages.error(request, "No se pudo crear la cuenta. Comprueba los datos ingresados.")
                else:
                    db.usuarios.insert_one({
                        "_id": identificador_usuario, "nombre": nombre, "apellido": apellido, "correo_electronico": correo, "correo_normalizado": correo,
                        "hash_contrasena": generar_hash_contrasena(contrasena),
                        "pregunta_secreta": pregunta_secreta,
                        "hash_respuesta_secreta": generar_hash_contrasena(respuesta_secreta),
                        "rol": "usuario", "estado": "activo", "fecha_creacion": fecha_hora_actual()
                    })
                    usuario_insertado = True
                    db.perfiles.update_one({"usuario_id": identificador_usuario}, {"$set": {
                        "usuario_id": identificador_usuario,
                        "datos_personales": {"nombre": nombre, "apellido": apellido, "fecha_nacimiento": "", "telefono": "", "direccion": "", "fotografia": ""},
                        "datos_medicos": {"alergias": "", "enfermedades": "", "medicamentos": "", "grupo_sanguineo": "", "otros_antecedentes": ""},
                        "privacidad": {"fecha_nacimiento": False, "telefono": False, "direccion": False, "fotografia": False,
                                    "alergias": False, "enfermedades": False, "medicamentos": False, "grupo_sanguineo": False, "otros_antecedentes": False},
                        "fecha_actualizacion": fecha_hora_actual()
                    }}, upsert=True)
                    request.session.flush()
                    request.session["id_usuario"] = identificador_usuario
                    return redirect("panel_usuario")
            except Exception:
                if usuario_insertado:
                    db.perfiles.delete_one({"usuario_id": identificador_usuario})
                    db.usuarios.delete_one({"_id": identificador_usuario})
                messages.error(request, "No fue posible crear la cuenta. Comprueba si el correo ya está registrado.")
    datos_formulario = {
        "nombre": request.POST.get("nombre", "") if request.method == "POST" else "",
        "apellido": request.POST.get("apellido", "") if request.method == "POST" else "",
        "correo_electronico": request.POST.get("correo_electronico", "") if request.method == "POST" else "",
        "pregunta_secreta": request.POST.get("pregunta_secreta", "") if request.method == "POST" else "",
    }
    return render(request, "register.html", {"form_data": datos_formulario})


def iniciar_sesion(request):
    """Verifica las credenciales y aplica el límite de intentos fallidos de acceso."""
    if request.method == "POST":
        correo = normalizar_correo(request.POST.get("correo_electronico", ""))
        contrasena = request.POST.get("contrasena", "")
        # Identificador no reversible de la combinación correo/IP para limitar fuerza bruta.
        direccion_ip = request.META.get("REMOTE_ADDR", "unknown")
        identificador_intento = hashlib.sha256(f"{correo}|{direccion_ip}".encode("utf-8")).hexdigest()
        db = obtener_base_datos()
        intentos = db.intentos_acceso.find_one({"_id": identificador_intento}) or {}
        bloqueado_hasta = intentos.get("bloqueado_hasta")
        hora_actual = fecha_hora_actual()
        # PyMongo devuelve fechas UTC sin zona horaria por defecto; se armonizan antes de compararlas.
        if bloqueado_hasta and getattr(bloqueado_hasta, "tzinfo", None) is None:
            bloqueado_hasta = bloqueado_hasta.replace(tzinfo=hora_actual.tzinfo)
        if bloqueado_hasta and bloqueado_hasta > hora_actual:
            messages.error(request, "No fue posible iniciar sesión. Espera unos minutos e inténtalo nuevamente.")
            return render(request, "login.html")
        usuario = db.usuarios.find_one({"correo_normalizado": correo}) or db.usuarios.find_one({"correo_electronico": correo})
        if usuario and usuario.get("estado") == "activo" and verificar_contrasena(contrasena, usuario.get("hash_contrasena", "")):
            db.intentos_acceso.delete_one({"_id": identificador_intento})
            request.session.flush()
            request.session["id_usuario"] = usuario["_id"]
            return redirect("panel_administrativo" if usuario.get("rol") == "administrador" else "panel_usuario")
        cantidad = int(intentos.get("cantidad", 0)) + 1
        actualizacion = {"cantidad": cantidad, "fecha_actualizacion": fecha_hora_actual(), "fecha_expiracion": fecha_hora_actual() + timedelta(days=1)}
        if cantidad >= 5:
            actualizacion["bloqueado_hasta"] = fecha_hora_actual() + timedelta(minutes=15)
            actualizacion["cantidad"] = 0
        db.intentos_acceso.update_one({"_id": identificador_intento}, {"$set": actualizacion}, upsert=True)
        messages.error(request, "Correo o contraseña incorrectos, o cuenta no disponible.")
    return render(request, "login.html")

@require_POST
def cerrar_sesion(request):
    """Invalida la sesión actual y devuelve al visitante a la página de inicio."""
    request.session.flush()
    return redirect("inicio")

@never_cache
def panel_usuario(request):
    """Carga el perfil, contactos, códigos QR, notificaciones y solicitudes del titular."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    if usuario.get("rol") == "administrador":
        return redirect("panel_administrativo")
    db = obtener_base_datos()
    perfil = db.perfiles.find_one({"usuario_id": usuario["_id"]}) or {
        "datos_personales": {}, "datos_medicos": {}, "privacidad": {}
    }
    codigos_qr_originales = list(db.qrs.find({"usuario_id": usuario["_id"]}).sort("fecha_creacion", -1))
    codigos_qr = [{
        "token": codigo_qr["_id"],
        "nombre": codigo_qr.get("nombre", "Código QR"),
        "descripcion": codigo_qr.get("descripcion", ""),
        "estado": codigo_qr.get("estado", "activo"),
        "fecha_creacion": codigo_qr.get("fecha_creacion"),
    } for codigo_qr in codigos_qr_originales]
    contactos = list(db.contactos.find({"usuario_id": usuario["_id"]}).sort("posicion", 1))
    # Progreso basado en datos realmente guardados: identidad, datos personales,
    # información médica y al menos un contacto de emergencia.
    valores_completitud = [
        usuario.get("nombre"), usuario.get("apellido"),
        perfil.get("datos_personales", {}).get("telefono"),
        perfil.get("datos_personales", {}).get("direccion"),
        perfil.get("datos_personales", {}).get("fecha_nacimiento"),
        perfil.get("datos_medicos", {}).get("alergias"),
        perfil.get("datos_medicos", {}).get("enfermedades"),
        perfil.get("datos_medicos", {}).get("medicamentos"),
        perfil.get("datos_medicos", {}).get("grupo_sanguineo"),
        perfil.get("datos_medicos", {}).get("otros_antecedentes"),
        contactos[0].get("nombre") if contactos else "",
    ]
    porcentaje_perfil = round(sum(bool(str(value).strip()) for value in valores_completitud) / len(valores_completitud) * 100)
    notificaciones = list(db.notificaciones.find({"usuario_id": usuario["_id"]}).sort("fecha_creacion", -1).limit(10))
    solicitudes = list(db.soporte.find({"usuario_id": usuario["_id"]}).sort("fecha_creacion", -1).limit(5))
    etiquetas_privacidad = [
        ("telefono", "Teléfono personal"), ("direccion", "Dirección"), ("fecha_nacimiento", "Fecha de nacimiento"),
        ("alergias", "Alergias"), ("enfermedades", "Enfermedades crónicas"),
        ("medicamentos", "Medicamentos"), ("grupo_sanguineo", "Tipo de sangre"), ("otros_antecedentes", "Otra información")
    ]
    opciones_privacidad = [
        {"field": field, "label": label, "checked": bool(perfil.get("privacidad", {}).get(field, False))}
        for field, label in etiquetas_privacidad
    ]
    return render(request, "dashboard.html", {
        "user": limpiar_datos_usuario(usuario), "profile": perfil, "qrs": codigos_qr, "contacts": contactos,
        "notifications": notificaciones, "tickets": solicitudes,
        "qr_count": len(codigos_qr), "privacy_options": opciones_privacidad, "profile_completion": porcentaje_perfil,
         "base_url": os.getenv("LOCAL_BASE_URL", "http://127.0.0.1:8000"),
        "today": timezone.localdate().isoformat(), "blood_type_options": GRUPOS_SANGUINEOS
    })

@require_POST
def guardar_perfil(request):
    """Valida y guarda los antecedentes personales, médicos y preferencias de privacidad."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    db = obtener_base_datos()
    try:
        telefono_original = limpiar_texto(request.POST.get("telefono", ""), 20)
        telefono = normalizar_telefono_chileno(telefono_original)
        if telefono_original and not telefono:
            raise ValueError("Ingresa un teléfono móvil chileno válido, por ejemplo +56 9 1234 5678.")
        direccion = limpiar_texto(request.POST.get("direccion", ""), 160)
        fecha_original = limpiar_texto(request.POST.get("fecha_nacimiento", ""), 10)
        fecha_nacimiento = interpretar_fecha_nacimiento(fecha_original, today=timezone.localdate())
        datos_medicos = {
            "alergias": limpiar_texto(request.POST.get("alergias", ""), 250),
            "enfermedades": limpiar_texto(request.POST.get("enfermedades", ""), 250),
            "medicamentos": limpiar_texto(request.POST.get("medicamentos", ""), 250),
            "otros_antecedentes": limpiar_texto(request.POST.get("otros_antecedentes", ""), 1000, allow_newlines=True),
        }
        grupo_sanguineo = limpiar_texto(request.POST.get("grupo_sanguineo", ""), 24)
        if grupo_sanguineo and grupo_sanguineo not in GRUPOS_SANGUINEOS:
            raise ValueError("Selecciona un tipo de sangre de la lista.")
        datos_medicos["grupo_sanguineo"] = grupo_sanguineo
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect("/panel/#mi-informacion")
    datos_personales = {"telefono": telefono or "", "direccion": direccion, "fecha_nacimiento": fecha_nacimiento.isoformat() if fecha_nacimiento else ""}
    campos = ["telefono", "direccion", "fecha_nacimiento", "alergias", "enfermedades", "medicamentos", "grupo_sanguineo", "otros_antecedentes"]
    privacidad = {clave: request.POST.get("public_" + clave) == "on" for clave in campos}
    db.perfiles.update_one(
        {"usuario_id": usuario["_id"]},
        {"$set": {"usuario_id": usuario["_id"],
                  "datos_personales": {"nombre": usuario["nombre"], "apellido": usuario["apellido"], **datos_personales},
                  "datos_medicos": datos_medicos, "privacidad": privacidad, "fecha_actualizacion": fecha_hora_actual()}},
        upsert=True
    )
    messages.success(request, "Información actualizada.")
    return redirect("panel_usuario")

def valores_formulario_contacto(request):
    """Valida los datos enviados para crear o modificar un contacto de emergencia."""
    try:
        nombre = limpiar_texto(request.POST.get("nombre", ""), 100, required=True)
        if not validar_nombre_persona(nombre, 100):
            raise ValueError("El nombre del contacto solo puede contener letras y separadores habituales.")
        telefono_original = limpiar_texto(request.POST.get("telefono", ""), 20, required=True)
        telefono = normalizar_telefono_chileno(telefono_original)
        if not telefono:
            raise ValueError("Ingresa un teléfono móvil chileno válido, por ejemplo +56 9 1234 5678.")
        relationship = limpiar_texto(request.POST.get("parentesco", ""), 30, required=True)
        if relationship not in PARENTESCOS_CONTACTO:
            raise ValueError("Selecciona un parentesco de la lista.")
        return {"nombre": nombre, "telefono": telefono, "parentesco": relationship}
    except ValueError as exc:
        return {"_error": str(exc)}


@require_POST
def agregar_contacto_emergencia(request):
    """Registra un contacto si el titular no supera el máximo permitido."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    db = obtener_base_datos()
    cantidad = db.contactos.count_documents({"usuario_id": usuario["_id"]})
    if cantidad >= 3:
        messages.error(request, "Puedes registrar un máximo de 3 contactos de emergencia.")
        return redirect("/panel/#contactos")
    valores = valores_formulario_contacto(request)
    if not valores or valores.get("_error"):
        messages.error(request, valores.get("_error", "Completa el nombre, teléfono y parentesco del contacto."))
        return redirect("/panel/#contactos")
    try:
        db.contactos.insert_one({
            "usuario_id": usuario["_id"],
            **valores,
            "posicion": cantidad + 1,
            "fecha_creacion": fecha_hora_actual(),
            "fecha_actualizacion": fecha_hora_actual(),
        })
    except Exception:
        messages.error(request, "No se pudo agregar el contacto. Comprueba que no hayas alcanzado el máximo de tres.")
        return redirect("/panel/#contactos")
    messages.success(request, "Contacto de emergencia agregado.")
    return redirect("/panel/#contactos")


@require_POST
def actualizar_contacto_emergencia(request, posicion):
    """Actualiza un contacto perteneciente exclusivamente al usuario autenticado."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    valores = valores_formulario_contacto(request)
    if not valores or valores.get("_error"):
        messages.error(request, valores.get("_error", "Completa el nombre, teléfono y parentesco del contacto."))
        return redirect("/panel/#contactos")
    result = obtener_base_datos().contactos.update_one(
        {"usuario_id": usuario["_id"], "posicion": posicion},
        {"$set": {**valores, "fecha_actualizacion": fecha_hora_actual()}},
    )
    if result.matched_count:
        messages.success(request, "Contacto de emergencia actualizado.")
    else:
        messages.error(request, "No se encontró ese contacto.")
    return redirect("/panel/#contactos")


@require_POST
def eliminar_contacto_emergencia(request, posicion):
    """Elimina un contacto y reorganiza las posiciones restantes."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    db = obtener_base_datos()
    result = db.contactos.delete_one({"usuario_id": usuario["_id"], "posicion": posicion})
    if result.deleted_count:
        # Reordena los contactos restantes para mantener posiciones consecutivas.
        restantes = list(db.contactos.find({"usuario_id": usuario["_id"]}).sort("posicion", 1))
        for indice, contact in enumerate(restantes, 1):
            db.contactos.update_one({"_id": contact["_id"]}, {"$set": {"posicion": indice}})
        messages.success(request, "Contacto de emergencia eliminado.")
    else:
        messages.error(request, "No se encontró ese contacto.")
    return redirect("/panel/#contactos")

@require_POST
def crear_codigo_qr(request):
    """Crea un código QR único, controla nombres duplicados y respeta el máximo de tres."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    db = obtener_base_datos()
    existentes = list(db.qrs.find({"usuario_id": usuario["_id"]}))
    if len(existentes) >= 3:
        messages.error(request, "Ya tienes 3 códigos QR. Elimina uno para crear otro.")
        return redirect("/panel/#mis-qrs")
    try:
        nombre = limpiar_texto(request.POST.get("nombre", ""), 40)
        descripcion = limpiar_texto(request.POST.get("descripcion", ""), 120)
        if not nombre:
            nombres_usados = {" ".join(str(q.get("nombre", "")).split()).casefold() for q in existentes}
            sufijo = 1
            while f"mi qr {sufijo}" in nombres_usados:
                sufijo += 1
            nombre = f"Mi QR {sufijo}"
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect("/panel/#mis-qrs")
    nombre = " ".join(nombre.split())
    nombre_normalizado = nombre.casefold()
    if any(" ".join(str(codigo_qr.get("nombre_normalizado", codigo_qr.get("nombre", ""))).strip().split()).casefold() == nombre_normalizado for codigo_qr in existentes):
        messages.error(request, "ERROR, NOMBRE DEL QR DUPLICADO")
        return redirect("/panel/#mis-qrs")
    cupos_usados = {int(codigo_qr.get("cupo", indice + 1)) for indice, codigo_qr in enumerate(existentes)}
    cupos_disponibles = [cupo for cupo in (1, 2, 3) if cupo not in cupos_usados]
    if not cupos_disponibles:
        messages.error(request, "Ya tienes 3 códigos QR. Elimina uno para crear otro.")
        return redirect("/panel/#mis-qrs")
    cupo = cupos_disponibles[0]
    token = nuevo_token()
    try:
        db.qrs.insert_one({
            "_id": token, "usuario_id": usuario["_id"], "cupo": cupo,
            "nombre": nombre, "nombre_normalizado": nombre_normalizado,
            "descripcion": descripcion, "estado": "activo", "fecha_creacion": fecha_hora_actual()
        })
    except Exception as exc:
        from pymongo.errors import DuplicateKeyError
        if isinstance(exc, DuplicateKeyError):
            current = list(db.qrs.find({"usuario_id": usuario["_id"]}))
            nombre_duplicado = any(
                " ".join(str(item.get("nombre_normalizado", item.get("nombre", ""))).split()).casefold() == nombre_normalizado
                for item in current
            )
            if len(current) >= 3:
                messages.error(request, "Ya tienes 3 códigos QR. Elimina uno para crear otro.")
            elif nombre_duplicado:
                messages.error(request, "ERROR, NOMBRE DEL QR DUPLICADO")
            else:
                messages.error(request, "No se pudo reservar un espacio para el QR. Inténtalo nuevamente.")
        else:
            messages.error(request, "No se pudo crear el QR. Inténtalo nuevamente.")
        return redirect("/panel/#mis-qrs")
    messages.success(request, "Código QR creado y activado.")
    return redirect("panel_usuario")

@require_POST
def cambiar_estado_qr(request, token):
    """Suspende o reactiva un código QR perteneciente al titular autenticado."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    db = obtener_base_datos()
    codigo_qr = db.qrs.find_one({"_id": token, "usuario_id": usuario["_id"]})
    if not codigo_qr:
        raise Http404()
    nuevo_estado = "suspendido" if codigo_qr.get("estado") == "activo" else "activo"
    actualizacion = {"estado": nuevo_estado, "fecha_actualizacion": fecha_hora_actual()}
    if nuevo_estado == "suspendido":
        actualizacion["suspendido_por_titular"] = True
    cambios = {"$set": actualizacion}
    if nuevo_estado == "activo":
        cambios["$unset"] = {"suspendido_por_titular": ""}
    db.qrs.update_one({"_id": token, "usuario_id": usuario["_id"]}, cambios)
    messages.success(request, "Código QR " + ("suspendido." if nuevo_estado == "suspendido" else "reactivado."))
    return redirect("/panel/#mis-qrs")


@require_POST
def suspender_todos_qr(request):
    """Suspende en una sola operación todos los códigos QR activos del titular."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    obtener_base_datos().qrs.update_many(
        {"usuario_id": usuario["_id"], "estado": "activo"},
        {"$set": {"estado": "suspendido", "fecha_actualizacion": fecha_hora_actual(), "suspendido_por_titular": True}}
    )
    messages.success(request, "Todos tus códigos QR activos fueron suspendidos.")
    return redirect("/panel/#mis-qrs")


@require_POST
def eliminar_codigo_qr(request, token):
    """Elimina permanentemente un código QR perteneciente al titular autenticado."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    result = obtener_base_datos().qrs.delete_one({"_id": token, "usuario_id": usuario["_id"]})
    if not result.deleted_count:
        raise Http404()
    messages.success(request, "Código QR eliminado permanentemente.")
    return redirect("/panel/#mis-qrs")


def destino_codigo_qr(token):
    """Construye la dirección pública codificada dentro del QR."""
    return f"{os.getenv('LOCAL_BASE_URL', 'http://127.0.0.1:8000').rstrip('/')}/qr/{token}/"

@never_cache
def imagen_codigo_qr(request, token):
    """Genera la imagen PNG de alta resolución del código QR."""
    usuario = usuario_actual(request)
    codigo_qr = obtener_base_datos().qrs.find_one({"_id": token})
    if not codigo_qr or not usuario or codigo_qr.get("usuario_id") != usuario["_id"]:
        raise Http404()

    # Imagen de alta resolución para impresión; el tamaño visual de la miniatura
    # se controla por CSS, no reduciendo la calidad del archivo.
    qr_code = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=16,
        border=4,
    )
    qr_code.add_data(destino_codigo_qr(token))
    qr_code.make(fit=True)
    img = qr_code.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    response = HttpResponse(buf.getvalue(), content_type="image/png")
    if request.GET.get("descargar") == "1":
        nombre_seguro = re.sub(r"[^A-Za-z0-9_-]+", "_", codigo_qr.get("nombre", "ViaSOS_QR")).strip("_") or "ViaSOS_QR"
        response["Content-Disposition"] = f'attachment; filename="{nombre_seguro}.png"'
    return response


@never_cache
def detalle_codigo_qr(request, token):
    """Muestra los detalles y opciones de descarga del QR del titular."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    codigo_qr = obtener_base_datos().qrs.find_one({"_id": token, "usuario_id": usuario["_id"]})
    if not codigo_qr:
        raise Http404()
    return render(request, "qr_detail.html", {
        "user": limpiar_datos_usuario(usuario),
        "qr": {
            "token": token,
            "nombre": codigo_qr.get("nombre", "Código QR"),
            "descripcion": codigo_qr.get("descripcion", ""),
            "estado": codigo_qr.get("estado", "activo"),
        },
    })

@never_cache
def ficha_publica_emergencia(request, token):
    """Valida el QR y prepara únicamente los datos autorizados para la ficha pública."""
    db = obtener_base_datos()
    codigo_qr = db.qrs.find_one({"_id": token})
    if not codigo_qr or codigo_qr.get("estado") != "activo":
        return render(request, "unavailable.html", status=404)
    identificador_titular = codigo_qr.get("usuario_id")
    if not identificador_titular:
        return render(request, "unavailable.html", status=404)
    titular = db.usuarios.find_one({"_id": identificador_titular, "estado": "activo"})
    perfil = db.perfiles.find_one({"usuario_id": identificador_titular})
    if not titular or not perfil:
        return render(request, "unavailable.html", status=404)
    contactos_originales = list(db.contactos.find({"usuario_id": titular["_id"]}).sort("posicion", 1))
    contactos = []
    # Normaliza el teléfono para SMS: conserva un + inicial (código de país)
    # y elimina espacios, guiones, paréntesis y caracteres ajenos al número.
    for indice, contacto in enumerate(contactos_originales):
        telefono_sms = normalizar_telefono_sms(contacto.get("telefono", ""))
        digitos = re.sub(r"\\D", "", telefono_sms)
        contactos.append({
            "label": "Contacto principal" if indice == 0 else f"Contacto alternativo {indice + 1}",
            "telefono_sms": telefono_sms,
            "disponible_sms": bool(digitos),
        })
    todos_datos_medicos = perfil.get("datos_medicos", {})
    toda_privacidad = perfil.get("privacidad", {})
    todos_datos_personales = perfil.get("datos_personales", {})
    # Solo se preparan y envían a la plantilla los campos que el titular autorizó expresamente.
    datos_personales = {clave: todos_datos_personales.get(clave, "") if toda_privacidad.get(clave, False) else ""
                for clave in ("fecha_nacimiento", "telefono", "direccion")}
    datos_medicos = {clave: todos_datos_medicos.get(clave, "") if toda_privacidad.get(clave, False) else ""
               for clave in ("alergias", "enfermedades", "medicamentos", "grupo_sanguineo", "otros_antecedentes")}
    privacidad = {clave: bool(toda_privacidad.get(clave, False)) for clave in ("fecha_nacimiento", "telefono", "direccion",
                "alergias", "enfermedades", "medicamentos", "grupo_sanguineo", "otros_antecedentes")}
    return render(request, "public_profile.html", {
        "nombre": titular.get("nombre"), "apellido": titular.get("apellido"),
        "datos_personales": datos_personales, "datos_medicos": datos_medicos, "privacidad": privacidad,
        "contactos": contactos,
    })


def registrar_accion_administrativa(administrador, accion, tipo_objetivo="", identificador_objetivo=""):
    """Registra una acción administrativa sin almacenar datos médicos ni contraseñas."""
    obtener_base_datos().registros_admin.insert_one({
        "administrador_id": administrador.get("_id"),
        "correo_administrador": administrador.get("correo_electronico", ""),
        "accion": accion,
        "tipo_objetivo": tipo_objetivo,
        "identificador_objetivo": str(identificador_objetivo)[:100],
        "fecha_creacion": fecha_hora_actual(),
        "fecha_expiracion": fecha_hora_actual() + timedelta(days=365),
    })


def requerir_administrador(request):
    """Comprueba que la sesión corresponda a una cuenta con rol administrador."""
    usuario = usuario_actual(request)
    if not usuario or usuario.get("rol") != "administrador":
        return None
    return usuario


def fallo_acceso_administrativo(request):
    """Responde con acceso denegado o redirige al inicio de sesión."""
    if usuario_actual(request):
        return error_403(request)
    return redirect("iniciar_sesion")


def panel_administrativo(request):
    """Presenta las estadísticas generales y los usuarios recientes."""
    usuario = requerir_administrador(request)
    if not usuario:
        return fallo_acceso_administrativo(request)
    db = obtener_base_datos()
    estadisticas = [
        ("Usuarios registrados", db.usuarios.count_documents({"rol": "usuario"})),
        ("Usuarios activos", db.usuarios.count_documents({"rol": "usuario", "estado": "activo"})),
        ("Usuarios suspendidos", db.usuarios.count_documents({"rol": "usuario", "estado": "suspendido"})),
        ("Códigos QR", db.qrs.count_documents({})),
        ("QR activos", db.qrs.count_documents({"estado": "activo"})),
        ("QR suspendidos", db.qrs.count_documents({"estado": "suspendido"})),
        ("Soporte pendiente", db.soporte.count_documents({"estado": {"$in": ["pendiente", "en_revision"]}})),
        ("Soporte resuelto", db.soporte.count_documents({"estado": "resuelto"})),
    ]
    usuarios_recientes = list(db.usuarios.find(
        {"rol": "usuario"}, {"hash_contrasena": 0, "hash_respuesta_secreta": 0, "pregunta_secreta": 0, "correo_normalizado": 0}
    ).sort("fecha_creacion", -1).limit(8))
    return render(request, "admin.html", {
        "user": limpiar_datos_usuario(usuario), "stats": estadisticas, "recent_users": usuarios_recientes
    })


def administrar_usuarios(request):
    """Busca y filtra cuentas para su gestión administrativa."""
    usuario = requerir_administrador(request)
    if not usuario:
        return fallo_acceso_administrativo(request)
    db = obtener_base_datos()
    busqueda = request.GET.get("q", "").strip()
    status = request.GET.get("estado", "").strip()
    consulta = {"rol": "usuario"}
    if status in ("activo", "suspendido"):
        consulta["estado"] = status
    if busqueda:
        consulta["$or"] = [
            {"nombre": {"$regex": re.escape(busqueda), "$options": "i"}},
            {"apellido": {"$regex": re.escape(busqueda), "$options": "i"}},
            {"correo_electronico": {"$regex": re.escape(busqueda), "$options": "i"}},
        ]
    usuarios = list(db.usuarios.find(consulta, {"hash_contrasena": 0, "hash_respuesta_secreta": 0, "pregunta_secreta": 0, "correo_normalizado": 0}).sort("fecha_creacion", -1).limit(200))
    for elemento in usuarios:
        elemento["id"] = str(elemento["_id"])
        elemento["qr_count"] = db.qrs.count_documents({"usuario_id": elemento["_id"]})
    return render(request, "admin_users.html", {
        "user": limpiar_datos_usuario(usuario), "users": usuarios, "search": busqueda, "selected_status": status
    })


@require_POST
def cambiar_estado_usuario(request, identificador_usuario):
    """Suspende o reactiva una cuenta y sincroniza el estado de sus códigos QR."""
    administrador = requerir_administrador(request)
    if not administrador:
        return fallo_acceso_administrativo(request)
    db = obtener_base_datos()
    objetivo = db.usuarios.find_one({"_id": identificador_usuario, "rol": "usuario"})
    if not objetivo:
        raise Http404()
    if objetivo.get("estado") == "activo":
        db.usuarios.update_one({"_id": identificador_usuario}, {"$set": {"estado": "suspendido"}})
        registrar_accion_administrativa(administrador, "suspend_user", "usuario", identificador_usuario)
        for codigo_qr in db.qrs.find({"usuario_id": identificador_usuario, "estado": {"$ne": "suspendido"}}):
            db.qrs.update_one(
                {"_id": codigo_qr["_id"]},
                {"$set": {"estado": "suspendido", "estado_anterior_administrador": codigo_qr.get("estado", "activo"), "suspendido_por_administrador": True}}
            )
        messages.success(request, "Cuenta suspendida y códigos QR desactivados temporalmente.")
    else:
        db.usuarios.update_one({"_id": identificador_usuario}, {"$set": {"estado": "activo"}})
        registrar_accion_administrativa(administrador, "reactivate_user", "usuario", identificador_usuario)
        # Solo se restauran QR suspendidos por esta acción administrativa.
        # Los que el propietario ya había suspendido permanecen suspendidos.
        for codigo_qr in db.qrs.find({"usuario_id": identificador_usuario, "suspendido_por_administrador": True}):
            estado_previo = codigo_qr.get("estado_anterior_administrador", "activo")
            db.qrs.update_one(
                {"_id": codigo_qr["_id"]},
                {"$set": {"estado": estado_previo}, "$unset": {"estado_anterior_administrador": "", "suspendido_por_administrador": ""}}
            )
        messages.success(request, "Cuenta reactivada.")
    return redirect("administrar_usuarios")



@never_cache
def gestionar_soporte(request):
    """Muestra las solicitudes de soporte para su revisión administrativa."""
    usuario = requerir_administrador(request)
    if not usuario:
        return fallo_acceso_administrativo(request)
    db = obtener_base_datos()
    solicitudes = list(db.soporte.find({}).sort("fecha_creacion", -1).limit(200))
    for solicitud in solicitudes:
        solicitud["id"] = str(solicitud["_id"])
        titular = db.usuarios.find_one({"_id": solicitud.get("usuario_id")}, {"nombre": 1, "apellido": 1, "correo_electronico": 1})
        solicitud["owner"] = titular or {}
    return render(request, "admin_support.html", {"user": limpiar_datos_usuario(usuario), "tickets": solicitudes})


@require_POST
def actualizar_solicitud_soporte(request, identificador_solicitud):
    """Actualiza el estado y respuesta de una solicitud y notifica al titular."""
    administrador = requerir_administrador(request)
    if not administrador:
        return HttpResponseForbidden("No autorizado.")
    db = obtener_base_datos()
    from bson import ObjectId
    identificador_consulta = ObjectId(identificador_solicitud) if ObjectId.is_valid(identificador_solicitud) else identificador_solicitud
    solicitud = db.soporte.find_one({"_id": identificador_consulta})
    if not solicitud:
        raise Http404()
    status = request.POST.get("estado", "pendiente")
    if status not in ("pendiente", "en_revision", "resuelto"):
        messages.error(request, "Estado de solicitud no válido.")
        return redirect("gestionar_soporte")
    try:
        respuesta = limpiar_texto(request.POST.get("respuesta", ""), 2000, allow_newlines=True)
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect("gestionar_soporte")
    db.soporte.update_one({"_id": solicitud["_id"]}, {"$set": {"estado": status, "respuesta": respuesta, "fecha_actualizacion": fecha_hora_actual()}})
    registrar_accion_administrativa(administrador, "update_support_ticket", "support", solicitud["_id"])
    if respuesta:
        db.notificaciones.insert_one({
            "usuario_id": solicitud["usuario_id"],
            "texto": "El equipo de ViaSOS respondió tu solicitud de soporte: " + respuesta,
            "leido": False, "fecha_creacion": fecha_hora_actual()
        })
    messages.success(request, "Solicitud de soporte actualizada.")
    return redirect("gestionar_soporte")

@require_POST
def crear_solicitud_soporte(request):
    """Registra una solicitud de soporte y confirma su recepción mediante notificación."""
    usuario = usuario_actual(request)
    if not usuario:
        return redirect("iniciar_sesion")
    try:
        asunto = limpiar_texto(request.POST.get("asunto", ""), 120, required=True)
        contenido = limpiar_texto(request.POST.get("mensaje", ""), 2000, required=True, allow_newlines=True)
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect("/panel/#soporte")
    db = obtener_base_datos()
    db.soporte.insert_one({"usuario_id": usuario["_id"], "asunto": asunto, "mensaje": contenido,
                           "estado": "pendiente", "respuesta": "", "fecha_creacion": fecha_hora_actual()})
    db.notificaciones.insert_one({"usuario_id": usuario["_id"], "texto": "Tu solicitud de soporte fue recibida.", "leido": False, "fecha_creacion": fecha_hora_actual()})
    messages.success(request, "Solicitud enviada.")
    return redirect("panel_usuario")


def error_403(request, exception=None):
    """Muestra la página de acceso denegado."""
    return render(request, "403.html", status=403)


def error_404(request, exception=None):
    """Muestra la página de recurso no encontrado."""
    return render(request, "404.html", status=404)


def error_500(request):
    """Muestra la página de error interno del servidor."""
    return render(request, "500.html", status=500)
