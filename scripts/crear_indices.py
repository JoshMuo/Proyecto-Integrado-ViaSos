import os, sys
from pathlib import Path
from dotenv import load_dotenv
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
load_dotenv(BASE / ".env")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from viasos.db import crear_indices
crear_indices()
print("OK: indices de MongoDB verificados.")
