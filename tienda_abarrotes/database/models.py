"""Definición y creación de las tablas de la base de datos."""
from database.db import obtener_conexion


def crear_tablas():
    """Crea todas las tablas si no existen (idempotente)."""
    conn = obtener_conexion()
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS productos (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre          TEXT    NOT NULL,
        codigo_barras   TEXT    UNIQUE,
        precio_compra   REAL    NOT NULL DEFAULT 0,
        precio_venta    REAL    NOT NULL DEFAULT 0,
        stock           REAL    NOT NULL DEFAULT 0,
        stock_minimo    REAL    NOT NULL DEFAULT 0,
        unidad          TEXT    NOT NULL DEFAULT 'pieza',  -- pieza / kilo / gramo
        categoria       TEXT    DEFAULT 'General',
        creado          TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
    );

    CREATE TABLE IF NOT EXISTS precios_historial (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        producto_id     INTEGER NOT NULL,
        precio_anterior REAL    NOT NULL,
        precio_nuevo    REAL    NOT NULL,
        fecha           TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
        FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS fiados_clientes (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre          TEXT    NOT NULL,
        telefono        TEXT    DEFAULT '',
        saldo_actual    REAL    NOT NULL DEFAULT 0,
        creado          TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
    );

    CREATE TABLE IF NOT EXISTS ventas (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha           TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
        total           REAL    NOT NULL DEFAULT 0,
        tipo_pago       TEXT    NOT NULL DEFAULT 'efectivo',  -- efectivo / fiado
        cliente_id      INTEGER,
        FOREIGN KEY (cliente_id) REFERENCES fiados_clientes(id) ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS ventas_detalle (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        venta_id        INTEGER NOT NULL,
        producto_id     INTEGER NOT NULL,
        cantidad        REAL    NOT NULL,
        precio_unitario REAL    NOT NULL,
        subtotal        REAL    NOT NULL,
        FOREIGN KEY (venta_id) REFERENCES ventas(id) ON DELETE CASCADE,
        FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE RESTRICT
    );

    CREATE TABLE IF NOT EXISTS fiados_movimientos (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id      INTEGER NOT NULL,
        tipo            TEXT    NOT NULL,   -- cargo (debe más) / abono (paga)
        monto           REAL    NOT NULL,
        fecha           TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
        descripcion     TEXT    DEFAULT '',
        venta_id        INTEGER,
        FOREIGN KEY (cliente_id) REFERENCES fiados_clientes(id) ON DELETE CASCADE,
        FOREIGN KEY (venta_id) REFERENCES ventas(id) ON DELETE SET NULL
    );
    """)
    conn.commit()
    conn.close()


if __name__ == "__main__":
    crear_tablas()
    print("Tablas creadas correctamente.")
