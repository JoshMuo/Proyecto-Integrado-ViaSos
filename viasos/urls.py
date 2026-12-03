from django.urls import path
from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("registro/", views.registrar_cuenta, name="registrar_cuenta"),
    path("ingresar/", views.iniciar_sesion, name="iniciar_sesion"),
    path("salir/", views.cerrar_sesion, name="cerrar_sesion"),
    path("panel/", views.panel_usuario, name="panel_usuario"),
    path("perfil/guardar/", views.guardar_perfil, name="guardar_perfil"),
    path("contactos/agregar/", views.agregar_contacto_emergencia, name="agregar_contacto_emergencia"),
    path("contactos/<int:posicion>/actualizar/", views.actualizar_contacto_emergencia, name="actualizar_contacto_emergencia"),
    path("contactos/<int:posicion>/eliminar/", views.eliminar_contacto_emergencia, name="eliminar_contacto_emergencia"),
    path("qr/crear/", views.crear_codigo_qr, name="crear_codigo_qr"),
    path("qr/<str:token>/estado/", views.cambiar_estado_qr, name="cambiar_estado_qr"),
    path("qr/suspender-todos/", views.suspender_todos_qr, name="suspender_todos_qr"),
    path("qr/<str:token>/eliminar/", views.eliminar_codigo_qr, name="eliminar_codigo_qr"),
    path("qr/<str:token>/", views.ficha_publica_emergencia, name="ficha_publica_emergencia"),
    path("mis-qrs/<str:token>/", views.detalle_codigo_qr, name="detalle_codigo_qr"),
    path("qr/<str:token>/imagen/", views.imagen_codigo_qr, name="imagen_codigo_qr"),
    path("admin-viasos/", views.panel_administrativo, name="panel_administrativo"),
    path("admin-viasos/usuarios/", views.administrar_usuarios, name="administrar_usuarios"),
    path("admin-viasos/usuarios/<str:identificador_usuario>/estado/", views.cambiar_estado_usuario, name="cambiar_estado_usuario"),
    path("admin-viasos/soporte/", views.gestionar_soporte, name="gestionar_soporte"),
    path("admin-viasos/soporte/<str:identificador_solicitud>/", views.actualizar_solicitud_soporte, name="actualizar_solicitud_soporte"),
    path("soporte/nuevo/", views.crear_solicitud_soporte, name="crear_solicitud_soporte"),
]
