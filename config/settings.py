"""Configuración central de Django para ejecución local de ViaSOS."""
from pathlib import Path
import os

# Rutas físicas del proyecto y clave de firma de sesiones/formularios.
BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.getenv('DJANGO_DEBUG', 'true').strip().lower() in {'1','true','yes','on'}
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY') or ('viasos-local-development-key-change-before-sharing' if DEBUG else '')
if not SECRET_KEY:
    raise RuntimeError('Configura DJANGO_SECRET_KEY antes de iniciar ViaSOS en producción.')
if DEBUG:
    ALLOWED_HOSTS = [host.strip() for host in os.getenv('DJANGO_ALLOWED_HOSTS', '*').split(',') if host.strip()]
else:
    ALLOWED_HOSTS = [host.strip() for host in os.getenv('DJANGO_ALLOWED_HOSTS', '').split(',') if host.strip()]
    if not ALLOWED_HOSTS:
        raise RuntimeError('Configura DJANGO_ALLOWED_HOSTS con los dominios permitidos en producción.')
CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in os.getenv('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',') if origin.strip()]
VIASOS_PUBLIC_URL = os.getenv('VIASOS_PUBLIC_URL', '').rstrip('/')
ALLOW_DEMO_DATA = os.getenv('VIASOS_ALLOW_DEMO_DATA', 'false').strip().lower() in {'1','true','yes','on'}

# Aplicaciones integradas de Django más la aplicación ViaSOS.
INSTALLED_APPS = [
    'django.contrib.admin', 'django.contrib.auth', 'django.contrib.contenttypes',
    'django.contrib.sessions', 'django.contrib.messages', 'django.contrib.staticfiles',
    'viasos',
]

# Componentes que procesan peticiones, sesiones, seguridad y mensajes.
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
]
ROOT_URLCONF = 'config.urls'  # Archivo que distribuye las direcciones web.

# Motor de plantillas: se utiliza un único HTML ubicado en /templates.
TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [BASE_DIR / 'templates'],
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
    ]},
}]
WSGI_APPLICATION = 'config.wsgi.application'  # Punto de entrada para servidores WSGI.

# SQLite puede guardarse en una ruta persistente definida por el hosting.
SQLITE_PATH = Path(os.getenv('VIASOS_SQLITE_PATH', BASE_DIR / 'db.sqlite3')).expanduser()
if not SQLITE_PATH.is_absolute():
    SQLITE_PATH = BASE_DIR / SQLITE_PATH
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': SQLITE_PATH,
        'OPTIONS': {'timeout': 20},
    }
}

# Idioma, zona horaria y formato de claves primarias.
AUTH_PASSWORD_VALIDATORS = []  # Sin validadores adicionales en esta versión de demostración.
LANGUAGE_CODE = 'es-cl'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Archivos estáticos, como la hoja CSS sencilla.
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
LOGIN_URL = '/ingresar/'
