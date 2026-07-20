"""Pantalla de Reportes (Fase 2).

Pestañas:
  - Hoy:      resumen del día + stock bajo
  - Vendidos: productos más vendidos
  - Ganancia: productos que dejan mayor ganancia
  - Precios:  historial de subidas/bajadas de precio
"""
import customtkinter as ctk

from ui.estilo import (
    COLOR_PRIMARIO, COLOR_EXITO, COLOR_ALERTA, COLOR_REPORTE, COLOR_FONDO,
    COLOR_TEXTO, FUENTE_TITULO, FUENTE_SUBTITULO, FUENTE_TEXTO, FUENTE_BOTON,
    FUENTE_BOTON_GR, ALTO_BOTON,
)
from database import ventas as ventas_db
from database import productos as prod_db
from database import fiados as fiados_db
from database import reportes as rep_db


class FrameReportes(ctk.CTkFrame):
    def __init__(self, master, volver_callback):
        super().__init__(master, fg_color=COLOR_FONDO)
        self.volver = volver_callback
        self._construir()

    def _construir(self):
        # encabezado
        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.pack(fill="x", padx=30, pady=(20, 10))
        ctk.CTkLabel(cab, text="📊  REPORTES", font=FUENTE_TITULO,
                     text_color=COLOR_TEXTO).pack(side="left")
        ctk.CTkButton(cab, text="← Volver", width=140, height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=("#bdbdbd", "#4a4a4a"),
                      command=self.volver).pack(side="right")
        ctk.CTkButton(cab, text="↻ Actualizar", width=140, height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=COLOR_PRIMARIO,
                      command=self.recargar).pack(side="right", padx=10)

        # pestañas
        self.tabs = ctk.CTkSegmentedButton(
            self, values=["Hoy", "Más vendidos", "Mayor ganancia", "Precios"],
            command=self._cambiar_tab, font=FUENTE_TEXTO, height=ALTO_BOTON,
        )
        self.tabs.set("Hoy")
        self.tabs.pack(fill="x", padx=30, pady=(0, 10))

        # contenedor del contenido
        self.contenido = ctk.CTkFrame(self, fg_color="transparent")
        self.contenido.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        self.recargar()

    def recargar(self):
        self._cambiar_tab(self.tabs.get())

    def _cambiar_tab(self, tab):
        for w in self.contenido.winfo_children():
            w.destroy()
        if tab == "Hoy":
            self._tab_hoy()
        elif tab == "Más vendidos":
            self._tab_mas_vendidos()
        elif tab == "Mayor ganancia":
            self._tab_mayor_ganancia()
        elif tab == "Precios":
            self._tab_precios()

    # -------------------------------------------------------------- HOY
    def _tab_hoy(self):
        scroll = ctk.CTkScrollableFrame(self.contenido, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        gen = rep_db.resumen_general()
        deuda = fiados_db.deuda_total()
        bajos = prod_db.productos_stock_bajo()

        tarj = ctk.CTkFrame(scroll, fg_color="transparent")
        tarj.pack(fill="x", pady=(0, 15))
        self._tarjeta(tarj, "💵 Ventas de hoy", f"${gen['hoy_total']:.2f}",
                      f"{gen['hoy_tickets']} tickets", COLOR_EXITO)
        self._tarjeta(tarj, "📅 Semana", f"${gen['semana_total']:.2f}",
                      f"{gen['semana_tickets']} tickets", COLOR_PRIMARIO)
        self._tarjeta(tarj, "📝 Fiado pendiente", f"${deuda:.2f}",
                      "por cobrar", COLOR_REPORTE)
        self._tarjeta(tarj, "⚠️ Por reponer", f"{len(bajos)}",
                      "stock bajo", COLOR_ALERTA)

        ctk.CTkLabel(scroll, text="Productos que hay que reponer",
                     font=FUENTE_SUBTITULO, text_color=COLOR_TEXTO).pack(anchor="w", pady=(10, 5))
        if not bajos:
            ctk.CTkLabel(scroll, text="✅ Todo bien, no falta nada.",
                         font=FUENTE_TEXTO, text_color=COLOR_EXITO).pack(anchor="w", pady=5)
        else:
            for p in bajos:
                fila = ctk.CTkFrame(scroll, fg_color="white", corner_radius=8,
                                    border_width=1, border_color="#e2e8f0")
                fila.pack(fill="x", pady=3)
                ctk.CTkLabel(fila, text=f"{p['nombre']}   —   quedan {p['stock']:g} {p['unidad']}  "
                                        f"(mínimo {p['stock_minimo']:g})",
                             font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(
                    side="left", padx=12, pady=10)

    # -------------------------------------------------------- VENDIDOS
    def _tab_mas_vendidos(self):
        datos = rep_db.mas_vendidos(dias=30)
        scroll = ctk.CTkScrollableFrame(self.contenido, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        ctk.CTkLabel(scroll, text="🔝 Productos más vendidos (últimos 30 días)",
                     font=FUENTE_SUBTITULO, text_color=COLOR_TEXTO).pack(anchor="w", pady=(0, 10))
        if not datos:
            self._vacio(scroll, "Aún no hay ventas registradas.")
            return
        for i, p in enumerate(datos, 1):
            self._fila_ranking(scroll, f"#{i}", p["nombre"],
                               f"{p['cantidad_total']:g} vendidos",
                               f"Ingresos: ${p['ingresos']:.2f}", COLOR_EXITO)

    # -------------------------------------------------------- GANANCIA
    def _tab_mayor_ganancia(self):
        datos = rep_db.mayor_ganancia(dias=30)
        scroll = ctk.CTkScrollableFrame(self.contenido, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        ctk.CTkLabel(scroll, text="💰 Productos que dejan mayor ganancia (30 días)",
                     font=FUENTE_SUBTITULO, text_color=COLOR_TEXTO).pack(anchor="w", pady=(0, 10))
        if not datos:
            self._vacio(scroll, "Aún no hay ventas registradas.")
            return
        for i, p in enumerate(datos, 1):
            self._fila_ranking(scroll, f"#{i}", p["nombre"],
                               f"{p['vendidos']:g} vendidos",
                               f"Ganancia: ${p['ganancia']:.2f}", COLOR_REPORTE)

    # ---------------------------------------------------------- PRECIOS
    def _tab_precios(self):
        datos = rep_db.cambios_precio()
        scroll = ctk.CTkScrollableFrame(self.contenido, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        ctk.CTkLabel(scroll, text="📈 Historial de cambios de precio",
                     font=FUENTE_SUBTITULO, text_color=COLOR_TEXTO).pack(anchor="w", pady=(0, 10))
        if not datos:
            self._vacio(scroll, "Todavía no se ha cambiado ningún precio.")
            return
        # encabezado
        cab = ctk.CTkFrame(scroll, fg_color=COLOR_PRIMARIO, corner_radius=8)
        cab.pack(fill="x", pady=(0, 6))
        for txt, w in [("Producto", 2.6), ("Antes", 0.9), ("Ahora", 0.9),
                       ("Cambio", 0.9), ("Fecha", 1.4)]:
            ctk.CTkLabel(cab, text=txt, font=(FUENTE_SUBTITULO[0], 15, "bold"),
                         text_color="white").pack(side="left", expand=True,
                                                  fill="x", padx=4, pady=8)
        for c in datos:
            subio = c["diferencia"] > 0
            diff_txt = f"+${c['diferencia']:.2f}" if subio else f"-${abs(c['diferencia']):.2f}"
            color = COLOR_ALERTA if subio else COLOR_EXITO
            fila = ctk.CTkFrame(scroll, fg_color="white", corner_radius=8,
                                border_width=1, border_color="#e2e8f0")
            fila.pack(fill="x", pady=3)
            valores = [c["nombre"], f"${c['precio_anterior']:.2f}",
                       f"${c['precio_nuevo']:.2f}", diff_txt, c["fecha"]]
            for idx, v in enumerate(valores):
                ctk.CTkLabel(fila, text=v, font=FUENTE_TEXTO,
                             text_color=color if idx == 3 else COLOR_TEXTO).pack(
                    side="left", expand=True, fill="x", padx=4, pady=10)

    # -------------------------------------------------------------- helpers
    def _tarjeta(self, cont, titulo, valor, sub, color):
        t = ctk.CTkFrame(cont, fg_color="white", corner_radius=12,
                         border_width=2, border_color=color, width=200)
        t.pack(side="left", expand=True, fill="x", padx=8, ipady=8)
        ctk.CTkLabel(t, text=titulo, font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(pady=(8, 2))
        ctk.CTkLabel(t, text=valor, font=FUENTE_BOTON_GR, text_color=color).pack()
        ctk.CTkLabel(t, text=sub, font=("Segoe UI", 14), text_color="#718096").pack(pady=(0, 8))

    def _fila_ranking(self, cont, rango, nombre, sub1, sub2, color):
        fila = ctk.CTkFrame(cont, fg_color="white", corner_radius=8,
                            border_width=1, border_color="#e2e8f0")
        fila.pack(fill="x", pady=3)
        ctk.CTkLabel(fila, text=rango, width=60, font=FUENTE_BOTON_GR,
                     text_color=color).pack(side="left", padx=12, pady=10)
        info = ctk.CTkFrame(fila, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(info, text=nombre, font=FUENTE_SUBTITULO,
                     text_color=COLOR_TEXTO, anchor="w").pack(anchor="w")
        ctk.CTkLabel(info, text=f"{sub1}   ·   {sub2}", font=FUENTE_TEXTO,
                     text_color="#718096", anchor="w").pack(anchor="w")

    def _vacio(self, cont, msg):
        ctk.CTkLabel(cont, text=msg, font=FUENTE_TEXTO,
                     text_color=COLOR_TEXTO).pack(pady=40)
