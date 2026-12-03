# Matriz de pruebas ViaSOS

Estado inicial de esta entrega: **no se declara ninguna prueba integrada como aprobada**, porque este paquete no se ha ejecutado contra la instalación MongoDB del usuario. Los estados distinguen controles estáticos de pruebas pendientes.

| ID | Requisito / módulo | Prueba | Estado en esta entrega |
|---|---|---|---|
| VAL-01 | Teléfono perfil | Móvil chileno válido normalizado | Prueba unitaria añadida; ejecución pendiente |
| VAL-02 | Teléfono | Número incompleto y letras rechazados | Prueba unitaria añadida; ejecución pendiente |
| VAL-03 | Fecha | Fecha válida, imposible y futura | Pruebas unitarias añadidas; ejecución pendiente |
| VAL-04 | Fecha | Campo vacío opcional | Prueba unitaria añadida; ejecución pendiente |
| VAL-05 | Tipo sangre | Lista cerrada y valor inventado | Validación servidor implementada; integración pendiente |
| VAL-06 | Contactos | Máximo tres, parentesco y teléfono | Validación servidor e índice único implementados; concurrencia pendiente |
| VAL-07 | Datos médicos | Límites, texto libre y escape HTML | Validación servidor implementada; integración pendiente |
| VAL-08 | Soporte | Límites 120/2000/2000 | Validación servidor implementada; integración pendiente |
| SEC-01 | Configuración | DEBUG/SECRET_KEY/hosts en producción | Controles de arranque implementados; prueba de entorno pendiente |
| SEC-02 | Login | Cinco fallos bloquean 15 minutos | Implementado con MongoDB y TTL; prueba integrada pendiente |
| SEC-03 | Logout | GET rechazado, POST con CSRF permitido | Vista y formularios POST implementados; prueba pendiente |
| SEC-04 | Sesión | Cookie HttpOnly/SameSite y expiración | Configurado; prueba de navegador pendiente |
| SEC-05 | Recuperación | Recuperación segura por email | Fuera del alcance; no se ofrece en la interfaz |
| AUT-01 | Autorización | Recursos privados asociados al usuario | Filtros por usuario presentes; pruebas entre cuentas pendientes |
| PRI-01 | Ficha pública | Campos privados ausentes del HTML | Contexto filtrado en servidor y no-cache; prueba HTML pendiente |
| QR-01 | QR | Token aleatorio, activo/suspendido/eliminado | Token `secrets`; estado comprobado; pruebas integradas pendientes |
| DB-01 | Índices | Correo y nombre QR únicos | Script idempotente añadido; requiere MongoDB y revisar duplicados históricos |
| DB-02 | Contactos | Posición única por usuario | Índice único añadido; prueba concurrente pendiente |
| JS-01 | Formularios | Límite, email, teléfono, fecha y contraseña | Validaciones cliente añadidas; prueba navegador pendiente |
| DOC-01 | README | Instalación, entorno y límites | Actualizado |
| DOC-02 | Secretos | `.env` fuera de Git y ejemplo seguro | `.gitignore` y `.env.example` revisados |
| RUN-01 | Instalación | Python launcher y entorno virtual | BAT reescritos; prueba en Windows limpio pendiente |
| RUN-02 | Inicio | MongoDB, migración, seed, índices, Django | BAT reescrito; prueba local pendiente |
| TEST-01 | Suite | Validadores puros | Archivo de pruebas añadido; ejecución pendiente |
| SEC-M01 | Seguridad manual | Alterar IDs, CSRF, QR suspendido, cuenta ajena | Pendiente de ejecución manual |
| UX-01 | Accesibilidad | Teclado, lector, contraste, móvil | Mejoras base añadidas; auditoría manual pendiente |
| OPS-01 | Respaldo | dump y restauración real | Procedimiento documentado; restauración no verificada |
| AUD-01 | Auditoría | Acciones administrativas | Registro mínimo con retención TTL implementado; consulta UI no incluida |
