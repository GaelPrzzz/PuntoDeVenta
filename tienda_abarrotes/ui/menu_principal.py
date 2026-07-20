"""Menú principal de la app.

Cuatro botones grandes y claros: Vender, Inventario, Fiados, Reporte.
Pensado para que tu suegra vea exactamente qué hacer en cada momento.
"""
import customtkinter as ctk

from ui.estilo import (
    COLOR_EXITO, COLOR_PRIMARIO, COLOR_FIADO, COLOR_REPORTE, COLOR_FONDO,
    COLOR_TEXTO, FUENTE_TITULO, FUENTE_BOTON_GR, ALTO_BOTON_GR, RADIO_ESQUINAS,
)
from database import ventas as ventas_db
from database import fiados as fiados_db


class FrameMenu(ctk.CTkFrame):
    def __init__(self, master, navegar):
        """navegar: función(nombre_pantalla) que cambia de vista."""
        super().__init__(master, fg_color=COLOR_FONDO)
        self.navegar = navegar
        self._construir()

    def _construir(self):
        # título grande
        ctk.CTkLabel(self, text="🛍️  TIENDA", font=("Segoe UI", 40, "bold"),
                     text_color=COLOR_PRIMARIO).pack(pady=(40, 5))
        ctk.CTkLabel(self, text="¿Qué quiere hacer?", font=("Segoe UI", 22),
                     text_color=COLOR_TEXTO).pack(pady=(0, 30))

        # botones en grid 2x2
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(pady=10)

        botones = [
            ("🛒  VENDER", COLOR_EXITO, "venta"),
            ("🧾  INVENTARIO", COLOR_PRIMARIO, "inventario"),
            ("📝  FIADOS", COLOR_FIADO, "fiados"),
            ("📊  REPORTE", COLOR_REPORTE, "reportes"),
        ]
        for i, (texto, color, key) in enumerate(botones):
            btn = ctk.CTkButton(grid, text=texto, font=FUENTE_BOTON_GR,
                                fg_color=color, hover_color=color,
                                text_color="white", corner_radius=RADIO_ESQUINAS,
                                height=ALTO_BOTON_GR, width=300,
                                command=lambda k=key: self.navegar(k))
            btn.grid(row=i // 2, column=i % 2, padx=15, pady=15)

        # resumen rápido abajo
        self.lbl_resumen = ctk.CTkLabel(self, text="", font=("Segoe UI", 18),
                                        text_color=COLOR_TEXTO)
        self.lbl_resumen.pack(pady=(25, 30))

    def refrescar(self):
        """Actualiza el resumen inferior al volver al menú."""
        v = ventas_db.ventas_del_dia()
        deuda = fiados_db.deuda_total()
        self.lbl_resumen.configure(
            text=f"Hoy: {v['n']} ventas  ·  ${v['total']:.2f}  ·  Fiado: ${deuda:.2f}"
        )
