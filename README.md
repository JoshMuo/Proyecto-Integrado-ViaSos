# ViaSOS - Proyecto de Seguridad y Asistencia

**Asignatura:** Proyecto Integrado (Sección: TIHV43)  
**Docente:** Francisco Andrés Iturra Piceros  
**Integrantes:** 
- Joshua Ulloa Oliva (Scrum Master)
- Neftali Garcia  (Product Owner)
- Armando Morales  (Equipo de Desarrollo)
- Roberto Araya  (Equipo de Desarrollo)


##  Descripción del Proyecto
ViaSOS es una plataforma web diseñada para facilitar el acceso a información crítica de una persona en situaciones de emergencia. A trasvés de códigos QR vinculados a una "ficha de auxilio", cualquier persona puede consultar los datos que el titular haya autorizado compartir, sin necesidad de instalar aplicaciones ni iniciar sesión.

El objetivo principal es proporcionar una herramienta rápida, confiable y accesible para quienes necesitan ayudar en momentos críticos.


##  Estado del Proyecto (Etapa 2)
Actualmente, el proyecto se encuentra en su segunda etapa de desarrollo, enfocada en la consolidación técnica del Producto Mínimo Viable (MVP). Se ha avanzado en:
- Planificación mediante metodología ágil **Scrum** (Sprints definidos).
- Definición de la arquitectura del sistema (Modelo 4+1).
- Diseño del prototipo funcional y flujos de usuario.
- Modelos relacionales gestionados por Django y almacenados en SQLite.
- Definición de políticas de seguridad y control de acceso.


##  Tecnologías Utilizadas

| Componente | Tecnología |
| :--- | :--- |
| **Frontend** | HTML, CSS y JavaScript |
| **Backend** | Python y Django |
| **Base de Datos** | SQLite |
| **Acceso a datos** | ORM de Django |
| **Control de Versiones**| Git y GitHub |
| **Editor de Código** | Visual Studio Code |



## 🏗️ Arquitectura del Sistema
El sistema se rige bajo el patrón **Modelo-Vista-Controlador (MVC)**, adaptado al patrón **MVT (Modelo-Vista-Plantilla)** nativo de Django:
1. **Modelo:** Gestión de perfiles, contactos, códigos QR y soporte mediante el ORM de Django.
2. **Vista:** Interfaz de usuario desarrollada con HTML/CSS/JS.
3. **Controlador:** Lógica de negocio y procesamiento de solicitudes en Django.

### Vistas del Sistema (Paradigma 4+1)
- **Vista Lógica:** Diagrama de clases con entidades como Usuario, Perfil, Contactos, QR, Soporte, Notificaciones y Preguntas.
- **Vista de Desarrollo:** Aplicación Django con plantillas HTML, estilos CSS, JavaScript y autenticación integrada.
- **Vista de Procesos:** Flujos de consulta pública por QR y administración privada del perfil.
- **Vista Física:** Aplicación desplegada en un servidor web; el almacenamiento actual del código es SQLite.



##  Seguridad y Privacidad
ViaSOS prioriza la protección de datos:
- **Consulta Pública:** Solo muestra información explícitamente autorizada por el usuario.
- **Autenticación:** Gestión segura de sesiones y contraseñas para el acceso al panel privado.
- **Códigos QR:** Los usuarios pueden suspender o desvincular sus etiquetas QR en cualquier momento.


git clone https://github.com/JoshMuo/Proyecto-Integrado-Viasos.git
python -m venv .venv
.venv\Scripts\activate
python manage.py runserver

## Estructura del proyecto

```text
Proyecto-Integrado-Viasos/
├── manage.py              # Script de administración de Django
├── requirements.txt       # Dependencias del proyecto
├── .env.example           # Plantilla de variables de entorno
├── static/                # Archivos estáticos (CSS, JS, imágenes y SVG)
└── templates/             # Plantillas HTML de la aplicación

## Tecnologías utilizadas

- **Backend:** Python 3.12 y Django
- **Base de datos:** SQLite
- **Frontend:** HTML5, CSS3 y JavaScript
- **Generación de QR:** Librería `qrcode` (Python)
- **Despliegue:** WSGI compatible con Django; consultar la configuración específica del proveedor

## Seguridad y privacidad

- **Control de visibilidad:** Cada usuario decide qué campos médicos y de contacto se muestran al escanear el código QR.
- **Sin datos sensibles expuestos:** Las credenciales de base de datos y claves secretas se gestionan mediante variables de entorno (`.env`).
- **Acceso de solo lectura:** Quien escanea el QR accede únicamente a una vista pública autorizada, sin permisos de edición.

## Entorno en producción

- **URL oficial:** https://viasos.proyectosjm.cl/
- **Estado:** Desplegado y operativo.

## Configuración de producción

La aplicación usa Django y SQLite. Antes de habilitar el sitio en producción, configura estas variables en el panel del hosting:

| Variable | Uso |
| --- | --- |
| `DJANGO_DEBUG` | Debe ser `false` en producción. |
| `DJANGO_SECRET_KEY` | Clave secreta larga y privada. |
| `DJANGO_ALLOWED_HOSTS` | Lista separada por comas de los dominios permitidos. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Orígenes HTTPS permitidos para formularios, separados por comas. |
| `VIASOS_PUBLIC_URL` | URL HTTPS pública usada al generar códigos QR. |
| `VIASOS_SQLITE_PATH` | Ruta persistente y escribible para el archivo SQLite. |

Configura el servidor WSGI con `config.wsgi.application` y ejecuta durante el despliegue:

```text
python manage.py migrate
python manage.py collectstatic --noinput
```

El directorio `staticfiles/` contiene los archivos recolectados y debe ser servido por el servidor web. La ruta SQLite debe quedar fuera de directorios temporales y contar con permisos de escritura para el proceso de ViaSOS. La disponibilidad de almacenamiento persistente y la configuración de archivos estáticos dependen del proveedor del hosting.

El comando `python manage.py seed_demo` está bloqueado en producción por defecto. No habilites `VIASOS_ALLOW_DEMO_DATA` en el sitio público.
