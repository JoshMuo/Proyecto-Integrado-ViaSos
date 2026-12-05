"""Pruebas de normalización de teléfonos para enlaces SMS."""
from django.test import SimpleTestCase

from viasos.utils import normalizar_telefono_sms


class NormalizarTelefonoSmsTests(SimpleTestCase):
    def test_conserva_codigo_de_pais_y_quita_separadores(self):
        self.assertEqual(normalizar_telefono_sms(" +56 (9) 1234-5678 "), "+56912345678")

    def test_conserva_numero_sin_codigo_de_pais(self):
        self.assertEqual(normalizar_telefono_sms("9 1234 5678"), "912345678")

    def test_numero_sin_digitos_devuelve_vacio(self):
        self.assertEqual(normalizar_telefono_sms(" -- () "), "")

    def test_no_inventa_codigo_de_pais(self):
        self.assertEqual(normalizar_telefono_sms("56912345678"), "56912345678")
