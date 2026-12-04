import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

from app import estado
from app.estado import CATALOGO
from app.theme import f
from app.utils import tarjeta, poner_imagen


def open_win_form(parent, app):
    """Pantalla para agregar un producto al catálogo, con vista previa en vivo."""
    frm = ttk.Frame(parent, padding=24)
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="Adjuntar producto", style="Titulo.TLabel").pack(anchor="w")
    ttk.Label(frm, text="Complete los datos del producto; se agregará a la categoría elegida.",
              style="Sub.TLabel").pack(anchor="w", pady=(2, 14))

    cuerpo = ttk.Frame(frm)
    cuerpo.pack(fill="both", expand=True)
    cuerpo.columnconfigure(0, weight=1, uniform="c")
    cuerpo.columnconfigure(1, weight=1, uniform="c")
    izq = ttk.Frame(cuerpo)
    izq.grid(row=0, column=0, sticky="nsew", padx=(0, 30))
    der = ttk.Frame(cuerpo)
    der.grid(row=0, column=1, sticky="nsew")

    v_nombre = tk.StringVar()
    v_cat = tk.StringVar(value=list(CATALOGO)[0])
    v_cant = tk.StringVar()
    v_unidad = tk.StringVar(value="m")
    v_precio = tk.StringVar()
    v_desc = tk.StringVar()
    ruta = {"valor": ""}

    def etiqueta(texto):
        ttk.Label(izq, text=texto, style="Campo.TLabel").pack(anchor="w", pady=(10, 3))

    # ---------- Campos ----------
    etiqueta("Nombre del producto:")
    ttk.Entry(izq, textvariable=v_nombre).pack(fill="x")

    etiqueta("Categoría:")
    ttk.Combobox(izq, textvariable=v_cat, values=list(CATALOGO),
                 state="readonly").pack(fill="x")

    etiqueta("Imagen:")
    fila_img = ttk.Frame(izq)
    fila_img.pack(fill="x")
    lbl_archivo = ttk.Label(fila_img, text="Ningún archivo seleccionado", style="Sub.TLabel")

    def elegir_imagen():
        r = filedialog.askopenfilename(
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.gif *.bmp *.webp")])
        if r:
            ruta["valor"] = r
            lbl_archivo.config(text=Path(r).name)
            actualizar()

    ttk.Button(fila_img, text="Adjuntar...", command=elegir_imagen).pack(side="left")
    lbl_archivo.pack(side="left", padx=(12, 0))

    etiqueta("Cantidad y unidad:")
    fila_u = ttk.Frame(izq)
    fila_u.pack(fill="x")
    ttk.Entry(fila_u, textvariable=v_cant).pack(side="left", fill="x", expand=True)
    ttk.Combobox(fila_u, textvariable=v_unidad, values=["m", "kg", "pzas"],
                 state="readonly", width=8).pack(side="left", padx=(8, 0))

    etiqueta("Precio por producto (MXN):")
    ttk.Entry(izq, textvariable=v_precio).pack(fill="x")

    etiqueta("Descripción:")
    ttk.Entry(izq, textvariable=v_desc).pack(fill="x")

    # ---------- Vista previa ----------
    ttk.Label(der, text="Vista previa:", style="Campo.TLabel").pack(anchor="w", pady=(10, 8))
    prev = tarjeta(der, "Nombre del producto", "Descripción\n# unidades  |  $0.00 MXN\nCon IVA: $0.00", alto=112)
    prev.frame.pack(fill="x")

    def actualizar(*_):
        nombre = v_nombre.get().strip() or "Nombre del producto"
        desc = v_desc.get().strip() or "Descripción"
        if len(desc) > 60:
            desc = desc[:57] + "..."
        cant = v_cant.get().strip() or "#"
        precio = v_precio.get().strip() or "0.00"
        prev.titulo.config(text=nombre)
        try:
            base = float(precio.replace(",", ".").replace("$", ""))
        except ValueError:
            base = 0.0
        con_iva = base * (1 + estado.IVA_TASA)
        prev.detalle.config(
            text=f"{desc}\n{cant} {v_unidad.get()}  |  ${base:,.2f} MXN\n"
                 f"Con IVA: ${con_iva:,.2f}  (el envío se calcula en el carrito)")
        poner_imagen(prev.img, ruta["valor"], prev.tam)

    for v in (v_nombre, v_cant, v_unidad, v_precio, v_desc):
        v.trace_add("write", actualizar)

    # ---------- Botones ----------
    def limpiar():
        for v in (v_nombre, v_cant, v_precio, v_desc):
            v.set("")
        ruta["valor"] = ""
        lbl_archivo.config(text="Ningún archivo seleccionado")
        actualizar()

    def enviar():
        nombre = v_nombre.get().strip()
        desc = v_desc.get().strip()
        if not nombre:
            messagebox.showwarning("Datos incompletos", "Ingrese el nombre del producto.")
            return
        try:
            cant = float(v_cant.get().replace(",", "."))
            if cant <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Dato no válido", "La cantidad debe ser un número mayor a 0.")
            return
        try:
            precio = float(v_precio.get().replace(",", ".").replace("$", ""))
            if precio < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Dato no válido", "El precio debe ser un número válido.")
            return
        if not desc:
            messagebox.showwarning("Datos incompletos", "Ingrese una descripción.")
            return

        CATALOGO[v_cat.get()].insert(0, {
            "nombre": nombre, "desc": desc, "unidades": f"{cant:g} {v_unidad.get()}",
            "precio": precio, "ruta": ruta["valor"],
        })
        messagebox.showinfo("Producto agregado",
                            f"«{nombre}» se agregó a la categoría {v_cat.get()}.")
        app.aviso(f"Producto «{nombre}» publicado en el catálogo.")
        limpiar()

    fila_b = ttk.Frame(izq)
    fila_b.pack(fill="x", pady=(22, 0))
    ttk.Button(fila_b, text="ENVIAR", style="Primary.TButton", width=20,
               command=enviar).pack(side="left")
    ttk.Button(fila_b, text="Limpiar", command=limpiar).pack(side="left", padx=10)

    actualizar()