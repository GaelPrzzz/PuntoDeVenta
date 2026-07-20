"""Configuración visual de la app: fuentes grandes, colores y estilos.

Diseñado para una persona adulta: tipografía grande, alto contraste,
colores claros y pocos elementos por pantalla.
"""
import customtkinter as ctk

# ---- Tema general ----
ctk.set_appearance_mode("light")          # fondo claro, más legible
ctk.set_default_color_theme("blue")

# ---- Paleta de colores (amigable y con buen contraste) ----
COLOR_PRIMARIO = "#2b6cb0"      # azul para acciones principales
COLOR_EXITO    = "#2f855a"      # verde (vender, confirmar)
COLOR_ALERTA   = "#c53030"      # rojo (stock bajo, borrar)
COLOR_FIADO    = "#b7791f"      # ámbar (fiados)
COLOR_REPORTE  = "#6b46c1"      # morado (reportes)
COLOR_FONDO    = "#f7fafc"
COLOR_TARJETA  = "#ffffff"
COLOR_TEXTO    = "#1a202c"

# ---- Tipografía ----
# Tamaños grandes para que tu suegra vea todo sin esfuerzo.
FUENTE_TITULO   = ("Segoe UI", 26, "bold")
FUENTE_SUBTITULO = ("Segoe UI", 20, "bold")
FUENTE_TEXTO    = ("Segoe UI", 18)
FUENTE_BOTON    = ("Segoe UI", 22, "bold")
FUENTE_BOTON_GR = ("Segoe UI", 30, "bold")   # botones gigantes del menú
FUENTE_PEQUENA  = ("Segoe UI", 14)

# ---- Medidas de botones (grandes, fáciles de tocar) ----
ALTO_BOTON_GR   = 110      # botones del menú principal
ALTO_BOTON      = 52
ANCHO_BOTON     = 220
RADIO_ESQUINAS  = 14


def aplicar_estilo_boton(boton, color=COLOR_PRIMARIO, texto_blanco=True):
    """Aplica colores y bordes uniformes a un botón."""
    boton.configure(
        fg_color=color,
        hover_color=_oscurecer(color),
        text_color="#ffffff" if texto_blanco else COLOR_TEXTO,
        corner_radius=RADIO_ESQUINAS,
        font=FUENTE_BOTON,
        height=ALTO_BOTON,
    )


def _oscurecer(hex_color, factor=0.82):
    """Devuelve una versión más oscura de un color hex."""
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (int(c * factor) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"
