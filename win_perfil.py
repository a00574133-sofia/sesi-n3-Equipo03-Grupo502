import tkinter as tk
from tkinter import ttk, messagebox

from app import estado
from app.login import abrir_login
from app.theme import CUERO, CAFE, CREMA, TEXTO, f
from app.utils import ScrollFrame, tarjeta, dinero


def _base(parent, app, titulo):
    """Marco común con botón 'Volver al perfil' y título."""
    frm = ttk.Frame(parent, padding=24)
    frm.pack(fill="both", expand=True)
    fila = ttk.Frame(frm)
    fila.pack(fill="x", pady=(0, 14))
    ttk.Button(fila, text="← Volver al perfil",
               command=lambda: app.ir("perfil")).pack(side="left")
    ttk.Label(fila, text=titulo, style="Titulo.TLabel").pack(side="left", padx=20)
    return frm


# ---------------------------------------------------------------- Favoritos
def open_win_favoritos(parent, app):
    frm = _base(parent, app, "Mis favoritos")
    sf = ScrollFrame(frm)
    sf.pack(fill="both", expand=True)

    def agregar(p):
        estado.agregar_carrito(p)
        app.aviso(f"«{p['nombre']}» agregado al carrito.")

    def quitar(p):
        estado.toggle_favorito(p)
        app.aviso(f"«{p['nombre']}» quitado de favoritos.")
        render()

    def render():
        for w in sf.interior.winfo_children():
            w.destroy()
        if not estado.favoritos:
            tk.Label(sf.interior, text="Aún no tiene productos favoritos.",
                     bg=sf.interior["bg"], fg=CAFE, font=f(12)).pack(pady=(40, 12))
            ttk.Button(sf.interior, text="Ir al catálogo", style="Primary.TButton",
                       command=lambda: app.ir("catalogo")).pack()
            return
        for p in estado.favoritos:
            t = tarjeta(sf.interior, p["nombre"],
                        f"{p['desc']}\n{p['unidades']}  |  {dinero(p['precio'])}",
                        acciones=[("Agregar al carrito", lambda p=p: agregar(p)),
                                  ("Quitar", lambda p=p: quitar(p))],
                        ruta=p.get("ruta", ""))
            t.frame.pack(fill="x", pady=5, padx=(0, 8))

    render()


# ---------------------------------------------------------------- Recientes
def open_win_recientes(parent, app):
    frm = _base(parent, app, "Comprado recientemente")
    sf = ScrollFrame(frm)
    sf.pack(fill="both", expand=True)

    if not estado.recientes:
        tk.Label(sf.interior, text="Aún no ha realizado compras.",
                 bg=sf.interior["bg"], fg=CAFE, font=f(12)).pack(pady=(40, 12))
        ttk.Button(sf.interior, text="Ir al catálogo", style="Primary.TButton",
                   command=lambda: app.ir("catalogo")).pack()
        return

    for c in estado.recientes:
        caja = tk.Frame(sf.interior, bg=CREMA, highlightbackground=CUERO,
                        highlightthickness=1, padx=16, pady=12)
        caja.pack(fill="x", pady=6, padx=(0, 8))
        tk.Label(caja, text=f"Compra del {c['fecha']}", bg=CREMA, fg=CAFE,
                 font=f(11, True), anchor="w").pack(fill="x")
        for nombre, cant, precio in c["items"]:
            tk.Label(caja, text=f"•  {nombre}  ×{cant}  —  {dinero(precio * cant)}",
                     bg=CREMA, fg=TEXTO, font=f(10), anchor="w").pack(fill="x")
        tk.Label(caja, text=f"Total: {dinero(c['total'])}", bg=CREMA, fg=CUERO,
                 font=f(10, True), anchor="w").pack(fill="x", pady=(6, 0))


# ---------------------------------------------------------------- Privacidad
def open_win_privacidad(parent, app):
    frm = _base(parent, app, "Privacidad")
    a = estado.ajustes
    v_correo = tk.BooleanVar(value=a["mostrar_correo"])
    v_notif = tk.BooleanVar(value=a["notificaciones"])
    v_visible = tk.BooleanVar(value=a["perfil_visible"])

    caja = ttk.Frame(frm)
    caja.pack(anchor="w", pady=10)
    ttk.Checkbutton(caja, text="Mostrar mi correo en mis publicaciones",
                    variable=v_correo).pack(anchor="w", pady=6)
    ttk.Checkbutton(caja, text="Recibir notificaciones por correo",
                    variable=v_notif).pack(anchor="w", pady=6)
    ttk.Checkbutton(caja, text="Hacer visible mi perfil para otras empresas",
                    variable=v_visible).pack(anchor="w", pady=6)

    def guardar():
        a.update(mostrar_correo=v_correo.get(), notificaciones=v_notif.get(),
                 perfil_visible=v_visible.get())
        app.aviso("Preferencias de privacidad guardadas.")

    def borrar():
        if messagebox.askyesno("Borrar datos",
                               "Se cerrará la sesión y se eliminarán los datos de perfil. ¿Continuar?"):
            estado.cerrar_sesion()
            app.aviso("Datos de perfil eliminados.")
            app.ir("perfil")

    fila = ttk.Frame(frm)
    fila.pack(anchor="w", pady=(20, 0))
    ttk.Button(fila, text="Guardar cambios", style="Primary.TButton",
               command=guardar).pack(side="left")
    ttk.Button(fila, text="Borrar datos de perfil", command=borrar).pack(side="left", padx=10)


# ---------------------------------------------------------------- Configuración
def open_win_config(parent, app):
    frm = _base(parent, app, "Configuración")
    a = estado.ajustes
    v_confirmar = tk.BooleanVar(value=a["confirmar_compra"])
    v_avisos = tk.BooleanVar(value=a["avisos"])

    caja = ttk.Frame(frm)
    caja.pack(anchor="w", pady=10)
    ttk.Checkbutton(caja, text="Pedir confirmación antes de realizar una compra",
                    variable=v_confirmar).pack(anchor="w", pady=6)
    ttk.Checkbutton(caja, text="Mostrar avisos en la barra inferior",
                    variable=v_avisos).pack(anchor="w", pady=6)

    def guardar():
        a.update(confirmar_compra=v_confirmar.get(), avisos=v_avisos.get())
        messagebox.showinfo("Configuración", "Los cambios se guardaron correctamente.")

    fila = ttk.Frame(frm)
    fila.pack(anchor="w", pady=(20, 0))
    ttk.Button(fila, text="Guardar cambios", style="Primary.TButton",
               command=guardar).pack(side="left")
    ttk.Button(fila, text="Editar datos de perfil",
               command=lambda: abrir_login(app, lambda: app.ir("perfil"))).pack(side="left", padx=10)