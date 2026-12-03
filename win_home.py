import tkinter as tk
from tkinter import ttk
from pathlib import Path
from PIL import Image, ImageTk

from app import estado
from app.login import abrir_login
from app.theme import CUERO, CAFE, CREMA, f


def open_win_home(parent, app):
    frm = ttk.Frame(parent, padding=24)
    frm.pack(fill="both", expand=True)

    centro = ttk.Frame(frm)
    centro.place(relx=0.5, rely=0.46, anchor="center")

    # --- Recuadro con título + imagen ---
    caja = tk.Frame(centro, bg=CREMA, highlightbackground=CUERO,
                    highlightthickness=3, padx=40, pady=30)
    caja.pack()

    tk.Label(caja, text="PUNTO\nCUERO", bg=CREMA, fg=CAFE,
             font=f(38, True), justify="center").pack(side="left", padx=(0, 36))

    try:
        ruta_img = Path(__file__).resolve().parent / "cuero.png"
        img = Image.open(ruta_img).resize((140, 140), Image.LANCZOS)
        foto = ImageTk.PhotoImage(img)
        lbl_img = tk.Label(caja, image=foto, bg=CREMA)
        lbl_img.image = foto
        lbl_img.pack(side="left")
    except Exception:
        pass  # si no existe cuero.png, se omite la imagen

    # --- Eslogan ---
    ttk.Label(centro, text="La basura de unos es el tesoro de otros.",
              font=f(15), foreground=CUERO).pack(pady=(26, 28))

    # --- Sesión ---
    u = estado.usuario
    if u["activo"]:
        ttk.Label(centro, text=f"Sesión iniciada como {u['nombre']}",
                  font=f(12, True), foreground=CAFE).pack(pady=(0, 12))
        fila = ttk.Frame(centro)
        fila.pack()
        ttk.Button(fila, text="Ver perfil", style="Primary.TButton", width=22,
                   command=lambda: app.ir("perfil")).pack(side="left", padx=6)

        def cerrar():
            estado.cerrar_sesion()
            app.aviso("Sesión cerrada.")
            app.refrescar()

        ttk.Button(fila, text="Cerrar sesión", width=22,
                   command=cerrar).pack(side="left", padx=6)
    else:
        ttk.Button(centro, text="Iniciar sesión", style="Primary.TButton", width=32,
                   command=lambda: abrir_login(app, app.refrescar)).pack()