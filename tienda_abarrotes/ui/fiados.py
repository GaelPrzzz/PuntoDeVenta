"""Pantalla de Fiados (clientes que deben).

Permite ver clientes y sus saldos, registrar abonos parciales, ver el
historial de movimientos y agregar/editar clientes.
"""
import customtkinter as ctk
from tkinter import messagebox

from ui.estilo import (
    COLOR_PRIMARIO, COLOR_EXITO, COLOR_ALERTA, COLOR_FIADO, COLOR_FONDO,
    COLOR_TEXTO, FUENTE_TITULO, FUENTE_SUBTITULO, FUENTE_TEXTO, FUENTE_BOTON,
    FUENTE_BOTON_GR, ALTO_BOTON, RADIO_ESQUINAS,
)
from database import fiados as fiados_db


class FrameFiados(ctk.CTkFrame):
    def __init__(self, master, volver_callback):
        super().__init__(master, fg_color=COLOR_FONDO)
        self.volver = volver_callback
        self._construir()
        self.recargar()

    def _construir(self):
        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.pack(fill="x", padx=30, pady=(20, 10))
        ctk.CTkLabel(cab, text="📝  FIADOS", font=FUENTE_TITULO,
                     text_color=COLOR_TEXTO).pack(side="left")
        ctk.CTkButton(cab, text="← Volver", width=140, height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=("#bdbdbd", "#4a4a4a"),
                      command=self.volver).pack(side="right")

        # total adeudado
        self.lbl_total = ctk.CTkLabel(self, text="", font=FUENTE_BOTON_GR,
                                      text_color=COLOR_FIADO)
        self.lbl_total.pack(pady=(0, 5))

        # barra de búsqueda + nuevo
        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", padx=30, pady=(0, 10))
        self.entry_buscar = ctk.CTkEntry(barra, placeholder_text="Buscar cliente...",
                                         font=FUENTE_TEXTO, height=ALTO_BOTON, width=400)
        self.entry_buscar.pack(side="left", padx=(0, 10))
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.recargar())
        ctk.CTkButton(barra, text="+ Nuevo cliente", height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=COLOR_EXITO,
                      command=self.nuevo_cliente).pack(side="right")

        # lista de clientes
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=30, pady=(0, 20))

    def recargar(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        total = fiados_db.deuda_total()
        self.lbl_total.configure(text=f"Deuda total pendiente: ${total:.2f}")

        clientes = fiados_db.listar_clientes(self.entry_buscar.get().strip())
        if not clientes:
            ctk.CTkLabel(self.scroll, text="No hay clientes registrados.",
                         font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(pady=40)
            return

        for c in clientes:
            debe = c["saldo_actual"] > 0
            color_saldo = COLOR_ALERTA if debe else COLOR_EXITO
            fila = ctk.CTkFrame(self.scroll, fg_color="white", corner_radius=10,
                                border_width=1, border_color="#e2e8f0")
            fila.pack(fill="x", pady=4)

            info = ctk.CTkFrame(fila, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=12, pady=10)
            ctk.CTkLabel(info, text=c["nombre"], font=FUENTE_SUBTITULO,
                         text_color=COLOR_TEXTO, anchor="w").pack(anchor="w")
            tel = f"📞 {c['telefono']}" if c["telefono"] else ""
            saldo_txt = f"Debe: ${c['saldo_actual']:.2f}" if debe else "Sin deuda"
            ctk.CTkLabel(info, text=f"{tel}   ·   {saldo_txt}",
                         font=FUENTE_TEXTO, text_color=color_saldo, anchor="w").pack(anchor="w")

            # acciones
            accs = ctk.CTkFrame(fila, fg_color="transparent")
            accs.pack(side="right", padx=10)
            if debe:
                ctk.CTkButton(accs, text="💰 Recibir abono", height=ALTO_BOTON,
                              font=FUENTE_BOTON, fg_color=COLOR_EXITO,
                              command=lambda cid=c["id"]: self.abonar(cid)).pack(pady=2)
            ctk.CTkButton(accs, text="📜 Historial", height=ALTO_BOTON,
                          font=FUENTE_BOTON, fg_color=COLOR_PRIMARIO,
                          command=lambda cid=c["id"], nom=c["nombre"]: self.historial(cid, nom)).pack(pady=2)

    def nuevo_cliente(self):
        win = ctk.CTkInputDialog(text="Nombre del nuevo cliente:", title="Nuevo cliente")
        nombre = win.get_input()
        if nombre and nombre.strip():
            fiados_db.crear_cliente(nombre.strip())
            self.recargar()

    def abonar(self, cliente_id):
        c = fiados_db.obtener_cliente(cliente_id)
        if not c:
            return
        win = ctk.CTkInputDialog(
            text=f"{c['nombre']} debe ${c['saldo_actual']:.2f}\n¿Cuánto paga ahora?",
            title="Recibir abono")
        resp = win.get_input()
        if not resp:
            return
        try:
            monto = float(resp.replace(",", "."))
        except ValueError:
            messagebox.showwarning("Monto", "Escriba una cantidad válida.")
            return
        if monto <= 0:
            return
        if monto > c["saldo_actual"] and not messagebox.askyesno(
            "Aviso", "El abono es mayor que la deuda. ¿Registrar de todos modos?"):
            return
        try:
            fiados_db.registrar_abono(cliente_id, monto)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        messagebox.showinfo("Abono registrado ✅", f"{c['nombre']} pagó ${monto:.2f}")
        self.recargar()

    def historial(self, cliente_id, nombre):
        VentanaHistorial(self, cliente_id, nombre)


class VentanaHistorial(ctk.CTkToplevel):
    def __init__(self, master, cliente_id, nombre):
        super().__init__(master)
        self.transient(master)
        self.grab_set()
        self.configure(fg_color=COLOR_FONDO)
        self.title(f"Historial de {nombre}")
        self.geometry("560x560")

        ctk.CTkLabel(self, text=f"Historial de {nombre}", font=FUENTE_TITULO,
                     text_color=COLOR_TEXTO).pack(pady=(20, 10))

        box = ctk.CTkScrollableFrame(self, fg_color="transparent")
        box.pack(fill="both", expand=True, padx=20, pady=10)

        movs = fiados_db.movimientos_cliente(cliente_id)
        if not movs:
            ctk.CTkLabel(box, text="Sin movimientos.", font=FUENTE_TEXTO,
                         text_color=COLOR_TEXTO).pack(pady=30)
            return
        for m in movs:
            es_cargo = m["tipo"] == "cargo"
            texto = ("➕ Debió" if es_cargo else "➖ Pagó") + \
                    f"  ${m['monto']:.2f}\n{m['fecha']}   {m['descripcion']}"
            ctk.CTkLabel(box, text=texto, justify="left", font=FUENTE_TEXTO,
                         text_color=COLOR_ALERTA if es_cargo else COLOR_EXITO,
                         anchor="w").pack(fill="x", pady=3, padx=5)
