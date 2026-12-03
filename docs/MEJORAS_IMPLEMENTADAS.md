# Registro técnico de mejoras de esta revisión

## Implementado en código
- Validadores compartidos de nombre, correo, teléfono móvil chileno, fecha, tipo de texto y listas permitidas.
- Normalización de teléfonos a `+569XXXXXXXX`.
- Fecha de nacimiento opcional, real, ISO y no futura; selector HTML date.
- Tipo de sangre de lista cerrada.
- Validación de máximo tres contactos y unicidad de posición en MongoDB.
- Límite y validación de solicitudes de soporte y respuestas administrativas.
- Limitación temporal de login por correo/IP y expiración de registros.
- Logout solo POST + CSRF.
- Sesiones almacenadas del lado del servidor mediante SQLite, con cookie HttpOnly/SameSite y expiración de 30 minutos.
- Configuración distinta para desarrollo y producción, con validación de clave y hosts.
- Filtro de privacidad en servidor antes de construir la ficha QR pública; respuesta no cacheable.
- Índices MongoDB únicos para email normalizado, nombre QR por usuario y posición de contacto; índices de consulta y TTL.
- Registro administrativo mínimo de suspensión/reactivación, cambio de configuración y gestión de soporte.
- JavaScript complementario con reglas coincidentes, límites, validación inmediata y mensajes accesibles.
- Páginas de error 403/404/500.
- Instalador e iniciador BAT que usan el ejecutable `.venv` y el launcher `py`.
- README, `.env.example`, `.gitignore`, pruebas unitarias iniciales y matriz de aceptación.

## Decisiones de política
- Teléfonos: solo móviles chilenos. Los teléfonos fijos e internacionales de otros países se rechazan.
- Fecha de nacimiento: opcional.
- Tipo de sangre: vacío significa no informado; se admite la opción explícita “No sabe / No informado”.
- Contactos: pueden compartir número; las posiciones no pueden duplicarse por titular.
- Recuperación de contraseña: fuera del alcance hasta contar con envío de correo y tokens temporales seguros.
- Sesiones: cookie firmada contiene únicamente el ID del usuario; no se guardan datos médicos en ella.

## No afirmar como verificado
No se ejecutaron en esta revisión pruebas de integración con MongoDB real, pruebas de concurrencia, navegador, seguridad manual, restauración de respaldos ni auditoría externa. Consultar `MATRIZ_PRUEBAS.md`; los estados pendientes deben ejecutarse en el PC de desarrollo y documentarse con evidencia.

## Traducción del esquema y del código

- Las colecciones y atributos de MongoDB usados por ViaSOS se nombran en español.
- Los valores controlados de roles, estados y modalidad de WhatsApp también se guardan en español.
- La migración previa al inicio convierte documentos existentes, incluidos sus subdocumentos, y reconstruye los índices que dependen de los atributos renombrados.
- Las funciones propias de la aplicación y los nombres de rutas se tradujeron; se mantienen identificadores reservados de Django, MongoDB, Python, HTML y bibliotecas externas.
