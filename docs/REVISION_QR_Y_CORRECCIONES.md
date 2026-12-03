# Revisión técnica de códigos QR — ViaSOS

## Hallazgos corregidos

La colección oficial de códigos QR de esta versión es `qrs`, definida así en el esquema de MongoDB y utilizada por la creación, el panel, la ficha pública y el panel administrativo.

Se encontraron cuatro operaciones que consultaban una colección distinta (`codigos_qr`): suspensión masiva, eliminación, generación/descarga de imagen y detalle del QR. MongoDB interpreta cada nombre como una colección independiente, por lo que esas operaciones no encontraban los registros creados en `qrs` y podían producir errores o resultados inconsistentes.

Todas esas operaciones se unificaron para utilizar `qrs`.

## Flujo QR revisado

1. **Creación:** genera un token aleatorio, asigna un cupo disponible entre 1 y 3, normaliza el nombre y guarda el registro en `qrs`.
2. **Duplicados:** compara el nombre normalizado en el servidor y cuenta con un índice único compuesto por `usuario_id` y `nombre_normalizado`.
3. **Límite:** cada usuario dispone de un máximo de tres registros. El índice único de `usuario_id` y `cupo` refuerza la reserva de los tres espacios ante solicitudes simultáneas.
4. **Cambio de estado:** la suspensión y reactivación individual actualizan el mismo documento en `qrs`. Al reactivar se elimina la marca de suspensión voluntaria del titular.
5. **Suspensión masiva:** actualiza todos los QR activos del titular en `qrs` y marca que la suspensión fue solicitada por el titular.
6. **Eliminación:** elimina exclusivamente el registro cuyo token pertenece al usuario autenticado.
7. **Imagen y descarga:** genera PNG desde el token guardado en `qrs`; la imagen solo se entrega al titular autenticado.
8. **Detalle:** consulta el registro de `qrs` y muestra nombre, descripción y estado al titular.
9. **Escaneo público:** consulta `qrs`, exige estado activo, cuenta titular activa y perfil existente. Si alguna condición no se cumple, presenta la ficha no disponible.
10. **Privacidad:** antes de renderizar la ficha, el backend envía únicamente los campos personales y médicos autorizados.

## Configuración necesaria para escanear desde un teléfono

En `.env`, `LOCAL_BASE_URL` debe contener una dirección que el teléfono pueda alcanzar dentro de la red local, por ejemplo `http://192.168.1.50:8000`. No debe utilizarse `127.0.0.1` para escanear desde otro dispositivo, porque esa dirección apunta al propio teléfono.

Los QR ya impresos conservan la dirección codificada cuando fueron generados. Si cambia la IP del computador, los QR antiguos no se actualizan automáticamente: se debe mantener la dirección anterior disponible o generar y descargar nuevos QR después de actualizar `LOCAL_BASE_URL`.

El computador y el teléfono deben estar conectados a la misma red Wi-Fi, el servidor Django debe ejecutarse en `0.0.0.0:8000` y el Firewall de Windows debe permitir el acceso en redes privadas.

## Alcance de las verificaciones de este paquete

Se revisaron estáticamente las referencias a colecciones, las rutas declaradas y utilizadas por las plantillas, la sintaxis de Python y JavaScript y la integridad del archivo ZIP. No se ejecutaron pruebas integradas contra una instancia MongoDB ni pruebas de navegador en el equipo del usuario; esas pruebas deben completarse localmente antes de considerar validado el flujo de extremo a extremo.
