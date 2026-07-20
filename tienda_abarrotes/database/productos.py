"""Operaciones de datos para productos (capa de acceso a BD).

Mantiene la lógica de inventario separada de la interfaz para que sea
fácil de mantener y probar.
"""
from database.db import obtener_conexion


def listar_productos(busqueda=""):
    """Devuelve lista de productos (dicts). Si hay búsqueda, filtra por
    nombre o código de barras."""
    conn = obtener_conexion()
    if busqueda:
        like = f"%{busqueda}%"
        filas = conn.execute(
            """SELECT * FROM productos
               WHERE nombre LIKE ? OR codigo_barras LIKE ?
               ORDER BY nombre COLLATE NOCASE""", (like, like)
        ).fetchall()
    else:
        filas = conn.execute(
            "SELECT * FROM productos ORDER BY nombre COLLATE NOCASE"
        ).fetchall()
    conn.close()
    return [dict(f) for f in filas]


def buscar_por_codigo(codigo_barras):
    """Devuelve un producto (dict) por su código de barras exacto, o None."""
    conn = obtener_conexion()
    fila = conn.execute(
        "SELECT * FROM productos WHERE codigo_barras = ?", (codigo_barras,)
    ).fetchone()
    conn.close()
    return dict(fila) if fila else None


def obtener_producto(producto_id):
    """Devuelve un producto (dict) por su id, o None."""
    conn = obtener_conexion()
    fila = conn.execute(
        "SELECT * FROM productos WHERE id = ?", (producto_id,)
    ).fetchone()
    conn.close()
    return dict(fila) if fila else None


def guardar_producto(datos):
    """Crea o actualiza un producto. Registra cambio de precio en el historial.

    `datos` debe traer: nombre, codigo_barras, precio_compra, precio_venta,
    stock, stock_minimo, unidad, categoria y opcionalmente 'id'.
    """
    conn = obtener_conexion()
    cur = conn.cursor()
    pid = datos.get("id")

    if pid:  # ---- editar existente ----
        anterior = cur.execute(
            "SELECT precio_venta FROM productos WHERE id = ?", (pid,)
        ).fetchone()
        precio_previo = anterior["precio_venta"] if anterior else datos["precio_venta"]

        cur.execute(
            """UPDATE productos SET
                 nombre = ?, codigo_barras = ?, precio_compra = ?,
                 precio_venta = ?, stock = ?, stock_minimo = ?,
                 unidad = ?, categoria = ?
               WHERE id = ?""",
            (datos["nombre"], datos.get("codigo_barras") or None,
             datos["precio_compra"], datos["precio_venta"], datos["stock"],
             datos["stock_minimo"], datos.get("unidad", "pieza"),
             datos.get("categoria") or "General", pid),
        )
        # historial de precio sólo si cambió
        if precio_previo != datos["precio_venta"]:
            cur.execute(
                """INSERT INTO precios_historial
                   (producto_id, precio_anterior, precio_nuevo)
                   VALUES (?, ?, ?)""",
                (pid, precio_previo, datos["precio_venta"]),
            )
    else:     # ---- crear nuevo ----
        cur.execute(
            """INSERT INTO productos
               (nombre, codigo_barras, precio_compra, precio_venta,
                stock, stock_minimo, unidad, categoria)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (datos["nombre"], datos.get("codigo_barras") or None,
             datos["precio_compra"], datos["precio_venta"], datos["stock"],
             datos["stock_minimo"], datos.get("unidad", "pieza"),
             datos.get("categoria") or "General"),
        )
        pid = cur.lastrowid
    conn.commit()
    conn.close()
    return pid


def eliminar_producto(producto_id):
    """Elimina un producto por id."""
    conn = obtener_conexion()
    conn.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
    conn.commit()
    conn.close()


def productos_stock_bajo():
    """Devuelve productos cuyo stock es menor o igual al mínimo."""
    conn = obtener_conexion()
    filas = conn.execute(
        """SELECT * FROM productos
           WHERE stock <= stock_minimo
           ORDER BY nombre COLLATE NOCASE"""
    ).fetchall()
    conn.close()
    return [dict(f) for f in filas]
