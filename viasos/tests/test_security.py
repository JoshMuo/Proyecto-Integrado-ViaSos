from datetime import date, timedelta
from django.test import SimpleTestCase
from viasos.security import (
    normalizar_telefono_chileno, interpretar_fecha_nacimiento, validar_nombre_persona,
    validar_correo, limpiar_texto, GRUPOS_SANGUINEOS
)


class PruebasValidacionDatosUsuario(SimpleTestCase):
    def test_normalizacion_telefono_chileno(self):
        self.assertEqual(normalizar_telefono_chileno("+56 9 1234 5678"), "+56912345678")
        self.assertEqual(normalizar_telefono_chileno("912345678"), "+56912345678")

    def test_rechazo_telefono_invalido(self):
        self.assertIsNone(normalizar_telefono_chileno("91234"))
        self.assertIsNone(normalizar_telefono_chileno("abcdefghij"))
        self.assertIsNone(normalizar_telefono_chileno("+++56912345678"))

    def test_telefono_opcional(self):
        self.assertEqual(normalizar_telefono_chileno(""), "")

    def test_fecha_nacimiento_valida(self):
        value = (date.today() - timedelta(days=365)).isoformat()
        self.assertEqual(interpretar_fecha_nacimiento(value), date.fromisoformat(value))

    def test_rechazo_fecha_futura(self):
        future = (date.today() + timedelta(days=1)).isoformat()
        with self.assertRaises(ValueError):
            interpretar_fecha_nacimiento(future)

    def test_rechazo_fecha_inexistente(self):
        with self.assertRaises(ValueError):
            interpretar_fecha_nacimiento("2001-02-29")

    def test_fecha_vacia_opcional(self):
        self.assertIsNone(interpretar_fecha_nacimiento(""))

    def test_nombre_persona(self):
        self.assertTrue(validar_nombre_persona("María José", 50))
        self.assertFalse(validar_nombre_persona("María2", 50))
        self.assertFalse(validar_nombre_persona("   ", 50))

    def test_correo(self):
        self.assertTrue(validar_correo("persona@example.cl"))
        self.assertFalse(validar_correo("persona-sin-arroba.example.cl"))

    def test_lista_grupos_sanguineos(self):
        self.assertEqual(len(GRUPOS_SANGUINEOS), 9)
        self.assertIn("O+", GRUPOS_SANGUINEOS)

    def test_limite_y_caracteres_de_control(self):
        with self.assertRaises(ValueError):
            limpiar_texto("x" * 11, 10)
        with self.assertRaises(ValueError):
            limpiar_texto("texto\x00invalido", 30)
