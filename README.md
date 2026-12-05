# ViaSOS — aplicación local

ViaSOS es una ficha digital de emergencia accesible mediante códigos QR. Esta distribución está preparada para desarrollo y demostración local con Django y MongoDB Community Server.

## Requisitos

- Windows 10/11.
- Python 3.11 o superior (se recomienda Python 3.12/3.13; Python 3.14 puede funcionar según disponibilidad de wheels de dependencias).
- MongoDB Community Server ejecutándose como servicio.
- Internet durante la instalación inicial para descargar dependencias.
- VS Code es recomendado, no obligatorio.

## Instalación

1. Descomprime `VIASOS_LOCAL` y abre esa carpeta en VS Code.
2. Comprueba que MongoDB Community Server esté en estado `Running`.
3. Ejecuta `INSTALAR_VIASOS.bat`. El instalador intenta usar primero el launcher `py -3`, por lo que no depende exclusivamente de que `python` esté en PATH.
4. Si no existe `.env`, se crea a partir de `.env.example`. Revisa sus valores.
5. Ejecuta `INICIAR_VIASOS.bat`.

El iniciador utiliza directamente `.venv\Scripts\python.exe`, comprueba MongoDB, migra nombres antiguos de colecciones y atributos, prepara datos de demostración, crea índices, aplica las migraciones de sesiones, elimina sesiones expiradas y ejecuta `manage.py check` antes de levantar el servidor.

## Acceso

- En el PC: `http://127.0.0.1:8000/`
- Para probar desde un teléfono conectado a la misma Wi-Fi, configura `LOCAL_BASE_URL` en `.env` con la IPv4 del PC y abre `http://IP-DEL-PC:8000/`.
- Permite Python en el Firewall de Windows para redes privadas si el sistema lo solicita.
- Mantén la ventana del servidor abierta. Para detener Django pulsa `Ctrl+C`. MongoDB permanece ejecutándose como servicio y los datos no se borran.

Los QR existentes conservan la URL con la que fueron creados. Si cambia la IP del PC, actualiza `.env` y crea nuevos QR para la nueva dirección.

## Variables de entorno

`.env.example` contiene valores de ejemplo. Variables:
- `MONGODB_URI`: conexión MongoDB.
- `MONGODB_DATABASE`: base de datos (por defecto `viasos`).
- `LOCAL_BASE_URL`: URL que se incorpora en los QR.
- `DJANGO_SECRET_KEY`: clave privada de Django.
- `DEBUG`: `True` solo para desarrollo local.
- `DJANGO_ALLOWED_HOSTS`: hosts autorizados en producción.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: orígenes HTTPS de confianza separados por coma.

No compartas `.env`. Está excluido de Git. En producción usa una clave aleatoria privada, `DEBUG=False`, hosts explícitos y HTTPS. Con `DEBUG=False`, la aplicación falla al arrancar si falta una clave segura o no se especifican hosts. No expongas esta configuración local directamente a Internet.

## Base de datos y colecciones

Base por defecto: `viasos`. Colecciones principales:
- `usuarios`
- `perfiles`
- `contactos`
- `qrs`
- `notificaciones`
- `soporte`
- `preguntas`
- `intentos_acceso` (limitación temporal de intentos de login)
- `registros_admin` (auditoría mínima de acciones administrativas)

`INICIAR_VIASOS.bat` ejecuta `scripts/crear_indices.py`. Se crean restricciones únicas para el correo normalizado, nombre y cupo QR por usuario y posición de contacto por usuario, además de índices de consulta y expiración de registros temporales. Si ya existen duplicados históricos, el inicio se detendrá con un mensaje; corrige los duplicados antes de volver a iniciar. Haz una copia de seguridad antes de cualquier migración.

## Validaciones implementadas

- Registro: nombre/apellido, correo normalizado, contraseña y pregunta secreta controlados en servidor.
- Contraseña: mínimo 12 caracteres, mayúscula, minúscula, número y carácter especial; rechaza coincidencias evidentes con nombre, apellido o identificador local del correo.
- Teléfonos: se aceptan móviles chilenos `9XXXXXXXX`, `569XXXXXXXX` o `+569XXXXXXXX`; se almacenan normalizados como `+569XXXXXXXX`. Teléfono personal opcional; teléfonos de contacto obligatorios.
- Fecha de nacimiento: opcional, formato ISO `AAAA-MM-DD`, fecha real y no futura. La interfaz usa selector calendario.
- Tipo de sangre: lista cerrada `A+`, `A-`, `B+`, `B-`, `AB+`, `AB-`, `O+`, `O-` y `No sabe / No informado`. Vacío significa no informado.
- Contactos: máximo tres; nombre y parentesco controlados; teléfono chileno validado. Se permiten números compartidos entre contactos; cada posición es única por usuario.
- Información médica y dirección: texto libre con límites de longitud; se mantienen escapados por el motor de plantillas.
- Soporte: asunto 120, mensaje 2.000 y respuesta administrativa 2.000 caracteres; solo el administrador responde y cada ticket se consulta por su dueño o por administración.
- QR: máximo tres por cuenta; nombre único por usuario, sin distinguir mayúsculas/minúsculas ni espacios repetidos. La comprobación existe en cliente, servidor e índice único MongoDB.
- Las validaciones JavaScript mejoran la respuesta visual, pero Django y MongoDB mantienen las reglas definitivas.

## Seguridad y privacidad

- Las vistas de escritura usan POST y CSRF. Cerrar sesión solo admite POST.
- Los intentos fallidos de login se limitan por combinación de correo e IP: cinco intentos activan una pausa de 15 minutos; los registros caducan automáticamente.
- Las sesiones se almacenan del lado del servidor en SQLite; el navegador conserva una cookie con el identificador de sesión, mientras que el servidor guarda el identificador de usuario. Expiran tras 30 minutos de inactividad y se regeneran al autenticar. El cierre de sesión invalida el registro de sesión.
- Los usuarios suspendidos pierden acceso aunque conserven una cookie de sesión.
- Las fichas QR públicas solo reciben los campos autorizados por privacidad. Los datos privados no se envían al HTML para ocultarlos con CSS.
- Los QR suspendidos, eliminados o asociados a una cuenta suspendida no muestran la ficha.
- Las imágenes QR privadas solo se entregan al titular autenticado.
- El contenido introducido por usuarios se presenta mediante autoescape de Django.

## Recuperación de contraseña

La recuperación de contraseña por correo seguro queda **fuera del alcance de esta versión local**. No se debe prometer recuperación mediante pregunta secreta: una pregunta secreta no equivale a un segundo factor seguro. No existe flujo de correo/token de recuperación habilitado.

## Datos de demostración

`seed_demo.py` prepara cuentas y registros ficticios para desarrollo. Las credenciales de demostración que imprime el script son exclusivamente locales. Cámbialas o elimina las cuentas de demostración antes de cualquier despliegue; no uses datos reales en una demostración pública.

## Pruebas

Ejecuta desde la raíz, con el entorno virtual instalado y MongoDB disponible:

```powershell
.\.venv\Scripts\python.exe manage.py test viasos.tests
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe scripts/crear_indices.py
```

Las pruebas unitarias de validadores no sustituyen las pruebas integradas con una base MongoDB de prueba. La matriz `docs/MATRIZ_PRUEBAS.md` distingue verificaciones estáticas, pruebas automatizables y pruebas de aceptación que aún deben ejecutarse en el equipo local. Nunca marques una prueba como aprobada sin ejecutarla y guardar evidencia.

## Copias de seguridad y restauración

Instala MongoDB Database Tools (`mongodump` y `mongorestore`) en el equipo. Antes de actualizar ViaSOS o ejecutar migraciones, realiza un respaldo fuera de la carpeta del proyecto:

```powershell
mongodump --uri="mongodb://127.0.0.1:27017/" --db=viasos --out="D:\Backups\viasos"
```

Para restaurar en un entorno local de prueba (este comando reemplaza los datos de la base destino):

```powershell
mongorestore --uri="mongodb://127.0.0.1:27017/" --db=viasos --drop "D:\Backups\viasos\viasos"
```

Comprueba que el respaldo se pueda restaurar en una base de prueba antes de confiar en él. No guardes respaldos con datos reales en Git ni en el ZIP de distribución.

## Alcance pendiente y limitaciones conocidas

- No hay recuperación de contraseña por correo, verificación de correo ni servicio de envío de emails.
- No se ha ejecutado una prueba de restauración MongoDB en este paquete; las instrucciones anteriores describen el procedimiento, no una restauración verificada.
- La suite automatizada cubre validadores puros. La matriz de seguridad, permisos, concurrencia y flujos completos requiere ejecución integrada en el entorno MongoDB local.
- La validación de teléfono se limita intencionalmente a móviles chilenos; no admite teléfonos fijos ni números internacionales de otros países.
- La protección de contactos simultáneos depende del índice único de usuario/posición. La inicialización del índice falla si hay posiciones duplicadas preexistentes; no se utiliza una transacción multi-documento.
- Las acciones administrativas registradas no incluyen una interfaz de consulta de auditoría en esta versión.
- No se ha realizado una auditoría externa, prueba de penetración ni medición formal de rendimiento.


## Esquema de código y base de datos en español

Las funciones, rutas de la aplicación, nombres de colecciones y atributos propios de ViaSOS se encuentran en español. Antes de iniciar esta versión sobre una base existente, realiza una copia de seguridad y ejecuta la migración automática de colecciones y atributos. Consulta `docs/ESQUEMA_BASE_DATOS_ES.md` para conocer el esquema resultante y el procedimiento. Los nombres reservados por Django, MongoDB, HTML y bibliotecas externas se mantienen por compatibilidad.

## Revisión y corrección del flujo QR

Consulta `docs/REVISION_QR_Y_CORRECCIONES.md` para el flujo completo de creación, control de duplicados, suspensión, eliminación, descarga, detalle y consulta pública. Todas las operaciones utilizan la colección `qrs`. Para escanear desde un teléfono, configura `LOCAL_BASE_URL` con la IPv4 accesible del PC y genera nuevamente los códigos si la dirección anterior cambió.

## Contacto de emergencia mediante SMS

La ficha pública utiliza el protocolo nativo `sms:` del dispositivo que escanea el código QR. El enlace se prepara en el navegador con el teléfono del contacto de emergencia y el texto de alerta personalizado con el nombre del titular. JavaScript codifica el cuerpo mediante `encodeURIComponent()` para conservar tildes, espacios y puntuación. Si el contacto no tiene un número utilizable, la acción aparece deshabilitada.

La aplicación no utiliza API ni servicios externos para preparar el SMS. La apertura de la aplicación de mensajes no tiene costo de plataforma; el envío efectivo del SMS puede tener cargos según el plan del operador móvil.

## Retiro del módulo de configuración del sistema

Se eliminó el módulo administrativo de configuración de modalidad de contacto y ya no se crea ni consulta la colección MongoDB `configuracion`. El script de migración elimina las colecciones heredadas `configuracion` y `settings`, que pertenecían exclusivamente a esa preferencia retirada.
