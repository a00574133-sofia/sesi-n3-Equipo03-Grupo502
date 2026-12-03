import tkinter as tk
from tkinter import ttk, messagebox

from app import estado
from app.theme import CUERO, CAFE, CREMA, TEXTO, f
from app.utils import ScrollFrame, tarjeta, dinero


def open_win_list(parent, app):
    """Carrito de compras."""
    frm = ttk.Frame(parent, padding=24)
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="Carrito de compras", style="Titulo.TLabel").pack(anchor="w", pady=(0, 12))

    cuerpo = ttk.Frame(frm)
    cuerpo.pack(fill="both", expand=True)

    # ---------- Panel derecho: resumen ----------
    panel = tk.Frame(cuerpo, bg=CREMA, highlightbackground=CUERO,
                     highlightthickness=2, padx=22, pady=20, width=360)
    panel.pack(side="right", fill="y", padx=(20, 0))
    panel.pack_propagate(False)

    tk.Label(panel, text="Resumen del pedido", bg=CREMA, fg=CAFE,
             font=f(13, True)).pack(anchor="w", pady=(0, 14))

    v_sub, v_desc, v_iva, v_peso, v_envio, v_tot = (tk.StringVar() for _ in range(6))
    et_envio = tk.StringVar()
    cuadro = tk.Frame(panel, bg=CREMA)
    cuadro.pack(fill="x")
    cuadro.columnconfigure(1, weight=1)
    filas = ((tk.StringVar(value="Subtotal:"), v_sub, False),
             (tk.StringVar(value="Descuento:"), v_desc, False),
             (tk.StringVar(value=f"IVA ({int(estado.IVA_TASA * 100)}%):"), v_iva, False),
             (tk.StringVar(value="Peso total:"), v_peso, False),
             (et_envio, v_envio, False),
             (tk.StringVar(value="TOTAL:"), v_tot, True))
    for i, (et, var, negrita) in enumerate(filas):
        tk.Label(cuadro, textvariable=et, bg=CREMA, fg=CAFE,
                 font=f(11, negrita)).grid(row=i, column=0, sticky="w", pady=4)
        tk.Label(cuadro, textvariable=var, bg=CREMA, fg=TEXTO,
                 font=f(11, negrita)).grid(row=i, column=1, sticky="e", pady=4)

    tk.Frame(panel, bg=CUERO, height=1).pack(fill="x", pady=14)

    tk.Label(panel, text="Agregar cupón:", bg=CREMA, fg=CAFE,
             font=f(10, True)).pack(anchor="w")
    fila_c = tk.Frame(panel, bg=CREMA)
    fila_c.pack(fill="x", pady=(6, 4))
    ent_cupon = ttk.Entry(fila_c)
    ent_cupon.pack(side="left", fill="x", expand=True)
    lbl_cupon = tk.Label(panel, text="", bg=CREMA, fg=CUERO, font=f(9, True), anchor="w")
    lbl_cupon.pack(fill="x")

    def totales():
        v_sub.set(dinero(estado.subtotal()))
        v_desc.set("- " + dinero(estado.descuento()) if estado.descuento() else dinero(0))
        v_iva.set(dinero(estado.iva()))
        kg = estado.kilos_totales()
        v_peso.set(f"{kg:g} kg")
        if kg > estado.ENVIO_LIMITE_KG:
            et_envio.set("Envío (tarifa fija):")
        else:
            et_envio.set(f"Envío ({int(estado.ENVIO_PORCENTAJE * 100)}% de la compra):")
        v_envio.set(dinero(estado.envio()))
        v_tot.set(dinero(estado.total()))
        cup = estado.compra["cupon"]
        lbl_cupon.config(text=f"Cupón aplicado: {cup['codigo']} (-{int(cup['tasa'] * 100)}%)"
                         if cup else "")

    def validar():
        codigo = ent_cupon.get().strip().upper()
        if not codigo:
            app.aviso("Ingrese un código de cupón.")
            return
        if codigo in estado.CUPONES:
            estado.compra["cupon"] = {"codigo": codigo, "tasa": estado.CUPONES[codigo]}
            app.aviso(f"Cupón {codigo} aplicado correctamente.")
            ent_cupon.delete(0, "end")
        else:
            messagebox.showwarning("Cupón no válido", "El código ingresado no es válido.")
        totales()

    ttk.Button(fila_c, text="Validar", command=validar).pack(side="right", padx=(8, 0))

    def comprar():
        if not estado.carrito:
            messagebox.showwarning("Carrito vacío", "Agregue productos antes de comprar.")
            return
        monto = estado.total()
        if estado.ajustes["confirmar_compra"] and not messagebox.askyesno(
                "Confirmar compra", f"¿Desea confirmar la compra por {dinero(monto)}?"):
            return
        estado.registrar_compra()
        messagebox.showinfo("Compra realizada",
                            f"Su compra por {dinero(monto)} fue registrada.\n"
                            "Puede consultarla en Perfil > Comprado recientemente.")
        app.ir("carrito")

    def vaciar():
        if not estado.carrito:
            return
        if messagebox.askyesno("Vaciar carrito", "¿Desea eliminar todos los productos del carrito?"):
            estado.carrito.clear()
            estado.compra["cupon"] = None
            app.ir("carrito")

    ttk.Button(panel, text="Comprar", style="Primary.TButton",
               command=comprar).pack(fill="x", pady=(18, 8))
    ttk.Button(panel, text="Vaciar carrito", command=vaciar).pack(fill="x")

    # ---------- Lista de productos ----------
    sf = ScrollFrame(cuerpo)
    sf.pack(side="left", fill="both", expand=True)

    def cambiar(item, delta):
        item["cantidad"] += delta
        if item["cantidad"] <= 0:
            estado.carrito.remove(item)
        render()

    def quitar(item):
        estado.carrito.remove(item)
        render()

    def render():
        for w in sf.interior.winfo_children():
            w.destroy()

        if not estado.carrito:
            tk.Label(sf.interior, text="El carrito está vacío.", bg=sf.interior["bg"],
                     fg=CAFE, font=f(12)).pack(pady=(40, 12))
            ttk.Button(sf.interior, text="Ir al catálogo", style="Primary.TButton",
                       command=lambda: app.ir("catalogo")).pack()
        for it in estado.carrito:
            p, n = it["prod"], it["cantidad"]
            t = tarjeta(
                sf.interior, p["nombre"],
                f"{p['desc']}\nCantidad: {n}  |  {dinero(p['precio'])} c/u  |  "
                f"Subtotal: {dinero(p['precio'] * n)}",
                acciones=[("−", lambda it=it: cambiar(it, -1)),
                          ("+", lambda it=it: cambiar(it, 1)),
                          ("Quitar", lambda it=it: quitar(it))],
                ruta=p.get("ruta", ""))
            t.frame.pack(fill="x", pady=5, padx=(0, 8))
        totales()

    render()