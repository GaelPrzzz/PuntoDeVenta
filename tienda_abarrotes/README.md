# 🛍️ Tienda — Punto de Venta

Aplicación de escritorio (Windows) para llevar el inventario, ventas y
fiados de una tienda de abarrotes. Diseñada para ser **simple y amigable**
para una persona adulta: tipografía grande, botones enormes, pocos pasos.

---

## ▶️ Cómo abrir la tienda (para tu suegra)

**Doble clic** en el archivo **`ABRIR_TIENDA.bat`** (en la carpeta
`tienda_abarrotes`). Eso es todo.

> Recomendación: crea un acceso directo de `ABRIR_TIENDA.bat` en el
> Escritorio y ponle de nombre **"TIENDA"**. Así ella lo ve grande.

---

## 🧑‍💻 Para el desarrollador (tú)

### Requisitos
- Python 3.11 o superior (probado con 3.14)
- Windows 10/11

### Instalar dependencias (sólo la primera vez)
```bash
cd "C:/Users/tecno/Desktop/Punto de venta/tienda_abarrotes"
python -m pip install -r requirements.txt
```

### Ejecutar
```bash
python main.py
```

### Estructura
```
tienda_abarrotes/
├── main.py                  # Arranque de la app
├── ABRIR_TIENDA.bat         # Doble clic para abrir (para tu suegra)
├── requirements.txt
├── database/                # Capa de datos (SQLite)
│   ├── db.py                #   Conexión SQLite
│   ├── models.py            #   Creación de tablas
│   ├── productos.py         #   Operaciones de inventario
│   ├── ventas.py            #   Operaciones de ventas
│   └── fiados.py            #   Clientes + abonos parciales
├── ui/                      # Interfaz (CustomTkinter)
│   ├── estilo.py            #   Colores, fuentes grandes, tamaños
│   ├── menu_principal.py    #   4 botones gigantes
│   ├── inventario.py        #   CRUD de productos + lector de código
│   ├── venta.py             #   Punto de venta (escanear + ticket)
│   ├── fiados.py            #   Clientes, saldos, abonos
│   └── reportes.py          #   Resumen del día + stock bajo
├── hardware/                # (Fase 3) lector y báscula
├── utils/
│   └── backup.py            # Backup automático diario
└── data/
    ├── tienda.db            # ← La base de datos (¡NO borrar!)
    └── backups/             # Respaldo automático local
```

---

## 🧹 Funciones del MVP (listas)

- ✅ **Menú principal** con 4 botones grandes: Vender, Inventario, Fiados, Reporte
- ✅ **Inventario**: agregar, editar y eliminar productos. Captura por código
  de barras (cualquier lector USB). Stock mínimo por producto.
- ✅ **Ventas**: escanear o buscar producto → cantidad → calcula total →
  cobra en efectivo o anota a fiado. Descuenta stock automáticamente.
- ✅ **Fiados**: clientes con saldo, historial de movimientos y **pagos parciales**.
- ✅ **Reporte del día**: ventas de hoy, fiado pendiente y productos a reponer.
- ✅ **Alerta de stock bajo** al abrir la app.
- ✅ **Backup automático** cada vez que abre la app (copia local con fecha).
- ✅ **Historial de precios**: cada vez que cambias un precio queda registrado.

## 🚀 Funciones de la Fase 2 (listas)

- ✅ **Reportes avanzados** (con pestañas):
  - **Hoy**: ventas del día + semana + fiado pendiente + stock bajo
  - **Más vendidos**: ranking de productos por cantidad en 30 días
  - **Mayor ganancia**: ranking por ganancia (precio_venta − precio_compra)
  - **Precios**: historial de subidas/bajadas con diferencia en color
- ✅ **Etiquetas con QR** (en Inventario → 🏷️ Etiquetas):
  - Selecciona productos y genera una **hoja imprimible** (PDF + PNG)
  - Cada etiqueta trae nombre, precio y un **código QR propio**
  - Al escanear la etiqueta en la venta, abre el producto automáticamente
  - Ideal para productos sin código de fábrica: frutas, quesos, granel

## 🔜 Fase 3 (pendiente)
- Integración con báscula (USB/RS232 o captura manual)
- Notificaciones de Windows para stock bajo

---

## 🛒 Hardware recomendado

| Qué | Opción | Precio aprox. |
|---|---|---|
| Computadora | Cualquier laptop Windows 10/11 | — |
| Lector de código de barras | USB tipo "HID" (se comporta como teclado) | $10-15 USD |
| Báscula | Por definir (Fase 3) | $15-150 USD |

> El lector de código de barras **no requiere driver ni programación**:
> lo conectas, enfocas el campo de texto y el lector "escribe" el código.

---

## 🔒 Copia de seguridad en la nube (recomendado)

Por defecto, la app hace un backup local cada vez que se abre. Para tener
los datos a salvo en la nube (recomendado):

1. Instala **Google Drive** o **OneDrive** en la laptop de tu suegra.
2. Abre el archivo `utils/backup.py` y en la línea `RUTA_NUBE = ""`
   pon la ruta de la carpeta de la nube, por ejemplo:
   ```python
   RUTA_NUBE = r"C:\Users\tecno\Google Drive\Tienda"
   ```
3. Listo. Cada vez que ella abra la app, el respaldo también se copiará a la nube.

---

## 🖥️ Acceso remoto (para ti, sin estar en la tienda)

1. Instala **AnyDesk** o **Chrome Remote Desktop** en la laptop de tu suegra.
2. Configúralo para acceso no atendido.
3. Desde tu celular o tu PC, te conectas y operas la app como si estuvieras ahí.
4. *(Opcional)* Para inspeccionar la BD directamente: abre `data/tienda.db`
   con **DB Browser for SQLite** (gratis) en la propia laptop.

---

## 💾 Dónde están los datos

Todos los datos viven en **`data/tienda.db`** (un solo archivo).
- Para hacer un respaldo manual: copia ese archivo.
- Para mover la app a otra PC: copia toda la carpeta `tienda_abarrotes`.
- **¡No borres `data/tienda.db`!** Ahí están todos los productos, ventas y fiados.
