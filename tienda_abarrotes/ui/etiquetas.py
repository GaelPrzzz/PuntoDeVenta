"""Ventana de generación de etiquetas QR.

Permite escoger productos (o todos), generar una hoja de etiquetas e
imprimirla. Pensado para productos sin código de barras de fábrica:
frutas, quesos, productos a granel, etc.
"""
import customtkinter as ctk
from tkinter import messagebox

from ui.estilo import (
    COLOR_PRIMARIO, COLOR_EXITO, COLOR_FONDO, COLOR_TEXTO,
    FUENTE_TITULO, FUENTE_SUBTITULO, FUENTE_TEXTO, FUENTE_BOTON,
    ALTO_BOTON,
)
from database import productos as prod_db
from utils import codigos as codigos_util


class VentanaEtiquetas(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.transient(master)
        self.grab_set()
        self.configure(fg_color=COLOR_FONDO)
        self.title("Etiquetas con QR")
        self.geometry("780x640")

        ctk.CTkLabel(self, text="🏷️  Generar etiquetas con QR",
                     font=FUENTE_TITULO, text_color=COLOR_TEXTO).pack(pady=(20, 5))
        ctk.CTkLabel(self, text="Marque los productos para crear etiquetas con su código QR.\n"
                                "Luego podrá imprimir las etiquetas y pegarlas en los productos.",
                     font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(pady=(0, 15))

        # barra de acciones
        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", padx=30)
        self.entry = ctk.CTkEntry(barra, placeholder_text="Buscar producto...",
                                  font=FUENTE_TEXTO, height=ALTO_BOTON)
        self.entry.pack(fill="x", side="left", expand=True, padx=(0, 10))
        self.entry.bind("<KeyRelease>", lambda e: self.recargar())
        ctk.CTkButton(barra, text="Marcar todos", height=ALTO_BOTON, font=FUENTE_BOTON,
                      fg_color=COLOR_PRIMARIO, command=self.marcar_todos).pack(side="right", padx=4)
        ctk.CTkButton(barra, text="Desmarcar", height=ALTO_BOTON, font=FUENTE_BOTON,
                      fg_color=("#9e9e9e", "#4a4a4a"), command=self.desmarcar_todos).pack(side="right", padx=4)

        # lista de productos con checkbox
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent", label_text="")
        self.scroll.pack(fill="both", expand=True, padx=30, pady=10)
        self.checks = {}  # id -> BooleanVar

        # botón generar
        ctk.CTkButton(self, text="🖨️ Generar e imprimir etiquetas", height=ALTO_BOTON + 12,
                      font=FUENTE_BOTON, fg_color=COLOR_EXITO,
                      command=self.generar).pack(fill="x", padx=30, pady=(0, 20))

        self.recargar()

    def recargar(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        self.checks.clear()
        lista = prod_db.listar_productos(self.entry.get().strip())
        if not lista:
            ctk.CTkLabel(self.scroll, text="No hay productos.",
                         font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(pady=20)
            return
        for p in lista:
            var = ctk.BooleanVar(value=False)
            self.checks[p["id"]] = var
            fila = ctk.CTkFrame(self.scroll, fg_color="white", corner_radius=8,
                                border_width=1, border_color="#e2e8f0")
            fila.pack(fill="x", pady=2)
            ctk.CTkCheckBox(fila, text="", variable=var, width=40,
                            checkbox_width=28, checkbox_height=28).pack(side="left", padx=8, pady=10)
            ctk.CTkLabel(fila, text=f"{p['nombre']}   —   ${p['precio_venta']:.2f}",
                         font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(
                side="left", padx=4, pady=10)

    def marcar_todos(self):
        for v in self.checks.values():
            v.set(True)

    def desmarcar_todos(self):
        for v in self.checks.values():
            v.set(False)

    def generar(self):
        seleccion = [prod_db.obtener_producto(pid)
                     for pid, v in self.checks.items() if v.get()]
        seleccion = [p for p in seleccion if p]
        if not seleccion:
            messagebox.showinfo("Aviso", "Marque al menos un producto.")
            return
        try:
            # genera PDF + PNG
            pdf = codigos_util.guardar_hoja_pdf(seleccion)
            codigos_util.guardar_hoja_png(seleccion)
            messagebox.showinfo(
                "Etiquetas listas ✅",
                f"Se generaron {len(seleccion)} etiqueta(s).\n\n"
                f"Se abrirá el archivo para que lo imprima.\n\n"
                f"Guardado en:\n{pdf.parent}",
            )
            codigos_util.abrir_para_imprimir(pdf)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron generar las etiquetas:\n{e}")
