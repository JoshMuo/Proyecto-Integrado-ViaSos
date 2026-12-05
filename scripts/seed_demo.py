import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from viasos.db import obtener_base_datos, comprobar_base_datos
from viasos.security import generar_hash_contrasena
from viasos.utils import fecha_hora_actual, nuevo_token
from django.conf import settings

if not settings.DEBUG and os.getenv("SEED_DEMO", "False").lower() not in ("1", "true", "yes"):
    print("SEED omitido: no se crean cuentas de demostracion en produccion.")
    raise SystemExit(0)

db = obtener_base_datos()
comprobar_base_datos()
admin_email = "admin@viasos.local"
admin_password = "ViaSOS_Admin_2026!"
if not any(str(u.get("correo_electronico", "")).strip().casefold() == admin_email.casefold() for u in db.usuarios.find({}, {"correo_electronico": 1})) :
    uid = nuevo_token()
    db.usuarios.insert_one({"_id": uid, "nombre": "Administrador", "apellido": "ViaSOS",
        "correo_electronico": admin_email, "correo_normalizado": admin_email.casefold(), "hash_contrasena": generar_hash_contrasena(admin_password),
        "pregunta_secreta": "¿Cuál es la palabra de recuperación?", "hash_respuesta_secreta": generar_hash_contrasena("viasosadmin"),
        "rol": "administrador", "estado": "activo", "fecha_creacion": fecha_hora_actual()})
    print("Administrador de demostracion creado:", admin_email)
else:
    print("Administrador ya existe; no se modificó.")

demo_password = "ViaSOS_Demo_2026!"
demos = [
    ("Camila", "Rojas", "camila.rojas@demo.viasos.local", {"alergias":"Penicilina","grupo_sanguineo":"O+"}),
    ("Matías", "Fuentes", "matias.fuentes@demo.viasos.local", {}),
    ("Valentina", "Soto", "valentina.soto@demo.viasos.local", {"enfermedades":"Asma","medicamentos":"Inhalador"}),
    ("Diego", "Muñoz", "diego.munoz@demo.viasos.local", {"grupo_sanguineo":"A+"}),
    ("Antonia", "Vargas", "antonia.vargas@demo.viasos.local", {"alergias":"Ninguna conocida"}),
]
for i,(name,surname,email,medical) in enumerate(demos, 1):
    if any(str(u.get("correo_electronico", "")).strip().casefold() == email.casefold() for u in db.usuarios.find({}, {"correo_electronico": 1})):
        print("Perfil ya existe:", email)
        continue
    uid = nuevo_token()
    db.usuarios.insert_one({"_id":uid,"nombre":name,"apellido":surname,"correo_electronico":email,"correo_normalizado":email.casefold(),
        "hash_contrasena":generar_hash_contrasena(demo_password),"pregunta_secreta":"Nombre de demostración",
        "hash_respuesta_secreta":generar_hash_contrasena("demo"),"rol":"usuario","estado":"activo","fecha_creacion":fecha_hora_actual()})
    privacy = {k: False for k in ["fecha_nacimiento","telefono","direccion","fotografia","alergias","enfermedades","medicamentos","grupo_sanguineo","otros_antecedentes"]}
    if i in (1,3,4): 
        for k in medical: privacy[k] = True
    db.perfiles.insert_one({"usuario_id":uid,"datos_personales":{"nombre":name,"apellido":surname,"telefono":"","direccion":"","fecha_nacimiento":""},
        "datos_medicos":{"alergias":medical.get("alergias",""),"enfermedades":medical.get("enfermedades",""),
                   "medicamentos":medical.get("medicamentos",""),"grupo_sanguineo":medical.get("grupo_sanguineo",""),"otros_antecedentes":""},
        "privacidad":privacy,"fecha_actualizacion":fecha_hora_actual()})
    db.contactos.insert_one({"usuario_id":uid,"nombre":"Contacto de emergencia","telefono":"+56912345678",
                            "parentesco":"Otro familiar","posicion":1})
    token = nuevo_token()
    status = "suspendido" if i == 5 else "activo"
    db.qrs.insert_one({"_id":token,"usuario_id":uid,"nombre":"Mi QR 1","nombre_normalizado":"mi qr 1","descripcion":"QR de demostración",
                       "estado":status,"fecha_creacion":fecha_hora_actual()})
    db.notificaciones.insert_one({"usuario_id":uid,"texto":"Bienvenido a la demostración de ViaSOS.","leido":False,"fecha_creacion":fecha_hora_actual()})
    print("Perfil de prueba creado:", email)
for idx,(subject,status) in enumerate([
    ("Consulta sobre mi código QR","pendiente"),
    ("Actualización de información","en_revision"),
    ("Prueba de soporte resuelta","resuelto")
]):
    if not db.soporte.find_one({"asunto":subject}):
        demo_user = db.usuarios.find_one({"correo_electronico":demos[idx][2]})
        db.soporte.insert_one({"usuario_id":demo_user["_id"],"asunto":subject,"mensaje":"Solicitud ficticia para demostración.",
                               "estado":status,"respuesta":"","fecha_creacion":fecha_hora_actual()})
if not db.preguntas.count_documents({}):
    db.preguntas.insert_many([
        {"pregunta":"¿Qué es ViaSOS?","respuesta":"Una ficha de emergencia accesible mediante un código QR.","publicado":True},
        {"pregunta":"¿Necesito instalar una aplicación?","respuesta":"No. La ficha se abre en el navegador.","publicado":True},
        {"pregunta":"¿Qué información se muestra?","respuesta":"Solo los datos que el titular autoriza publicar.","publicado":True}
    ])
print("\nCuentas ficticias de demostracion verificadas.")
print("Seed terminado.")