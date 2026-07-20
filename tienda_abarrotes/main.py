"""Punto de entrada de la aplicación.

Crea las tablas si es primer uso, hace un backup automático y arranca
la interfaz con el menú principal.
"""
import sys
from pathlib import Path

# Permite ejecutar `python main.py` desde cualquier carpeta
sys.path.insert(0, str(Path(__file__).resolve().parent))

import customtkinter as ctk

from database.models import crear_tablas
from database import productos as prod_db
from utils.backup import hacer_backup
from ui.estilo import (
    COLOR_FONDO, COLOR_ALERTA, COLOR_TEXTO, FUENTE_TITULO, FUENTE_BOTON,
    FUENTE_SUBTITULO,
)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Tienda — Punto de venta")
        self.geometry("1024x680")
        self.minsize(900, 600)
        self.configure(fg_color=COLOR_FONDO)

        # contenedor de pantallas
        self.contenedor = ctk.CTkFrame(self, fg_color=COLOR_FONDO)
        self.contenedor.pack(fill="both", expand=True)
        self.pantalla_actual = None
        self.navegar("menu")

    def navegar(self, nombre):
        # destruir pantalla anterior
        if self.pantalla_actual:
            self.pantalla_actual.destroy()

        if nombre == "menu":
            from ui.menu_principal import FrameMenu
            self.pantalla_actual = FrameMenu(self.contenedor, self.navegar)
            self.pantalla_actual.pack(fill="both", expand=True)
            self.pantalla_actual.refrescar()
        elif nombre == "venta":
            from ui.venta import FrameVenta
            self.pantalla_actual = FrameVenta(self.contenedor, self.volver_menu)
            self.pantalla_actual.pack(fill="both", expand=True)
        elif nombre == "inventario":
            from ui.inventario import FrameInventario
            self.pantalla_actual = FrameInventario(self.contenedor, self.volver_menu)
            self.pantalla_actual.pack(fill="both", expand=True)
        elif nombre == "fiados":
            from ui.fiados import FrameFiados
            self.pantalla_actual = FrameFiados(self.contenedor, self.volver_menu)
            self.pantalla_actual.pack(fill="both", expand=True)
        elif nombre == "reportes":
            from ui.reportes import FrameReportes
            self.pantalla_actual = FrameReportes(self.contenedor, self.volver_menu)
            self.pantalla_actual.pack(fill="both", expand=True)

    def volver_menu(self):
        self.navegar("menu")


def alerta_stock_bajo_al_inicio(root):
    """Si hay productos con stock bajo al abrir, avisa con un mensaje."""
    bajos = prod_db.productos_stock_bajo()
    if not bajos:
        return
    lista = "\n".join(f"• {p['nombre']} (quedan {p['stock']:g} {p['unidad']})"
                      for p in bajos[:15])
    if len(bajos) > 15:
        lista += f"\n... y {len(bajos) - 15} más."
    win = ctk.CTkToplevel(root)
    win.title("⚠️ Productos que faltan")
    win.geometry("460x520")
    win.configure(fg_color=COLOR_FONDO)
    ctk.CTkLabel(win, text="⚠️  Faltan productos", font=FUENTE_TITULO,
                 text_color=COLOR_ALERTA).pack(pady=(20, 10))
    ctk.CTkLabel(win, text="Revise si hay que pedirlos:", font=FUENTE_SUBTITULO,
                 text_color=COLOR_TEXTO).pack(pady=(0, 10))
    box = ctk.CTkScrollableFrame(win, fg_color="white", corner_radius=10)
    box.pack(fill="both", expand=True, padx=20, pady=(0, 10))
    ctk.CTkLabel(box, text=lista, justify="left", font=("Segoe UI", 18),
                 text_color=COLOR_TEXTO).pack(anchor="w", padx=10, pady=10)
    ctk.CTkButton(win, text="Entendido", width=200, height=52, font=FUENTE_BOTON,
                  fg_color=COLOR_ALERTA, command=win.destroy).pack(pady=15)


def main():
    # 1) crear BD / tablas
    crear_tablas()
    # 2) backup automático al iniciar
    try:
        hacer_backup()
    except Exception as e:
        print(f"[aviso] backup falló: {e}")
    # 3) arrancar la app
    app = App()
    app.after(300, lambda: alerta_stock_bajo_al_inicio(app))
    app.mainloop()


if __name__ == "__main__":
    main()
