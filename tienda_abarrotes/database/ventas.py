"""Operaciones de datos para ventas.

Una venta registra un encabezado (ventas) + sus partidas (ventas_detalle),
y descuenta el stock de cada producto involucrado. Todo en una transacción.
"""
from database.db import obtener_conexion


def registrar_venta(items, tipo_pago="efectivo", cliente_id=None):
    """Registra una venta completa.

    items: lista de dicts con claves -> producto_id, cantidad, precio_unitario
    tipo_pago: 'efectivo' o 'fiado'
    cliente_id: requerido si tipo_pago == 'fiado'

    Devuelve el id de la venta creada.
    """
    conn = obtener_conexion()
    cur = conn.cursor()
    total = sum(round(i["cantidad"] * i["precio_unitario"], 2) for i in items)

    try:
        cur.execute(
            "INSERT INTO ventas (total, tipo_pago, cliente_id) VALUES (?, ?, ?)",
            (total, tipo_pago, cliente_id),
        )
        venta_id = cur.lastrowid

        for i in items:
            subtotal = round(i["cantidad"] * i["precio_unitario"], 2)
            cur.execute(
                """INSERT INTO ventas_detalle
                   (venta_id, producto_id, cantidad, precio_unitario, subtotal)
                   VALUES (?, ?, ?, ?, ?)""",
                (venta_id, i["producto_id"], i["cantidad"],
                 i["precio_unitario"], subtotal),
            )
            # descontar stock
            cur.execute(
                "UPDATE productos SET stock = stock - ? WHERE id = ?",
                (i["cantidad"], i["producto_id"]),
            )

        # si fue a fiado, registrar cargo al cliente
        if tipo_pago == "fiado" and cliente_id:
            cur.execute(
                """INSERT INTO fiados_movimientos
                   (cliente_id, tipo, monto, descripcion, venta_id)
                   VALUES (?, 'cargo', ?, 'Venta a crédito', ?)""",
                (cliente_id, total, venta_id),
            )
            cur.execute(
                "UPDATE fiados_clientes SET saldo_actual = saldo_actual + ? WHERE id = ?",
                (total, cliente_id),
            )

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return venta_id


def ventas_del_dia():
    """Devuelve resumen de ventas de hoy (total y número de tickets)."""
    conn = obtener_conexion()
    fila = conn.execute(
        """SELECT COUNT(*) AS n, COALESCE(SUM(total), 0) AS total
           FROM ventas
           WHERE date(fecha) = date('now','localtime')"""
    ).fetchone()
    conn.close()
    return dict(fila) if fila else {"n": 0, "total": 0.0}
