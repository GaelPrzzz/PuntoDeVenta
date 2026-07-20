"""Operaciones de datos para fiados (crédito a clientes).

Modelo de saldos: cada cliente tiene un saldo_actual. Los cargos
(ventas a crédito) lo suben; los abonos (pagos parciales) lo bajan.
Cada movimiento queda registrado para el historial.
"""
from database.db import obtener_conexion


def listar_clientes(busqueda=""):
    """Clientes ordenados por nombre. Filtra por nombre si hay búsqueda."""
    conn = obtener_conexion()
    if busqueda:
        like = f"%{busqueda}%"
        filas = conn.execute(
            """SELECT * FROM fiados_clientes
               WHERE nombre LIKE ? ORDER BY nombre COLLATE NOCASE""", (like,)
        ).fetchall()
    else:
        filas = conn.execute(
            "SELECT * FROM fiados_clientes ORDER BY nombre COLLATE NOCASE"
        ).fetchall()
    conn.close()
    return [dict(f) for f in filas]


def obtener_cliente(cliente_id):
    conn = obtener_conexion()
    f = conn.execute(
        "SELECT * FROM fiados_clientes WHERE id = ?", (cliente_id,)
    ).fetchone()
    conn.close()
    return dict(f) if f else None


def crear_cliente(nombre, telefono=""):
    conn = obtener_conexion()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO fiados_clientes (nombre, telefono) VALUES (?, ?)",
        (nombre, telefono),
    )
    conn.commit()
    cid = cur.lastrowid
    conn.close()
    return cid


def editar_cliente(cliente_id, nombre, telefono):
    conn = obtener_conexion()
    conn.execute(
        "UPDATE fiados_clientes SET nombre = ?, telefono = ? WHERE id = ?",
        (nombre, telefono, cliente_id),
    )
    conn.commit()
    conn.close()


def eliminar_cliente(cliente_id):
    conn = obtener_conexion()
    conn.execute("DELETE FROM fiados_clientes WHERE id = ?", (cliente_id,))
    conn.commit()
    conn.close()


def registrar_abono(cliente_id, monto, descripcion="Abono"):
    """Registra un pago parcial del cliente y baja su saldo."""
    if monto <= 0:
        raise ValueError("El abono debe ser mayor a 0.")
    conn = obtener_conexion()
    cur = conn.cursor()
    try:
        cur.execute(
            """INSERT INTO fiados_movimientos
               (cliente_id, tipo, monto, descripcion)
               VALUES (?, 'abono', ?, ?)""",
            (cliente_id, monto, descripcion),
        )
        cur.execute(
            "UPDATE fiados_clientes SET saldo_actual = saldo_actual - ? WHERE id = ?",
            (monto, cliente_id),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def movimientos_cliente(cliente_id):
    """Historial de cargos y abonos del cliente (más reciente primero)."""
    conn = obtener_conexion()
    filas = conn.execute(
        """SELECT * FROM fiados_movimientos
           WHERE cliente_id = ? ORDER BY fecha DESC, id DESC""",
        (cliente_id,),
    ).fetchall()
    conn.close()
    return [dict(f) for f in filas]


def deuda_total():
    """Suma de todos los saldos pendientes."""
    conn = obtener_conexion()
    fila = conn.execute(
        "SELECT COALESCE(SUM(saldo_actual), 0) AS total FROM fiados_clientes"
    ).fetchone()
    conn.close()
    return fila["total"] if fila else 0.0
