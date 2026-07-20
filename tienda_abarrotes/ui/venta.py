"""Pantalla de Venta (Punto de venta).

Fljo para tu suegra:
  1. Escanea o busca el producto.
  2. Escribe la cantidad.
  3. Se agrega a la lista (carrito).
  4. Al terminar: Cobra en efectivo o Anota a fiado.
"""
import customtkinter as ctk
from tkinter import messagebox

from ui.estilo import (
    COLOR_PRIMARIO, COLOR_EXITO, COLOR_ALERTA, COLOR_FIADO, COLOR_FONDO,
    COLOR_TEXTO, FUENTE_TITULO, FUENTE_SUBTITULO, FUENTE_TEXTO, FUENTE_BOTON,
    FUENTE_BOTON_GR, ALTO_BOTON, RADIO_ESQUINAS,
)
from database import productos as prod_db
from database import ventas as ventas_db
from database import fiados as fiados_db
from utils import codigos as codigos_util


class FrameVenta(ctk.CTkFrame):
    def __init__(self, master, volver_callback):
        super().__init__(master, fg_color=COLOR_FONDO)
        self.volver = volver_callback
        self.carrito = []   # lista de dicts: producto_id, nombre, precio, cantidad, subtotal
        self._construir()

    def _construir(self):
        # encabezado
        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.pack(fill="x", padx=30, pady=(20, 10))
        ctk.CTkLabel(cab, text="🛒  REGISTRAR VENTA", font=FUENTE_TITULO,
                     text_color=COLOR_TEXTO).pack(side="left")
        ctk.CTkButton(cab, text="← Volver", width=140, height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=("#bdbdbd", "#4a4a4a"),
                      command=self.volver).pack(side="right")

        # panel izquierdo: captura
        izq = ctk.CTkFrame(self, fg_color="white", corner_radius=12)
        izq.pack(side="left", fill="both", expand=True, padx=(30, 10), pady=(0, 20))
        ctk.CTkLabel(izq, text="Escanee o busque el producto:", font=FUENTE_SUBTITULO,
                     text_color=COLOR_TEXTO).pack(anchor="w", padx=20, pady=(15, 5))
        self.entry_buscar = ctk.CTkEntry(izq, placeholder_text="Código o nombre...",
                                         font=FUENTE_TEXTO, height=ALTO_BOTON + 10)
        self.entry_buscar.pack(fill="x", padx=20, pady=(0, 10))
        self.entry_buscar.focus_set()
        self.entry_buscar.bind("<Return>", self.al_escanear)

        # resultados de búsqueda
        self.box_resultados = ctk.CTkScrollableFrame(izq, fg_color="transparent",
                                                     height=180)
        self.box_resultados.pack(fill="x", padx=10, pady=(0, 10))

        # cantidad
        cant_f = ctk.CTkFrame(izq, fg_color="transparent")
        cant_f.pack(fill="x", padx=20, pady=(0, 5))
        ctk.CTkLabel(cant_f, text="Cantidad:", font=FUENTE_TEXTO,
                     text_color=COLOR_TEXTO).pack(side="left", padx=(0, 10))
        self.entry_cant = ctk.CTkEntry(cant_f, font=FUENTE_TEXTO, width=110,
                                       height=ALTO_BOTON)
        self.entry_cant.insert(0, "1")
        self.entry_cant.pack(side="left")
        ctk.CTkButton(cant_f, text="+ Agregar al ticket", height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=COLOR_PRIMARIO,
                      command=self.agregar_al_carrito).pack(side="left", padx=10)

        # producto en foco
        self.producto_actual = None
        self.lbl_sel = ctk.CTkLabel(izq, text="", font=FUENTE_TEXTO,
                                    text_color=COLOR_TEXTO, anchor="w")
        self.lbl_sel.pack(fill="x", padx=20)

        # ---- panel derecho: carrito ----
        der = ctk.CTkFrame(self, fg_color="white", corner_radius=12, width=460)
        der.pack(side="right", fill="both", padx=(10, 30), pady=(0, 20))
        ctk.CTkLabel(der, text="Ticket de venta", font=FUENTE_SUBTITULO,
                     text_color=COLOR_TEXTO).pack(anchor="w", padx=20, pady=(15, 5))

        self.box_ticket = ctk.CTkScrollableFrame(der, fg_color="transparent")
        self.box_ticket.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.lbl_total = ctk.CTkLabel(der, text="Total: $0.00", font=FUENTE_BOTON_GR,
                                      text_color=COLOR_EXITO)
        self.lbl_total.pack(pady=(5, 10))

        bf = ctk.CTkFrame(der, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=(0, 20))
        ctk.CTkButton(bf, text="💵 Cobrar en efectivo", height=ALTO_BOTON + 10,
                      font=FUENTE_BOTON, fg_color=COLOR_EXITO,
                      command=lambda: self.cobrar("efectivo")).pack(fill="x", pady=4)
        ctk.CTkButton(bf, text="📝 Anotar a fiado", height=ALTO_BOTON + 10,
                      font=FUENTE_BOTON, fg_color=COLOR_FIADO,
                      command=lambda: self.cobrar("fiado")).pack(fill="x", pady=4)
        ctk.CTkButton(bf, text="🗑 Vaciar ticket", height=ALTO_BOTON,
                      font=FUENTE_BOTON, fg_color=COLOR_ALERTA,
                      command=self.vaciar).pack(fill="x", pady=4)

        self._render_ticket()

    # ----------------------------------------------------------- búsqueda
    def al_escanear(self, _event=None):
        texto = self.entry_buscar.get().strip()
        if not texto:
            return
        # 0) ¿es un QR nuestro (etiqueta generada por la app)?
        pid_qr = codigos_util.reconocer_qr_escaneado(texto)
        if pid_qr is not None:
            p = prod_db.obtener_producto(pid_qr)
            if p:
                self.seleccionar_producto(p)
                self.entry_buscar.delete(0, "end")
                return
        # 1) ¿código de barras exacto?
        p = prod_db.buscar_por_codigo(texto)
        if p:
            self.seleccionar_producto(p)
            self.entry_buscar.delete(0, "end")
            return
        # 2) búsqueda por texto
        self._buscar_texto(texto)

    def _buscar_texto(self, texto):
        for w in self.box_resultados.winfo_children():
            w.destroy()
        res = prod_db.listar_productos(texto)
        if not res:
            ctk.CTkLabel(self.box_resultados, text="Sin resultados.",
                         font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(pady=10)
            return
        for p in res:
            fila = ctk.CTkFrame(self.box_resultados, fg_color="#f7fafc",
                                corner_radius=8, border_width=1, border_color="#e2e8f0")
            fila.pack(fill="x", pady=3)
            ctk.CTkLabel(fila, text=f"{p['nombre']}  —  ${p['precio_venta']:.2f}  "
                                     f"(stock {p['stock']:g} {p['unidad']})",
                         font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(
                side="left", padx=10, pady=8)
            ctk.CTkButton(fila, text="Elegir", width=90, height=38,
                          font=FUENTE_TEXTO, fg_color=COLOR_PRIMARIO,
                          command=lambda pp=p: self.seleccionar_producto(pp)).pack(
                side="right", padx=8, pady=6)

    def seleccionar_producto(self, p):
        self.producto_actual = p
        self.lbl_sel.configure(
            text=f"➡️ {p['nombre']}   ${p['precio_venta']:.2f} / {p['unidad']}"
                 + ("   ⚠ Bajo stock" if p["stock"] <= p["stock_minimo"] else "")
        )
        # limpiar resultados para que no estorben
        for w in self.box_resultados.winfo_children():
            w.destroy()
        self.entry_cant.focus_set()
        self.entry_cant.select_range(0, "end")

    # ----------------------------------------------------------- carrito
    def agregar_al_carrito(self):
        if not self.producto_actual:
            messagebox.showinfo("Aviso", "Primero escoja un producto.")
            return
        try:
            cant = float(self.entry_cant.get().replace(",", "."))
        except ValueError:
            messagebox.showwarning("Cantidad", "La cantidad debe ser un número.")
            return
        if cant <= 0:
            return
        p = self.producto_actual
        if cant > p["stock"]:
            if not messagebox.askyesno("Stock insuficiente",
                                       f"Sólo hay {p['stock']:g} {p['unidad']} de "
                                       f"{p['nombre']}.\n¿Agregar de todas formas?"):
                return
        subtotal = round(cant * p["precio_venta"], 2)
        # si ya estaba en el carrito, sumar
        for item in self.carrito:
            if item["producto_id"] == p["id"]:
                item["cantidad"] += cant
                item["subtotal"] = round(item["cantidad"] * item["precio"], 2)
                break
        else:
            self.carrito.append({
                "producto_id": p["id"], "nombre": p["nombre"],
                "precio": p["precio_venta"], "cantidad": cant, "subtotal": subtotal,
            })
        self.entry_buscar.delete(0, "end")
        self.entry_cant.delete(0, "end")
        self.entry_cant.insert(0, "1")
        self.producto_actual = None
        self.lbl_sel.configure(text="")
        self.entry_buscar.focus_set()
        self._render_ticket()

    def _render_ticket(self):
        for w in self.box_ticket.winfo_children():
            w.destroy()
        if not self.carrito:
            ctk.CTkLabel(self.box_ticket, text="Ticket vacío.\nEscanee un producto para empezar.",
                         font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(pady=30)
            self.lbl_total.configure(text="Total: $0.00")
            return
        for idx, item in enumerate(self.carrito):
            f = ctk.CTkFrame(self.box_ticket, fg_color="#f7fafc", corner_radius=8,
                             border_width=1, border_color="#e2e8f0")
            f.pack(fill="x", pady=3)
            ctk.CTkLabel(f, text=f"{item['cantidad']:g} x {item['nombre']}\n"
                                 f"${item['precio']:.2f}  =  ${item['subtotal']:.2f}",
                         justify="left", font=FUENTE_TEXTO,
                         text_color=COLOR_TEXTO).pack(side="left", padx=10, pady=8)
            ctk.CTkButton(f, text="✖", width=42, height=38, font=FUENTE_TEXTO,
                          fg_color=COLOR_ALERTA,
                          command=lambda i=idx: self.quitar(i)).pack(side="right", padx=8, pady=6)
        total = round(sum(i["subtotal"] for i in self.carrito), 2)
        self.lbl_total.configure(text=f"Total: ${total:.2f}")

    def quitar(self, idx):
        self.carrito.pop(idx)
        self._render_ticket()

    def vaciar(self):
        if self.carrito and messagebox.askyesno("Vaciar", "¿Quitar todos los productos del ticket?"):
            self.carrito.clear()
            self._render_ticket()

    # ----------------------------------------------------------- cobro
    def cobrar(self, tipo_pago):
        if not self.carrito:
            messagebox.showinfo("Aviso", "No hay productos en el ticket.")
            return
        cliente_id = None
        if tipo_pago == "fiado":
            selector = SelectorClienteFiado(self)
            self.wait_window(selector)
            cliente_id = selector.cliente_id
            if not cliente_id:
                return  # canceló
        total = round(sum(i["subtotal"] for i in self.carrito), 2)
        items = [{"producto_id": i["producto_id"], "cantidad": i["cantidad"],
                  "precio_unitario": i["precio"]} for i in self.carrito]
        try:
            ventas_db.registrar_venta(items, tipo_pago=tipo_pago, cliente_id=cliente_id)
        except Exception as e:
            messagebox.showerror("Error", f"No se registró la venta:\n{e}")
            return
        messagebox.showinfo(
            "Venta registrada ✅",
            f"Total: ${total:.2f}\n" +
            ("Pagado en efectivo." if tipo_pago == "efectivo" else "Anotado a fiado."),
        )
        self.vaciar()


class SelectorClienteFiado(ctk.CTkToplevel):
    """Ventana para escoger (o crear rápido) un cliente al fiar."""
    def __init__(self, master):
        super().__init__(master)
        self.transient(master)
        self.grab_set()
        self.configure(fg_color=COLOR_FONDO)
        self.title("¿A quién se le anota?")
        self.geometry("460x520")
        self.cliente_id = None

        ctk.CTkLabel(self, text="Seleccionar cliente", font=FUENTE_TITULO,
                     text_color=COLOR_TEXTO).pack(pady=(20, 10))

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", padx=20)
        self.entry = ctk.CTkEntry(barra, placeholder_text="Buscar cliente...",
                                  font=FUENTE_TEXTO, height=ALTO_BOTON)
        self.entry.pack(fill="x", side="left", expand=True, padx=(0, 8))
        self.entry.bind("<KeyRelease>", lambda e: self.recargar())
        ctk.CTkButton(barra, text="+ Nuevo", height=ALTO_BOTON, font=FUENTE_BOTON,
                      fg_color=COLOR_EXITO, command=self.nuevo).pack(side="right")

        self.box = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.box.pack(fill="both", expand=True, padx=20, pady=10)
        self.recargar()

    def recargar(self):
        for w in self.box.winfo_children():
            w.destroy()
        for c in fiados_db.listar_clientes(self.entry.get().strip()):
            f = ctk.CTkFrame(self.box, fg_color="white", corner_radius=8,
                             border_width=1, border_color="#e2e8f0")
            f.pack(fill="x", pady=3)
            saldo_txt = f"Debe: ${c['saldo_actual']:.2f}" if c["saldo_actual"] > 0 else "Sin deuda"
            ctk.CTkLabel(f, text=f"{c['nombre']}\n{saldo_txt}", justify="left",
                         font=FUENTE_TEXTO, text_color=COLOR_TEXTO).pack(
                side="left", padx=12, pady=8)
            ctk.CTkButton(f, text="Elegir", width=100, height=40, font=FUENTE_TEXTO,
                          fg_color=COLOR_PRIMARIO,
                          command=lambda cid=c["id"]: self.elegir(cid)).pack(
                side="right", padx=10, pady=6)

    def nuevo(self):
        nombre = ctk.CTkInputDialog(
            text="Nombre del nuevo cliente:", title="Nuevo cliente").get_input()
        if nombre and nombre.strip():
            cid = fiados_db.crear_cliente(nombre.strip())
            self.elegir(cid)

    def elegir(self, cid):
        self.cliente_id = cid
        self.destroy()
