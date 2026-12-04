import tkinter as tk
from tkinter import ttk

from app import estado
from app.theme import CAFE, CREMA, ARENA, GRIS, aplicar_estilos, f
from app.win_home import open_win_home
from app.win_table import open_win_table
from app.win_form import open_win_form
from app.win_list import open_win_list
from app.win_canvas import open_win_canvas
from app.win_perfil import (open_win_favoritos, open_win_recientes,
                            open_win_privacidad, open_win_config)

# clave -> función que construye la pantalla
PAGINAS = {
    "inicio": open_win_home,
    "catalogo": open_win_table,
    "adjuntar": open_win_form,
    "carrito": open_win_list,
    "perfil": open_win_canvas,
    "favoritos": open_win_favoritos,
    "recientes": open_win_recientes,
    "privacidad": open_win_privacidad,
    "config": open_win_config,
}

# botones de la barra superior
SECCIONES = [
    ("inicio", "Inicio"),
    ("catalogo", "Catálogo"),
    ("adjuntar", "Adjuntar"),
    ("carrito", "Carrito"),
    ("perfil", "Perfil"),
]

# subpáginas que resaltan "Perfil" en la barra
SECCION_DE = {"favoritos": "perfil", "recientes": "perfil",
              "privacidad": "perfil", "config": "perfil"}


class App:
    def __init__(self, root):
        self.root = root
        self.actual = None
        self._job = None

        root.title("Punto Cuero")
        ancho, alto = 1180, 720
        x = max((root.winfo_screenwidth() - ancho) // 2, 0)
        y = max((root.winfo_screenheight() - alto) // 2 - 20, 0)
        root.geometry(f"{ancho}x{alto}+{x}+{y}")
        root.minsize(1000, 640)
        aplicar_estilos(root)

        # ---------- Barra de navegación (arriba) ----------
        nav = tk.Frame(root, bg=CAFE)
        nav.pack(side="top", fill="x")
        tk.Label(nav, text="PUNTO CUERO", bg=CAFE, fg=CREMA,
                 font=f(14, True)).pack(side="left", padx=(28, 36), pady=8)

        self.nav_btns = {}
        for clave, texto in SECCIONES:
            b = ttk.Button(nav, text=texto, style="Nav.TButton",
                           command=lambda c=clave: self.ir(c))
            b.pack(side="left")
            self.nav_btns[clave] = b

        self.lbl_usuario = tk.Label(nav, bg=CAFE, fg=CREMA, font=f(10))
        self.lbl_usuario.pack(side="right", padx=28)

        # ---------- Barra de estado (abajo) ----------
        self.lbl_estado = tk.Label(root, text="", bg=ARENA, fg=CAFE, font=f(9),
                                   anchor="w", padx=16, pady=5)
        self.lbl_estado.pack(side="bottom", fill="x")

        # ---------- Contenido ----------
        self.content = ttk.Frame(root)
        self.content.pack(side="top", fill="both", expand=True)

        self.ir("inicio")

    def ir(self, nombre):
        """Muestra la pantalla indicada en el área de contenido."""
        for w in self.content.winfo_children():
            w.destroy()
        self.actual = nombre
        PAGINAS[nombre](self.content, self)

        seleccionada = SECCION_DE.get(nombre, nombre)
        for clave, b in self.nav_btns.items():
            b.configure(style="NavSel.TButton" if clave == seleccionada else "Nav.TButton")
        self.actualizar_usuario()

    def refrescar(self):
        """Vuelve a dibujar la pantalla actual (p. ej. tras iniciar sesión)."""
        self.ir(self.actual)

    def actualizar_usuario(self):
        u = estado.usuario
        if u["activo"]:
            texto = u["nombre"] + (f"  |  {u['empresa']}" if u["empresa"] else "")
        else:
            texto = "Sin sesión iniciada"
        self.lbl_usuario.config(text=texto)

    def aviso(self, texto, ms=3500):
        """Mensaje temporal en la barra inferior."""
        if not estado.ajustes["avisos"]:
            return
        self.lbl_estado.config(text=texto)
        if self._job:
            self.root.after_cancel(self._job)
        self._job = self.root.after(ms, lambda: self.lbl_estado.config(text=""))


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()