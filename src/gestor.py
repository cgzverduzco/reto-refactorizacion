# -*- coding: utf-8 -*-
"""Modulo principal del gestor de inventario y ventas de "La Esquina".

Aqui vive casi toda la logica del negocio. Historicamente este archivo
lo fueron parchando varias personas, asi que hay de todo un poco.
"""

from datetime import datetime

# ---------------------------------------------------------------
# Reglas de negocio: descuentos por volumen, extra VIP e impuestos
# ---------------------------------------------------------------
# Descuento por volumen segun el subtotal de la compra
MONTO_DESCUENTO_MAYOR = 1000
TASA_DESCUENTO_MAYOR = 0.10
MONTO_DESCUENTO_MENOR = 500
TASA_DESCUENTO_MENOR = 0.05

# Descuento extra para clientes cuyo codigo empieza con el prefijo VIP,
# solo si la compra (ya con descuento por volumen) supera el monto minimo
PREFIJO_CLIENTE_VIP = "VIP"
MONTO_MINIMO_VIP = 200
TASA_DESCUENTO_VIP = 0.02

# Impuesto al valor agregado
TASA_IVA = 0.16

# ---------------------------------------------------------------
# Estado global de la aplicacion (inventario, ventas y contadores)
# ---------------------------------------------------------------
INVENTARIO = {}
VENTAS = []
contador_ventas = 0
ultimo_error = ""


def reiniciar_sistema():
    """Borra todo el estado del sistema (inventario, ventas y folios)."""
    global contador_ventas, ultimo_error
    INVENTARIO.clear()
    VENTAS.clear()
    contador_ventas = 0
    ultimo_error = ""


def agregarProducto(codigo, nombre, precio, stock):
    # valida los datos y da de alta un producto en el inventario
    global ultimo_error
    if codigo is None or codigo == "":
        ultimo_error = "codigo vacio"
        return False
    if codigo in INVENTARIO:
        ultimo_error = "el producto ya existe"
        return False
    if precio <= 0:
        ultimo_error = "precio invalido"
        return False
    if stock < 0:
        ultimo_error = "stock invalido"
        return False
    producto = {}
    producto["codigo"] = codigo
    producto["nombre"] = nombre
    producto["precio"] = precio
    producto["stock"] = stock
    INVENTARIO[codigo] = producto
    return True


def eliminar_producto(codigo):
    """Quita un producto del inventario. Regresa False si no existe."""
    global ultimo_error
    if codigo in INVENTARIO:
        del INVENTARIO[codigo]
        return True
    ultimo_error = "producto no existe"
    return False


def actualizar_stock(codigo, cantidad):
    """Suma unidades al stock (o resta si la cantidad es negativa)."""
    global ultimo_error
    if codigo not in INVENTARIO:
        ultimo_error = "producto no existe"
        return False
    nuevo_stock = INVENTARIO[codigo]["stock"] + cantidad
    if nuevo_stock < 0:
        ultimo_error = "el stock no puede quedar negativo"
        return False
    INVENTARIO[codigo]["stock"] = nuevo_stock
    return True


def buscarProducto(texto):
    # busca productos cuyo nombre contenga el texto (sin importar mayusculas)
    encontrados = []
    for codigo in INVENTARIO:
        if texto.lower() in INVENTARIO[codigo]["nombre"].lower():
            encontrados.append(INVENTARIO[codigo])
    return encontrados


def calcular_descuento_volumen(subtotal: float) -> float:
    """Calcula el descuento por volumen que corresponde a un subtotal.

    Aplica TASA_DESCUENTO_MAYOR si el subtotal llega a MONTO_DESCUENTO_MAYOR,
    TASA_DESCUENTO_MENOR si llega a MONTO_DESCUENTO_MENOR, y 0 en otro caso.
    Regresa el monto del descuento (sin redondear), no el total a pagar.
    """
    if subtotal >= MONTO_DESCUENTO_MAYOR:
        return subtotal * TASA_DESCUENTO_MAYOR
    if subtotal >= MONTO_DESCUENTO_MENOR:
        return subtotal * TASA_DESCUENTO_MENOR
    return 0


def calcular_iva(base: float) -> float:
    """Calcula el IVA (TASA_IVA) de una base ya con descuentos, sin redondear."""
    return base * TASA_IVA


def validar_venta(codigo, cantidad) -> str | None:
    """Revisa si se puede vender `cantidad` unidades del producto `codigo`.

    Regresa el mensaje de error del primer problema encontrado, en este
    orden: codigo vacio, producto inexistente, cantidad invalida y stock
    insuficiente. Regresa None si la venta es valida.
    """
    if codigo is None or codigo == "":
        return "codigo vacio"
    if codigo not in INVENTARIO:
        return "producto no existe"
    if cantidad is None or cantidad <= 0:
        return "cantidad invalida"
    if INVENTARIO[codigo]["stock"] < cantidad:
        return "stock insuficiente"
    return None


def es_cliente_vip(cliente: str | None) -> bool:
    """Indica si el codigo de cliente empieza con PREFIJO_CLIENTE_VIP."""
    return cliente is not None and cliente.startswith(PREFIJO_CLIENTE_VIP)


def calcular_descuento_vip(
    cliente: str | None, subtotal: float, descuento_volumen: float
) -> float:
    """Calcula el descuento extra para clientes VIP.

    Aplica TASA_DESCUENTO_VIP sobre el subtotal solo si el cliente es VIP y
    su compra, ya con el descuento por volumen, supera MONTO_MINIMO_VIP.
    Regresa 0 en cualquier otro caso.
    """
    if es_cliente_vip(cliente) and subtotal - descuento_volumen > MONTO_MINIMO_VIP:
        return subtotal * TASA_DESCUENTO_VIP
    return 0


def armar_ticket(venta: dict) -> str:
    """Arma el ticket de texto plano de una venta ya registrada.

    La linea de descuento solo aparece si la venta tuvo descuento.
    """
    lineas = [
        "TIENDA LA ESQUINA",
        "----------------------------",
        f"Folio: {venta['folio']}",
        f"{venta['nombre']} x{venta['cantidad']}",
        f"Subtotal: ${venta['subtotal']}",
    ]
    if venta["descuento"] > 0:
        lineas.append(f"Descuento: -${venta['descuento']}")
    lineas.append(f"IVA: ${venta['impuesto']}")
    lineas.append(f"TOTAL: ${venta['total']}")
    return "".join(linea + "\n" for linea in lineas)


def registrar_venta(codigo, cantidad, cliente=""):
    """Registra una venta: valida, calcula importes, descuenta stock y la guarda.

    Regresa el diccionario de la venta (con folio, importes redondeados,
    fecha y ticket). Si la venta no es valida regresa None y deja el motivo
    en ultimo_error.
    """
    global contador_ventas, ultimo_error
    error = validar_venta(codigo, cantidad)
    if error is not None:
        ultimo_error = error
        return None

    producto = INVENTARIO[codigo]
    subtotal = producto["precio"] * cantidad
    descuento = calcular_descuento_volumen(subtotal)
    descuento += calcular_descuento_vip(cliente, subtotal, descuento)
    base = subtotal - descuento
    impuesto = calcular_iva(base)

    producto["stock"] -= cantidad
    contador_ventas += 1
    venta = {
        "folio": contador_ventas,
        "codigo": codigo,
        "nombre": producto["nombre"],
        "cantidad": cantidad,
        "subtotal": round(subtotal, 2),
        "descuento": round(descuento, 2),
        "impuesto": round(impuesto, 2),
        "total": round(base + impuesto, 2),
        "cliente": cliente,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    venta["ticket"] = armar_ticket(venta)
    VENTAS.append(venta)
    return venta


def cotizar(codigo, cantidad):
    """Calcula cuanto costaria una compra sin registrar la venta."""
    global ultimo_error
    if codigo not in INVENTARIO:
        ultimo_error = "producto no existe"
        return None
    if cantidad is None or cantidad <= 0:
        ultimo_error = "cantidad invalida"
        return None
    subtotal = INVENTARIO[codigo]["precio"] * cantidad
    base = subtotal - calcular_descuento_volumen(subtotal)
    total = base + calcular_iva(base)
    return round(total, 2)
