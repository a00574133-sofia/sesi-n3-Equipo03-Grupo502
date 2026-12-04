from tkinter import ttk

CUERO = "#C45A1A"
CUERO_OSCURO = "#A94A12"
CAFE = "#5A2D0C"
CREMA = "#FFF4E8"
ARENA = "#EADBC8"
FONDO = "#FAF7F2"
TEXTO = "#2B2B2B"
GRIS = "#5F5F5F"
ERROR = "#B00020"

FUENTE = "Segoe UI"


def f(tam=10, negrita=False, cursiva=False):
    """Devuelve una fuente formal con el tamaño y estilo indicados."""
    estilo = " ".join(x for x, c in (("bold", negrita), ("italic", cursiva)) if c)
    return (FUENTE, tam, estilo) if estilo else (FUENTE, tam)


def aplicar_estilos(root):
    root.configure(bg=FONDO)
    s = ttk.Style(root)
    s.theme_use("clam")

    s.configure(".", background=FONDO, foreground=TEXTO, font=f(10))
    s.configure("TFrame", background=FONDO)
    s.configure("TLabel", background=FONDO, foreground=TEXTO)

    # Botones
    s.configure("TButton", font=f(10), padding=(16, 9), background=ARENA,
                foreground=CAFE, borderwidth=1, relief="flat")
    s.map("TButton", background=[("active", "#E0CBAE"), ("pressed", "#D2B792"),
                                  ("disabled", "#EFE8DD")],
          foreground=[("disabled", "#9A9A9A")])

    s.configure("Primary.TButton", background=CUERO, foreground="white",
                font=f(10, True), padding=(18, 10))
    s.map("Primary.TButton", background=[("active", CUERO_OSCURO), ("pressed", CAFE),
                                         ("disabled", "#D9B49A")],
          foreground=[("disabled", "white")])

    s.configure("Nav.TButton", background=CAFE, foreground=CREMA, font=f(10, True),
                padding=(26, 14), borderwidth=0)
    s.map("Nav.TButton", background=[("active", CUERO)], foreground=[("active", "white")])

    s.configure("NavSel.TButton", background=CUERO, foreground="white",
                font=f(10, True), padding=(26, 14), borderwidth=0)
    s.map("NavSel.TButton", background=[("active", CUERO_OSCURO)])

    s.configure("Small.TButton", font=f(9), padding=(10, 6))
    s.configure("Cat.TButton", font=f(10, True), padding=(14, 11), anchor="w")

    # Campos
    s.configure("TEntry", padding=7, fieldbackground="white")
    s.configure("TCombobox", padding=7, fieldbackground="white")
    s.configure("TCheckbutton", font=f(10), background=FONDO)
    s.configure("Horizontal.TProgressbar", background=CUERO, troughcolor=ARENA)

    # Etiquetas
    s.configure("Titulo.TLabel", font=f(20, True), foreground=CAFE)
    s.configure("Sub.TLabel", font=f(10), foreground=GRIS)
    s.configure("Campo.TLabel", font=f(10, True), foreground=CAFE)