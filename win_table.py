import tkinter as tk
from tkinter import ttk

from app import estado
from app.estado import CATALOGO
from app.theme import CUERO, CAFE, CREMA, f
from app.utils import ScrollFrame, tarjeta, dinero


def open_win_table(parent, app):
    """Catálogo de materiales por categorías, con búsqueda."""
    frm = ttk.Frame(parent, padding=24)
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="Catálogo de materiales", style="Titulo.TLabel").pack(anchor="w")

    # ---------- Barra de búsqueda ----------
    barra = ttk.Frame(frm)
    barra.pack(fill="x", pady=(12, 14))
    ttk.Label(barra, text="Buscar:", style="Campo.TLabel").pack(side="left")
    v_busqueda = tk.StringVar()
    ttk.Entry(barra, textvariable=v_busqueda, width=44).pack(side="left", padx=10)
    ttk.Button(barra, text="Limpiar",
               command=lambda: v_busqueda.set("")).pack(side="left")

    cuerpo = ttk.Frame(frm)
    cuerpo.pack(fill="both", expand=True)

    # ---------- Columna izquierda: categorías ----------
    izq = ttk.Frame(cuerpo)
    izq.pack(side="left", fill="y", padx=(0, 20))
    ttk.Label(izq, text="CATEGORÍAS", style="Campo.TLabel").pack(anchor="w", pady=(0, 8))

    # ---------- Columna derecha: productos ----------
    marco = tk.Frame(cuerpo, bg=CREMA, highlightbackground=CUERO, highlightthickness=2)
    marco.pack(side="left", fill="both", expand=True)
    sf = ScrollFrame(marco, bg=CREMA)
    sf.pack(fill="both", expand=True)

    actual = {"cat": "PIELES"}

    def agregar(prod):
        estado.agregar_carrito(prod)
        app.aviso(f"«{prod['nombre']}» agregado al carrito.")

    def favorito(prod):
        if estado.toggle_favorito(prod):
            app.aviso(f"«{prod['nombre']}» agregado a favoritos.")
        else:
            app.aviso(f"«{prod['nombre']}» quitado de favoritos.")
        render(reiniciar=False)

    def render(*_, reiniciar=True):
        for w in sf.interior.winfo_children():
            w.destroy()

        texto = v_busqueda.get().strip().lower()
        if texto:
            items = [p for lista in CATALOGO.values() for p in lista
                     if texto in p["nombre"].lower() or texto in p["desc"].lower()]
            encabezado = f"Resultados para «{texto}» ({len(items)})"
        else:
            items = CATALOGO[actual["cat"]]
            encabezado = f"Categoría: {actual['cat']}"

        tk.Label(sf.interior, text=encabezado, bg=CREMA, fg=CAFE,
                 font=f(12, True)).pack(anchor="w", padx=14, pady=(12, 4))

        if not items:
            tk.Label(sf.interior, text="No se encontraron productos.", bg=CREMA,
                     fg=CAFE, font=f(10)).pack(anchor="w", padx=14, pady=10)

        for p in items:
            es_fav = estado.es_favorito(p)
            t = tarjeta(
                sf.interior, p["nombre"],
                f"{p['desc']}\n{p['unidades']}  |  {dinero(p['precio'])}",
                acciones=[
                    ("Agregar al carrito", lambda p=p: agregar(p)),
                    ("Quitar favorito" if es_fav else "Favorito",
                     lambda p=p: favorito(p)),
                ],
                ruta=p.get("ruta", ""), bg=CREMA)
            t.frame.pack(fill="x", padx=12, pady=5)

        if reiniciar:
            sf.canvas.yview_moveto(0)

    def elegir(nombre):
        actual["cat"] = nombre
        if v_busqueda.get():
            v_busqueda.set("")  # dispara render por el trace
        else:
            render()

    for nombre in CATALOGO:
        ttk.Button(izq, text=nombre, style="Cat.TButton", width=20,
                   command=lambda n=nombre: elegir(n)).pack(fill="x", pady=3)

    v_busqueda.trace_add("write", render)
    render()