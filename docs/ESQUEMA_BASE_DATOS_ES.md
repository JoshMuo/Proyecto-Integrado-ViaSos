# Esquema de datos de ViaSOS (nombres en español)

La base de datos principal se denomina mediante la variable `MONGODB_DATABASE` (por defecto, `viasos`). Las colecciones y atributos propios de ViaSOS se almacenan en español. Se conserva `_id` porque es un identificador reservado de MongoDB.

| Colección | Atributos principales |
|---|---|
| `usuarios` | `_id`, `nombre`, `apellido`, `correo_electronico`, `correo_normalizado`, `hash_contrasena`, `pregunta_secreta`, `hash_respuesta_secreta`, `rol`, `estado`, `fecha_creacion` |
| `perfiles` | `usuario_id`, `datos_personales`, `datos_medicos`, `privacidad`, `fecha_actualizacion` |
| `contactos` | `usuario_id`, `nombre`, `telefono`, `parentesco`, `posicion`, `fecha_creacion`, `fecha_actualizacion` |
| `qrs` | `_id`, `usuario_id`, `cupo`, `nombre`, `nombre_normalizado`, `descripcion`, `estado`, `fecha_creacion`, `fecha_actualizacion`, `suspendido_por_titular`, `suspendido_por_administrador`, `estado_anterior_administrador` |
| `notificaciones` | `usuario_id`, `texto`, `leido`, `fecha_creacion` |
| `soporte` | `usuario_id`, `asunto`, `mensaje`, `estado`, `respuesta`, `fecha_creacion`, `fecha_actualizacion` |
| `preguntas` | `pregunta`, `respuesta`, `publicado` |
| `registros_admin` | `administrador_id`, `correo_administrador`, `accion`, `tipo_objetivo`, `identificador_objetivo`, `fecha_creacion`, `fecha_expiracion` |
| `intentos_acceso` | `_id`, `cantidad`, `fecha_actualizacion`, `fecha_expiracion`, `bloqueado_hasta` |

Los subdocumentos de `perfiles` usan estos atributos:

- `datos_personales`: `nombre`, `apellido`, `fecha_nacimiento`, `telefono`, `direccion`, `fotografia`.
- `datos_medicos`: `alergias`, `enfermedades`, `medicamentos`, `grupo_sanguineo`, `otros_antecedentes`.
- `privacidad`: indicadores booleanos para decidir qué campos se pueden mostrar en la ficha pública.

Los valores controlados también se almacenan en español: roles `usuario` y `administrador`; estados `activo`, `suspendido`, `pendiente`, `en_revision` y `resuelto`.

## Migración desde el esquema anterior

Antes de ejecutar la versión traducida, realiza una copia de seguridad de MongoDB. Luego inicia ViaSOS: el script `migrar_colecciones_espanol.py` renombra colecciones heredadas y atributos de documentos, incluidos los subdocumentos. La migración conserva `_id`, valida colisiones de claves antes de modificar documentos y detiene el proceso si detecta una colisión que podría sobrescribir información. No elimina ni recrea la base de datos completa.

`_id`, los nombres de métodos de Django/PyMongo, las etiquetas HTML y las claves de configuración exigidas por bibliotecas externas permanecen con su nomenclatura técnica original; no son atributos propios de ViaSOS y cambiarlos rompería la compatibilidad con esas tecnologías.\n\nLa colección de configuración del sistema fue retirada. ViaSOS ya no crea ni consulta una colección `configuracion` para elegir modalidades de contacto.\n