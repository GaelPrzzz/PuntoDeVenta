"""Generación de etiquetas con código QR para productos.

Para productos sin código de barras de fábrica, generamos un QR propio
que al escanearlo abre directo el producto en la venta. La etiqueta
incluye nombre, precio y el QR, lista para imprimir en hoja normal.
"""
import io
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont

# Las etiquetas se guardan en data/etiquetas/
CARPETA_ETIQUETAS = Path(__file__).resolve().parent.parent / "data" / "etiquetas"
CARPETA_ETIQUETAS.mkdir(parents=True, exist_ok=True)

# Prefijo interno: al escanear, la app reconoce que es un producto nuestro.
PREFIJO_QR = "TIENDA:"

# Tamaño de la etiqueta en milímetros (formato sugerido para hoja A4)
ETIQ_ANCHO_MM = 70
ETIQ_ALTO_MM = 40


def _fuente(tam):
    """Intenta cargar una fuente del sistema; si no, usa la default."""
    for nombre in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(nombre, tam)
        except OSError:
            continue
    return ImageFont.load_default()


def generar_qr(producto_id, codigo):
    """Genera la imagen PIL del QR para un producto."""
    datos = f"{PREFIJO_QR}{producto_id}:{codigo}"
    qr = qrcode.QRCode(
        version=None, error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=6, border=2,
    )
    qr.add_data(datos)
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white").convert("RGB")


def generar_etiqueta(producto):
    """Crea una etiqueta individual (PIL Image) con nombre, precio y QR.

    producto: dict con id, nombre, precio_venta, codigo_barras
    """
    # lienzo blanco
    img = Image.new("RGB", (ETIQ_ANCHO_MM * 6, ETIQ_ALTO_MM * 6), "white")
    draw = ImageDraw.Draw(img)

    f_nombre = _fuente(22)
    f_precio = _fuente(38)
    f_cod = _fuente(14)

    # QR a la derecha
    qr = generar_qr(producto["id"], producto.get("codigo_barras") or str(producto["id"]))
    qr = qr.resize((180, 180))
    img.paste(qr, (img.width - 200, 30))

    # texto a la izquierda
    nombre = producto["nombre"]
    if len(nombre) > 24:
        nombre = nombre[:23] + "…"
    draw.text((20, 25), nombre, fill="black", font=f_nombre)
    draw.text((20, 70), f"${producto['precio_venta']:.2f}", fill="#2f855a", font=f_precio)
    cod = producto.get("codigo_barras") or f"ID {producto['id']}"
    draw.text((20, 175), cod, fill="#666666", font=f_cod)

    return img


def generar_hoja_etiquetas(productos, filas=4, columnas=3):
    """Compone una hoja A4 con varias etiquetas y la devuelve como PIL Image.

    productos: lista de dicts (uno por etiqueta a imprimir)
    """
    # A4 a 150 dpi aprox
    hoja = Image.new("RGB", (1240, 1754), "white")
    ancho_e = ETIQ_ANCHO_MM * 6
    alto_e = ETIQ_ALTO_MM * 6
    margen_x, margen_y = 40, 40
    espacio_x = (hoja.width - 2 * margen_x - columnas * ancho_e) // max(columnas - 1, 1) if columnas > 1 else 0

    idx = 0
    for f in range(filas):
        for c in range(columnas):
            if idx >= len(productos):
                break
            etiqueta = generar_etiqueta(productos[idx])
            x = margen_x + c * (ancho_e + espacio_x)
            y = margen_y + f * (alto_e + 30)
            hoja.paste(etiqueta, (x, y))
            idx += 1
    return hoja


def guardar_hoja_pdf(productos, ruta=None):
    """Genera la hoja de etiquetas y la guarda como PDF. Devuelve la ruta."""
    if ruta is None:
        ruta = CARPETA_ETIQUETAS / "etiquetas.pdf"
    hoja = generar_hoja_etiquetas(productos)
    hoja.save(ruta, "PDF", resolution=150.0)
    return ruta


def guardar_hoja_png(productos, ruta=None):
    """Genera la hoja de etiquetas y la guarda como PNG. Devuelve la ruta."""
    if ruta is None:
        ruta = CARPETA_ETIQUETAS / "etiquetas.png"
    hoja = generar_hoja_etiquetas(productos)
    hoja.save(ruta, "PNG")
    return ruta


def abrir_para_imprimir(ruta):
    """Abre el archivo con la aplicación predeterminada (para imprimir)."""
    import os
    import sys
    if sys.platform == "win32":
        os.startfile(str(ruta))     # type: ignore[attr-defined]
    else:
        import subprocess
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(ruta)])


def reconocer_qr_escaneado(texto):
    """Si un escaneo viene con nuestro prefijo interno, devuelve el producto_id.

    Devuelve None si el texto no es un QR nuestro.
    """
    if not texto or not texto.startswith(PREFIJO_QR):
        return None
    try:
        cuerpo = texto[len(PREFIJO_QR):]
        return int(cuerpo.split(":")[0])
    except (ValueError, IndexError):
        return None
