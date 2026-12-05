import ast
from pathlib import Path
from django.test import SimpleTestCase


class PruebasConsistenciaCodigoQR(SimpleTestCase):
    """Evita que las operaciones QR vuelvan a consultar una colección distinta de qrs."""

    def test_vistas_no_consultan_una_coleccion_qr_alternativa(self):
        archivo = Path(__file__).resolve().parents[1] / "views.py"
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))
        atributos_coleccion = {
            nodo.attr
            for nodo in ast.walk(arbol)
            if isinstance(nodo, ast.Attribute)
            and isinstance(nodo.value, ast.Name)
            and nodo.value.id in {"db", "database"}
        }
        self.assertIn("qrs", atributos_coleccion)
        self.assertNotIn("codigos_qr", atributos_coleccion)

    def test_operaciones_qr_principales_estan_declaradas(self):
        archivo = Path(__file__).resolve().parents[1] / "views.py"
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))
        funciones = {nodo.name for nodo in arbol.body if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef))}
        requeridas = {
            "crear_codigo_qr",
            "cambiar_estado_qr",
            "suspender_todos_qr",
            "eliminar_codigo_qr",
            "imagen_codigo_qr",
            "detalle_codigo_qr",
            "ficha_publica_emergencia",
        }
        self.assertTrue(requeridas.issubset(funciones))
