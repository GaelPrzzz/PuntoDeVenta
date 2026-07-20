"""Pantalla de Inventario.

Permite ver, buscar, agregar, editar y eliminar productos. La captura
del código de barras funciona con cualquier lector USB (que envía el
código como si fuera teclado y termina con Enter).
"""
import customtkinter as ctk
from tkinter import messagebox

from ui.estilo import (
    COLOR_PRIMARIO, COLOR_EXITO, COLOR_ALERTA, COLOR_REPORTE, COLOR_FONDO,
    COLOR_TEXTO, FUENTE_TITULO, FUENTE_SUBTITULO, FUENTE_TEXTO, FUENTE_BOTON,
    FUENTE_PEQUENA, ALTO_BOTON, ALTO_BOTON_GR, RADIO_ESQUINAS,
)
from database import productos as prod_db

UNIDADES = ["pieza", "kilo", "gramo", "litro", "mililitro"]


class FrameInventario(ctk.CTkFrame):
    def __init__(self, master, volver_callback):
        super().__init__(master, fg_color=COLOR_FONDO)
        self.volver = volver_callback
        self._construir()

    def _construir(self):
        # ---- Encabezado ----
        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.pack(fill="x", padx=30, pady=(20, 10))
        ctk.CTkLabel(cab, text="🧾  INVENTARIO", font=FUENTE_TITULO,
                     text_color=COLOR_TEXTO).pack(side="left")
        ctk.CTkButton(cab, text="← Volver", width=140, height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=("#bdbdbd", "#4a4a4a"),
                      hover_color=("#9e9e9e", "#3a3a3a"),
                      command=self.volver).pack(side="right")

        # ---- Barra de búsqueda + botón nuevo ----
        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", padx=30, pady=(0, 10))
        self.entry_buscar = ctk.CTkEntry(barra, placeholder_text="Buscar por nombre o código...",
                                         font=FUENTE_TEXTO, height=ALTO_BOTON,
                                         width=420)
        self.entry_buscar.pack(side="left", padx=(0, 10))
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.recargar())
        ctk.CTkButton(barra, text="🔍", width=60, height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=COLOR_PRIMARIO,
                      command=self.recargar).pack(side="left", padx=(0, 10))
        ctk.CTkButton(barra, text="+ Agregar producto", height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=COLOR_EXITO,
                      command=self.abrir_formulario).pack(side="right")
        ctk.CTkButton(barra, text="🏷️ Etiquetas", height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=COLOR_REPORTE,
                      command=self.abrir_etiquetas).pack(side="right", padx=(0, 8))

        # ---- Tabla (scrollable) ----
        cont = ctk.CTkFrame(self, fg_color="transparent")
        cont.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        self.scroll = ctk.CTkScrollableFrame(cont, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True)
        self.recargar()

    # -------------------------------------------------------------- listado
    def recargar(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        busqueda = self.entry_buscar.get().strip()
        lista = prod_db.listar_productos(busqueda)

        if not lista:
            ctk.CTkLabel(self.scroll, text="No hay productos. Presione \"Agregar producto\".",
                         font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(pady=40)
            return

        # encabezado de columnas
        cab = ctk.CTkFrame(self.scroll, fg_color=COLOR_PRIMARIO, corner_radius=8)
        cab.pack(fill="x", pady=(0, 6))
        cols = [("Nombre", 3.0), ("Código", 1.4), ("P. Venta", 0.9),
                ("Stock", 0.7), ("Mínimo", 0.7), ("Unidad", 0.7)]
        for texto, peso in cols:
            ctk.CTkLabel(cab, text=texto, font=(FUENTE_SUBTITULO[0], 16, "bold"),
                         text_color="white").pack(side="left", expand=True,
                                                  fill="x", padx=4, pady=8)

        # filas
        for p in lista:
            fila = ctk.CTkFrame(self.scroll, fg_color="white", corner_radius=8,
                                border_width=1, border_color="#e2e8f0")
            fila.pack(fill="x", pady=3)
            bajo = p["stock"] <= p["stock_minimo"]
            valores = [
                p["nombre"],
                p["codigo_barras"] or "—",
                f"${p['precio_venta']:.2f}",
                f"{p['stock']:g}",
                f"{p['stock_minimo']:g}",
                p["unidad"],
            ]
            for val in valores:
                color = COLOR_ALERTA if (bajo and val == f"{p['stock']:g}") else COLOR_TEXTO
                ctk.CTkLabel(fila, text=val, font=FUENTE_TEXTO,
                             text_color=color, anchor="w").pack(
                    side="left", expand=True, fill="x", padx=4, pady=10)

            # botones de acción por fila
            accs = ctk.CTkFrame(fila, fg_color="transparent")
            accs.pack(side="right", padx=6)
            ctk.CTkButton(accs, text="✏️", width=50, height=38, font=FUENTE_TEXTO,
                          fg_color=COLOR_PRIMARIO,
                          command=lambda pid=p["id"]: self.abrir_formulario(pid)).pack(side="left", padx=2)
            ctk.CTkButton(accs, text="🗑️", width=50, height=38, font=FUENTE_TEXTO,
                          fg_color=COLOR_ALERTA,
                          command=lambda pid=p["id"], nom=p["nombre"]: self.borrar(pid, nom)).pack(side="left", padx=2)

    # -------------------------------------------------------------- CRUD
    def abrir_formulario(self, producto_id=None):
        FormularioProducto(self, producto_id, self.recargar)

    def abrir_etiquetas(self):
        from ui.etiquetas import VentanaEtiquetas
        VentanaEtiquetas(self)

    def borrar(self, pid, nombre):
        if messagebox.askyesno("Confirmar", f"¿Eliminar \"{nombre}\" del inventario?"):
            try:
                prod_db.eliminar_producto(pid)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar:\n{e}")
            self.recargar()


class FormularioProducto(ctk.CTkToplevel):
    """Ventana modal para crear/editar un producto."""

    def __init__(self, master, producto_id, al_guardar):
        super().__init__(master)
        self.al_guardar = al_guardar
        self.producto_id = producto_id
        self.transient(master)
        self.grab_set()
        self.configure(fg_color=COLOR_FONDO)
        self.title("Editar producto" if producto_id else "Nuevo producto")
        self.geometry("520x620")
        self.resizable(False, False)

        ctk.CTkLabel(self, text="Nuevo producto" if not producto_id else "Editar producto",
                     font=FUENTE_TITULO, text_color=COLOR_TEXTO).pack(pady=(20, 15))

        self.vars = {}
        datos = prod_db.obtener_producto(producto_id) if producto_id else None

        self._campo("nombre", "Nombre del producto *", datos)
        self._campo("codigo_barras", "Código de barras (escanear o dejar vacío)", datos,
                    pista="Pase el lector aquí")
        self._campo("precio_compra", "Precio de compra (costo) *", datos, tipo="numero")
        self._campo("precio_venta", "Precio de venta *", datos, tipo="numero")
        self._campo("stock", "Existencia actual (stock) *", datos, tipo="numero")
        self._campo("stock_minimo", "Stock mínimo (avisa cuando falte) *", datos, tipo="numero")
        self._campo("categoria", "Categoría", datos, default="General")

        # unidad (menú desplegable)
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.pack(fill="x", padx=40, pady=4)
        ctk.CTkLabel(f, text="Unidad de venta", font=FUENTE_TEXTO,
                     text_color=COLOR_TEXTO).pack(anchor="w")
        self.var_unidad = ctk.StringVar(value=(datos or {}).get("unidad", "pieza"))
        ctk.CTkOptionMenu(f, variable=self.var_unidad, values=UNIDADES,
                          font=FUENTE_TEXTO, height=ALTO_BOTON).pack(fill="x")

        # botones
        bf = ctk.CTkFrame(self, fg_color="transparent")
        bf.pack(fill="x", padx=40, pady=20)
        ctk.CTkButton(bf, text="Cancelar", width=140, height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=("#9e9e9e", "#4a4a4a"),
                      command=self.destroy).pack(side="left", padx=5)
        ctk.CTkButton(bf, text="💾 Guardar", width=200, height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=COLOR_EXITO,
                      command=self.guardar).pack(side="right", padx=5)

        # foco en el primer campo
        self.vars["nombre"].focus_set()

    def _campo(self, clave, etiqueta, datos, tipo="texto", pista="", default=""):
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.pack(fill="x", padx=40, pady=4)
        ctk.CTkLabel(f, text=etiqueta, font=FUENTE_TEXTO,
                     text_color=COLOR_TEXTO).pack(anchor="w")
        val = ""
        if datos and datos.get(clave) is not None:
            val = datos[clave]
        val = val if val != "" and val is not None else default
        ent = ctk.CTkEntry(f, font=FUENTE_TEXTO, height=ALTO_BOTON)
        ent.insert(0, str(val))
        if pista:
            ent.configure(placeholder_text=pista)
        ent.pack(fill="x")
        self.vars[clave] = ent

    def guardar(self):
        try:
            d = {
                "id": self.producto_id,
                "nombre": self.vars["nombre"].get().strip(),
                "codigo_barras": self.vars["codigo_barras"].get().strip(),
                "precio_compra": float(self.vars["precio_compra"].get() or 0),
                "precio_venta": float(self.vars["precio_venta"].get() or 0),
                "stock": float(self.vars["stock"].get() or 0),
                "stock_minimo": float(self.vars["stock_minimo"].get() or 0),
                "unidad": self.var_unidad.get(),
                "categoria": self.vars["categoria"].get().strip() or "General",
            }
        except ValueError:
            messagebox.showerror("Datos inválidos",
                                 "Los precios y existencias deben ser números.")
            return
        if not d["nombre"]:
            messagebox.showwarning("Falta el nombre", "Escriba el nombre del producto.")
            return
        try:
            prod_db.guardar_producto(d)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar:\n{e}")
            return
        self.al_guardar()
        self.destroy()
