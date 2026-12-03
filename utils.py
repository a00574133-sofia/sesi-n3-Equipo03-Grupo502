import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace
from PIL import Image, ImageTk

from app.theme import CUERO, CAFE, CREMA, FONDO, TEXTO, f


def dinero(valor):
    return f"${valor:,.2f} MXN"


def poner_imagen(lbl, ruta, tam):
    """Muestra una imagen en un Label; si no hay, muestra 'IMG'."""
    if ruta:
        try:
            im = Image.open(ruta)
            im.thumbnail((tam, tam))
            foto = ImageTk.PhotoImage(im)
            lbl.config(image=foto, text="")
            lbl.image = foto  # evita que Python borre la imagen
            return
        except Exception:
            pass
    lbl.config(image="", text="IMG")
    lbl.image = None


def tarjeta(parent, titulo, detalle, acciones=(), ruta="", alto=88, bg=FONDO):
    """Fila con cuadro de imagen + datos + botones de acción a la derecha."""
    fila = tk.Frame(parent, bg=bg)

    if acciones:  # primero los de la derecha para que no se recorten
        acc = tk.Frame(fila, bg=bg)
        acc.pack(side="right", padx=(10, 0))
        for texto, cmd in acciones:
            ttk.Button(acc, text=texto, command=cmd, style="Small.TButton",
                       width=3 if len(texto) <= 2 else None).pack(side="left", padx=3)

    marco = tk.Frame(fila, bg=CREMA, highlightbackground=CUERO,
                     highlightthickness=1, width=alto, height=alto)
    marco.pack(side="left", padx=(0, 10))
    marco.pack_propagate(False)
    lbl_img = tk.Label(marco, text="IMG", bg=CREMA, fg=CUERO, font=f(9, True))
    lbl_img.pack(expand=True)

    info = tk.Frame(fila, bg=CREMA, highlightbackground=CUERO,
                    highlightthickness=1, height=alto)
    info.pack(side="left", fill="x", expand=True)
    info.pack_propagate(False)
    lbl_t = tk.Label(info, text=titulo, bg=CREMA, fg=CAFE, font=f(11, True), anchor="w")
    lbl_t.pack(fill="x", padx=12, pady=(10, 0))
    lbl_d = tk.Label(info, text=detalle, bg=CREMA, fg=TEXTO, font=f(10),
                     anchor="w", justify="left")
    lbl_d.pack(fill="x", padx=12)

    poner_imagen(lbl_img, ruta, alto - 12)
    return SimpleNamespace(frame=fila, img=lbl_img, titulo=lbl_t,
                           detalle=lbl_d, tam=alto - 12)


# ---------------- Marco con scroll ----------------
_scrolls = []
_rueda_instalada = False


def _rueda_global(e):
    for sf in list(_scrolls):
        try:
            if not sf.winfo_exists():
                _scrolls.remove(sf)
                continue
            w = sf.winfo_containing(e.x_root, e.y_root)
        except (tk.TclError, KeyError):
            continue
        while w is not None and w is not sf:
            w = w.master
        if w is None:
            continue
        if sf.interior.winfo_height() <= sf.canvas.winfo_height():
            return
        if getattr(e, "num", 0) == 4:
            d = -1
        elif getattr(e, "num", 0) == 5:
            d = 1
        else:
            d = -1 if e.delta > 0 else 1
        sf.canvas.yview_scroll(d * 2, "units")
        return


class ScrollFrame(ttk.Frame):
    """Frame con barra de desplazamiento. Se llena a través de .interior"""

    def __init__(self, parent, bg=FONDO):
        global _rueda_instalada
        super().__init__(parent)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        barra = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.interior = tk.Frame(self.canvas, bg=bg)
        ventana = self.canvas.create_window((0, 0), window=self.interior, anchor="nw")
        self.interior.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(
            ventana, width=e.width))
        self.canvas.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        _scrolls.append(self)
        if not _rueda_instalada:
            for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                self.bind_all(ev, _rueda_global, add="+")
            _rueda_instalada = True