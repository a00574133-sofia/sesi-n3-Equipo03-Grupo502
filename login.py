import re
import tkinter as tk
from tkinter import ttk, messagebox

from app import estado
from app.theme import FONDO, CUERO, ERROR, f

PATRON_CORREO = r"[^@\s]+@[^@\s]+\.[^@\s]+"


def abrir_login(app, al_terminar=None):
    """Diálogo de inicio de sesión: usuario, empresa y correo."""
    top = tk.Toplevel(app.root)
    top.title("Iniciar sesión")
    top.configure(bg=FONDO)
    top.resizable(False, False)
    top.transient(app.root)

    cont = ttk.Frame(top, padding=32)
    cont.pack()

    ttk.Label(cont, text="Iniciar sesión", style="Titulo.TLabel").pack(anchor="w")
    ttk.Label(cont, text="Ingrese sus datos para validar su cuenta.",
              style="Sub.TLabel").pack(anchor="w", pady=(2, 10))

    variables = {k: tk.StringVar(value=estado.usuario[k])
                 for k in ("nombre", "empresa", "correo")}
    entradas = []
    for clave, etiqueta in (("nombre", "Nombre de usuario"),
                            ("empresa", "Empresa (opcional)"),
                            ("correo", "Correo electrónico")):
        ttk.Label(cont, text=etiqueta, style="Campo.TLabel").pack(anchor="w", pady=(10, 3))
        e = ttk.Entry(cont, textvariable=variables[clave], width=44)
        e.pack(fill="x")
        entradas.append(e)

    lbl_error = ttk.Label(cont, text="", foreground=ERROR, font=f(9))
    lbl_error.pack(anchor="w", pady=(8, 0))

    fila = ttk.Frame(cont)
    fila.pack(fill="x", pady=(10, 0))
    btn_cancelar = ttk.Button(fila, text="Cancelar", command=top.destroy)
    btn_cancelar.pack(side="right", padx=(8, 0))
    btn_enviar = ttk.Button(fila, text="Enviar", style="Primary.TButton")
    btn_enviar.pack(side="right")

    def enviar(*_):
        nombre = variables["nombre"].get().strip()
        empresa = variables["empresa"].get().strip()
        correo = variables["correo"].get().strip()

        if not nombre:
            lbl_error.config(text="Ingrese su nombre de usuario.")
            return
        if not re.fullmatch(PATRON_CORREO, correo):
            lbl_error.config(text="Ingrese un correo electrónico válido.")
            return
        lbl_error.config(text="")

        # Aviso de validación en curso
        for e in entradas:
            e.state(["disabled"])
        btn_enviar.state(["disabled"])
        btn_cancelar.state(["disabled"])
        top.protocol("WM_DELETE_WINDOW", lambda: None)

        aviso = ttk.Label(cont, text="Validación en curso...",
                          font=f(10, True), foreground=CUERO)
        aviso.pack(anchor="w", pady=(10, 4), before=fila)
        barra = ttk.Progressbar(cont, mode="indeterminate", length=300)
        barra.pack(fill="x", before=fila)
        barra.start(12)

        def terminar():
            barra.stop()
            estado.usuario.update(nombre=nombre, empresa=empresa,
                                  correo=correo, activo=True)
            top.destroy()
            messagebox.showinfo("Validación completada",
                                f"Sesión iniciada correctamente.\nBienvenido, {nombre}.",
                                parent=app.root)
            if al_terminar:
                al_terminar()

        top.after(2500, terminar)

    btn_enviar.config(command=enviar)
    top.bind("<Return>", enviar)

    # Centrar sobre la ventana principal
    top.update_idletasks()
    x = app.root.winfo_x() + (app.root.winfo_width() - top.winfo_width()) // 2
    y = app.root.winfo_y() + (app.root.winfo_height() - top.winfo_height()) // 2
    top.geometry(f"+{max(x, 0)}+{max(y, 0)}")
    entradas[0].focus_set()
    try:
        top.grab_set()
    except tk.TclError:
        pass