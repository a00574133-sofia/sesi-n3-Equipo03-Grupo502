"""Datos compartidos entre todas las pantallas (en memoria)."""
import re
from datetime import datetime


def _p(nombre, desc, unidades, precio):
    return {"nombre": nombre, "desc": desc, "unidades": unidades,
            "precio": float(precio), "ruta": ""}


CATALOGO = {
    "PIELES": [
        _p("Piel de res", "Curtida vegetal, color café", "5 m", 450),
        _p("Piel de cabra", "Suave, ideal para forros", "3 m", 380),
        _p("Piel de cerdo", "Gamuza natural", "4 m", 220),
    ],
    "SINTETICOS": [
        _p("Piel sintética", "Acabado liso, negro", "10 m", 120),
        _p("Vinil texturizado", "Efecto cocodrilo", "8 m", 150),
    ],
    "TEXTILES": [
        _p("Tela de mezclilla", "Azul, resistente", "6 m", 90),
        _p("Lona gruesa", "Para mochilas", "7 m", 110),
        _p("Forro de algodón", "Beige, ligero", "12 m", 60),
    ],
    "SUELAS": [
        _p("Suela de goma", "Antiderrapante, 5 mm", "2 kg", 180),
        _p("Suela de cuero", "Clásica, para calzado", "3 kg", 260),
    ],
    "OTROS": [
        _p("Hilo encerado", "Resistente, café", "1 kg", 95),
        _p("Hebillas metálicas", "Paquete de 10 piezas", "10 pzas", 140),
        _p("Remaches", "Latón, 100 piezas", "1 kg", 70),
    ],
}

usuario = {"nombre": "", "empresa": "", "correo": "", "activo": False}

ajustes = {
    "mostrar_correo": True,
    "notificaciones": True,
    "perfil_visible": False,
    "confirmar_compra": True,
    "avisos": True,
}

# Cada elemento: {"prod": dict, "cantidad": int}
carrito = [
    {"prod": _p("Cartera de cuero", "Hecha a mano, color café", "pzas", 350), "cantidad": 2},
    {"prod": _p("Cinturón vintage", "Hebilla metálica, talla M", "pzas", 280), "cantidad": 1},
    {"prod": _p("Bolsa artesanal", "Cuero reciclado, grande", "pzas", 620), "cantidad": 1},
]
favoritos = []
recientes = []

CUPONES = {"CUERO10": 0.10, "BIENVENIDO15": 0.15}
compra = {"cupon": None}


# ---------------- Sesión ----------------
def cerrar_sesion():
    usuario.update(nombre="", empresa="", correo="", activo=False)


# ---------------- Favoritos ----------------
def es_favorito(prod):
    return any(p["nombre"] == prod["nombre"] for p in favoritos)


def toggle_favorito(prod):
    """Devuelve True si quedó como favorito, False si se quitó."""
    for p in favoritos:
        if p["nombre"] == prod["nombre"]:
            favoritos.remove(p)
            return False
    favoritos.append(prod)
    return True


# ---------------- Carrito ----------------
def agregar_carrito(prod):
    for it in carrito:
        if it["prod"]["nombre"] == prod["nombre"]:
            it["cantidad"] += 1
            return
    carrito.append({"prod": prod, "cantidad": 1})


def subtotal():
    return sum(it["prod"]["precio"] * it["cantidad"] for it in carrito)


def descuento():
    cup = compra["cupon"]
    return subtotal() * cup["tasa"] if cup else 0.0


IVA_TASA = 0.16
ENVIO_LIMITE_KG = 20.0      # más de este peso -> tarifa fija
ENVIO_FIJO = 1000.0         # envío si el pedido pesa más de 20 kg
ENVIO_PORCENTAJE = 0.10     # envío si pesa 20 kg o menos: 10% de la compra


def kilos_producto(prod):
    """Kilogramos de una unidad del producto (0 si no se mide en kg)."""
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*kg", str(prod["unidades"]).lower())
    return float(m.group(1).replace(",", ".")) if m else 0.0


def kilos_totales():
    return sum(kilos_producto(it["prod"]) * it["cantidad"] for it in carrito)


def envio():
    """Más de 20 kg: $1,000 fijos. 20 kg o menos: 10% de la compra (con IVA)."""
    if not carrito:
        return 0.0
    if kilos_totales() > ENVIO_LIMITE_KG:
        return ENVIO_FIJO
    return (subtotal() - descuento() + iva()) * ENVIO_PORCENTAJE


def iva():
    return (subtotal() - descuento()) * IVA_TASA


def total():
    return subtotal() - descuento() + iva() + envio()


def registrar_compra():
    recientes.insert(0, {
        "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "items": [(it["prod"]["nombre"], it["cantidad"], it["prod"]["precio"])
                  for it in carrito],
        "total": total(),
    })
    carrito.clear()
    compra["cupon"] = None