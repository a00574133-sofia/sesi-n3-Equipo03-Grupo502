import tkinter as tk
from tkinter import ttk, messagebox

from app import estado
from app.login import abrir_login
from app.theme import CUERO, CAFE, CREMA, TEXTO, f


def open_win_canvas(parent, app):
    """Pantalla de perfil: datos de sesión y acceso a las demás secciones."""
    u = estado.usuario
    frm = ttk.Frame(parent, padding=24)
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="Mi perfil", style="Titulo.TLabel").pack(pady=(0, 16))

    # ---------- Encabezado: foto + datos ----------
    encabezado = tk.Frame(frm, bg=CREMA, highlightbackground=CUERO,
                          highlightthickness=2, padx=30, pady=24)
    encabezado.pack()

    foto = tk.Canvas(encabezado, width=110, height=110, bg=CREMA, highlightthickness=0)
    foto.pack(side="left", padx=(0, 30))
    foto.create_oval(2, 2, 108, 108, fill=CUERO, outline=CAFE, width=3)
    foto.create_oval(38, 20, 72, 54, fill=CREMA, outline="")
    foto.create_arc(22, 62, 88, 128, start=0, extent=180, fill=CREMA, outline="")

    datos = tk.Frame(encabezado, bg=CREMA)
    datos.pack(side="left")
    filas = (("Usuario:", u["nombre"]), ("Empresa:", u["empresa"]), ("Correo:", u["correo"]))
    for i, (etiqueta, valor) in enumerate(filas):
        tk.Label(datos, text=etiqueta, bg=CREMA, fg=CAFE, font=f(11, True),
                 anchor="w").grid(row=i, column=0, sticky="w", pady=4)
        tk.Label(datos, text=valor or "—", bg=CREMA, fg=TEXTO, font=f(11),
                 anchor="w", width=32).grid(row=i, column=1, sticky="w", padx=(14, 0))
    tk.Label(datos, text="Sesión activa" if u["activo"] else "Sin sesión iniciada",
             bg=CREMA, fg=CUERO, font=f(10, True)).grid(row=3, column=0, columnspan=2,
                                                        sticky="w", pady=(8, 0))

    # ---------- Opciones ----------
    opciones = ttk.Frame(frm)
    opciones.pack(pady=(22, 0))

    def boton(texto, comando, primario=False):
        ttk.Button(opciones, text=texto, width=46,
                   style="Primary.TButton" if primario else "TButton",
                   command=comando).pack(pady=5)

    if u["activo"]:
        boton("Editar datos de perfil", lambda: abrir_login(app, app.refrescar))
    else:
        boton("Iniciar sesión", lambda: abrir_login(app, app.refrescar), primario=True)

    boton(f"Mi carrito ({sum(i['cantidad'] for i in estado.carrito)})",
          lambda: app.ir("carrito"))
    boton(f"Mis favoritos ({len(estado.favoritos)})", lambda: app.ir("favoritos"))
    boton(f"Comprado recientemente ({len(estado.recientes)})", lambda: app.ir("recientes"))
    boton("Privacidad", lambda: app.ir("privacidad"))
    boton("Configuración", lambda: app.ir("config"))

    if u["activo"]:
        def cerrar():
            if messagebox.askyesno("Cerrar sesión", "¿Desea cerrar la sesión actual?"):
                estado.cerrar_sesion()
                app.aviso("Sesión cerrada.")
                app.refrescar()
        boton("Cerrar sesión", cerrar)