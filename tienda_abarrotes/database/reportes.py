"""Consultas para reportes avanzados (Fase 2).

Todas devuelven listas de dicts para que la interfaz sólo se encargue
de mostrarlas. Las consultas usan agregaciones de SQLite.
"""
from datetime import datetime, timedelta
from database.db import obtener_conexion


def mas_vendidos(limite=15, dias=30):
    """Productos más vendidos (por cantidad) en los últimos `dias` días.

    Devuelve: [{nombre, cantidad_total, ingresos, veces}, ...]
    """
    desde = (datetime.now() - timedelta(days=dias)).strftime("%Y-%m-%d")
    conn = obtener_conexion()
    filas = conn.execute(
        """SELECT p.nombre,
                  SUM(vd.cantidad)        AS cantidad_total,
                  SUM(vd.subtotal)        AS ingresos,
                  COUNT(vd.id)            AS veces
           FROM ventas_detalle vd
           JOIN ventas   v ON v.id = vd.venta_id
           JOIN productos p ON p.id = vd.producto_id
           WHERE date(v.fecha) >= ?
           GROUP BY p.id
           ORDER BY cantidad_total DESC
           LIMIT ?""",
        (desde, limite),
    ).fetchall()
    conn.close()
    return [dict(f) for f in filas]


def mayor_ganancia(limite=15, dias=30):
    """Productos que dejan mayor ganancia (precio_venta - precio_compra)
    ponderada por lo vendido en los últimos `dias` días.

    Devuelve: [{nombre, vendidos, ganancia}, ...]
    """
    desde = (datetime.now() - timedelta(days=dias)).strftime("%Y-%m-%d")
    conn = obtener_conexion()
    filas = conn.execute(
        """SELECT p.nombre,
                  SUM(vd.cantidad) AS vendidos,
                  SUM(vd.cantidad * (p.precio_venta - p.precio_compra)) AS ganancia
           FROM ventas_detalle vd
           JOIN ventas   v ON v.id = vd.venta_id
           JOIN productos p ON p.id = vd.producto_id
           WHERE date(v.fecha) >= ?
           GROUP BY p.id
           ORDER BY ganancia DESC
           LIMIT ?""",
        (desde, limite),
    ).fetchall()
    conn.close()
    return [dict(f) for f in filas]


def ventas_periodo(dias=7):
    """Total de ventas (ingresos y nº de tickets) por día, últimos `dias` días.

    Devuelve: [{fecha, tickets, total}, ...] ordenado por fecha asc.
    """
    desde = (datetime.now() - timedelta(days=dias)).strftime("%Y-%m-%d")
    conn = obtener_conexion()
    filas = conn.execute(
        """SELECT date(v.fecha) AS fecha,
                  COUNT(*)       AS tickets,
                  SUM(v.total)   AS total
           FROM ventas v
           WHERE date(v.fecha) >= ?
           GROUP BY date(v.fecha)
           ORDER BY fecha ASC""",
        (desde,),
    ).fetchall()
    conn.close()
    return [dict(f) for f in filas]


def cambios_precio(producto_id=None, limite=50):
    """Historial de subidas/bajadas de precio.

    Si producto_id es None, devuelve todos los cambios recientes.
    Devuelve: [{id, producto_id, nombre, precio_anterior, precio_nuevo,
                diferencia, fecha}, ...]
    """
    conn = obtener_conexion()
    if producto_id:
        filas = conn.execute(
            """SELECT h.*, p.nombre,
                      ROUND(h.precio_nuevo - h.precio_anterior, 2) AS diferencia
               FROM precios_historial h
               JOIN productos p ON p.id = h.producto_id
               WHERE h.producto_id = ?
               ORDER BY h.fecha DESC, h.id DESC""",
            (producto_id,),
        ).fetchall()
    else:
        filas = conn.execute(
            """SELECT h.*, p.nombre,
                      ROUND(h.precio_nuevo - h.precio_anterior, 2) AS diferencia
               FROM precios_historial h
               JOIN productos p ON p.id = h.producto_id
               ORDER BY h.fecha DESC, h.id DESC
               LIMIT ?""",
            (limite,),
        ).fetchall()
    conn.close()
    return [dict(f) for f in filas]


def resumen_general():
    """KPIs rápidos para encabezado de reportes."""
    conn = obtener_conexion()
    hoy = conn.execute(
        """SELECT COUNT(*) AS n, COALESCE(SUM(total),0) AS total
           FROM ventas WHERE date(fecha)=date('now','localtime')"""
    ).fetchone()
    semana = conn.execute(
        """SELECT COUNT(*) AS n, COALESCE(SUM(total),0) AS total
           FROM ventas WHERE date(fecha) >= date('now','localtime','-7 days')"""
    ).fetchone()
    conn.close()
    return {
        "hoy_tickets": hoy["n"], "hoy_total": hoy["total"],
        "semana_tickets": semana["n"], "semana_total": semana["total"],
    }
