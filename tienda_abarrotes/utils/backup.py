"""Backup automático de la base de datos.

Estrategia simple para una tienda local: cada vez que se abre la app
se hace una copia del archivo .db a:
  1) una carpeta local de respaldos (data/backups/) con fecha,
  2) opcionalmente a una carpeta de la nube si está configurada.

Se conservan los últimos N respaldos locales para no llenar el disco.
"""
import shutil
from datetime import datetime
from pathlib import Path

from database.db import RUTA_DB

CARPETA_BACKUPS = RUTA_DB.parent / "backups"
CARPETA_BACKUPS.mkdir(parents=True, exist_ok=True)

# Si sincronizas Google Drive / OneDrive en la PC de tu suegra, pon aquí
# la ruta (ej. r"C:\Users\...\Google Drive\Tienda") y el backup se copiará
# también ahí. Déjalo vacío para desactivar.
RUTA_NUBE = ""

MAX_RESPALDOS_LOCALES = 30  # se conservan los 30 más recientes


def hacer_backup():
    """Copia el .db con timestamp. Devuelve la ruta del respaldo o None."""
    if not RUTA_DB.exists():
        return None
    marca = datetime.now().strftime("%Y-%m-%d_%H-%M")
    destino_local = CARPETA_BACKUPS / f"tienda_{marca}.db"
    shutil.copy2(RUTA_DB, destino_local)
    _depurar()
    _copiar_a_nube(destino_local)
    return destino_local


def _depurar():
    """Conserva sólo los MAX_RESPALDOS_LOCALES más recientes."""
    backups = sorted(CARPETA_BACKUPS.glob("tienda_*.db"))
    for viejo in backups[:-MAX_RESPALDOS_LOCALES]:
        viejo.unlink(missing_ok=True)


def _copiar_a_nube(origen):
    if not RUTA_NUBE:
        return
    try:
        carpeta = Path(RUTA_NUBE)
        carpeta.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origen, carpeta / origen.name)
    except Exception:
        # si falla la nube, el respaldo local ya está hecho
        pass
