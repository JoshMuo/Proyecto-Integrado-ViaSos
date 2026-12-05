import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from viasos.db import comprobar_base_datos
try:
    comprobar_base_datos()
    print("OK: MongoDB está funcionando y acepta conexiones.")
except Exception as exc:
    print("ERROR: no se pudo conectar a MongoDB.")
    print("Comprueba que MongoDB Community Server esté instalado y ejecutándose.")
    raise SystemExit(1)
