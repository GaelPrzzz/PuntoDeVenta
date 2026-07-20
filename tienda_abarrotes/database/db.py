"""Conexión central a la base de datos SQLite."""
import sqlite3
from pathlib import Path

# Carpeta de datos (junto a este archivo -> ../data/tienda.db)
CARPETA_DATA = Path(__file__).resolve().parent.parent / "data"
CARPETA_DATA.mkdir(parents=True, exist_ok=True)
RUTA_DB = CARPETA_DATA / "tienda.db"


def obtener_conexion():
    """Devuelve una conexión nueva a SQLite con claves foráneas activadas."""
    conn = sqlite3.connect(RUTA_DB)
    conn.row_factory = sqlite3.Row  # acceso por nombre de columna
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn
