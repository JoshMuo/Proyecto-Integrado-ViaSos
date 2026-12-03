# Historial de cambios (CHANGELOG)

## [1.1.0] - 2026-12-03
### Agregado
- Contactos opcionales en la ficha QR pública, con permiso explícito del titular.
- Configuración de dominio público del QR y ruta persistente para SQLite.
- Plantillas separadas por sección y metadatos para compartir páginas públicas.
### Seguridad
- Cierre de sesión mediante POST con protección CSRF.
- Validación de formularios y permisos para las vistas privadas.
- Bloqueo de la carga de cuentas de demostración en producción por defecto.
### Despliegue
- Configuración por variables de entorno y recolección de archivos estáticos.
- Guía inicial de despliegue en README.

## [1.0.0] - 2026-11-14
### Agregado
- Registro e inicio de sesión de usuarios.
- Creación y edición de ficha médica de emergencia.
- Generación de código QR personalizado vinculado al perfil.
- Vista pública de emergencia accesible desde navegadores móviles sin aplicación.
- Despliegue en producción en `https://viasos.proyectosjm.cl/`.
