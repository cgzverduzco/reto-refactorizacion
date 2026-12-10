# -*- coding: utf-8 -*-
"""Punto de entrada del gestor de tienda (menu interactivo en consola)."""

import gestor
import almacen
import reportes

ARCHIVO = "datos_ejemplo.json"


def pedir_numero(mensaje):
    """Pide un numero al usuario hasta que escriba algo valido y lo regresa."""
    while True:
        respuesta = input(mensaje)
        try:
            return float(respuesta)
        except ValueError:
            print("Eso no es un numero, intenta de nuevo.")


def mostrar_error():
    """Imprime el motivo del ultimo error registrado por el gestor."""
    print("Error:", gestor.ultimo_error)


def opcion_agregar_producto():
    """Pide los datos de un producto nuevo y lo da de alta."""
    codigo = input("Codigo: ")
    nombre = input("Nombre: ")
    precio = pedir_numero("Precio: ")
    stock = int(pedir_numero("Stock inicial: "))
    if gestor.agregarProducto(codigo, nombre, precio, stock):
        print("Producto agregado.")
    else:
        mostrar_error()


def opcion_registrar_venta():
    """Pide producto, cantidad y cliente, registra la venta e imprime el ticket."""
    codigo = input("Codigo del producto: ")
    cantidad = int(pedir_numero("Cantidad: "))
    cliente = input("Codigo de cliente (enter si no tiene): ")
    venta = gestor.registrar_venta(codigo, cantidad, cliente)
    if venta is not None:
        print(venta["ticket"])
    else:
        mostrar_error()


def opcion_cotizar():
    """Pide producto y cantidad e imprime el total estimado con IVA."""
    codigo = input("Codigo del producto: ")
    cantidad = int(pedir_numero("Cantidad: "))
    total = gestor.cotizar(codigo, cantidad)
    if total is not None:
        print("Total estimado (con IVA): $" + str(total))
    else:
        mostrar_error()


def opcion_mas_vendidos():
    """Imprime los productos mas vendidos con sus unidades."""
    for codigo, unidades in reportes.mas_vendidos():
        print(codigo, "->", unidades, "unidades")


def opcion_stock_bajo():
    """Imprime una alerta por cada producto con stock bajo."""
    bajos = reportes.productos_stock_bajo()
    if len(bajos) == 0:
        print("No hay productos con stock bajo.")
        return
    for producto in bajos:
        print("OJO:", producto["nombre"], "solo tiene", producto["stock"], "unidades")


# Opciones del menu: clave que escribe el usuario -> (texto, funcion que la atiende).
# El orden del diccionario es el orden en que se muestran.
OPCIONES = {
    "1": ("Agregar producto", opcion_agregar_producto),
    "2": ("Registrar venta", opcion_registrar_venta),
    "3": ("Cotizar", opcion_cotizar),
    "4": ("Reporte de inventario", reportes.reporte_inventario),
    "5": ("Resumen de ventas", reportes.resumen_ventas),
    "6": ("Mas vendidos", opcion_mas_vendidos),
    "7": ("Alertas de stock bajo", opcion_stock_bajo),
}
OPCION_SALIR = "8"


def cargar_datos_iniciales():
    """Carga los datos guardados si ya existe el archivo de datos."""
    if almacen.existe_archivo(ARCHIVO):
        almacen.cargar_datos(ARCHIVO)
        print("Datos cargados de", ARCHIVO)


def mostrar_opciones():
    """Imprime las opciones del menu, terminando con la de guardar y salir."""
    print("")
    for clave, (texto, _) in OPCIONES.items():
        print(clave + ") " + texto)
    print(OPCION_SALIR + ") Guardar y salir")


def guardar_y_salir():
    """Guarda los datos en el archivo y se despide."""
    almacen.guardar_datos(ARCHIVO)
    print("Datos guardados. Hasta luego.")


def menu():
    """Ciclo principal: muestra el menu y atiende opciones hasta que se sale."""
    print("Bienvenido al gestor de la tienda La Esquina")
    cargar_datos_iniciales()
    while True:
        mostrar_opciones()
        opcion = input("Opcion: ")
        if opcion == OPCION_SALIR:
            guardar_y_salir()
            break
        if opcion not in OPCIONES:
            print("Opcion no valida.")
            continue
        _, atender_opcion = OPCIONES[opcion]
        atender_opcion()


if __name__ == "__main__":
    menu()
