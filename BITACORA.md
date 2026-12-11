# Bitácora de refactorización

**Nombre:** Cielo GzVerduzco
**Matrícula:** No aplica
**Fecha:** 2026-12-10

Registra aquí **cada refactorización** que realices con Claude Code. Copia el
prompt tal cual lo escribiste (o un resumen fiel si fue una conversación larga),
describe el cambio que se aplicó al código y justifica por qué mejora la calidad.
Después de cada cambio ejecuta `pytest` y anota el resultado.

**Diagnóstico inicial** (prompt: *"diagnose the code smells without changing anything"*):
Claude Code leyó `src/` y la salida de `ruff check src` (20 errores) y propuso una
tabla priorizada de refactorizaciones: código muerto, números mágicos, lógica de
descuentos duplicada, `registrar_venta` gigante, `menu()` gigante, nombres
crípticos, archivos sin `with` y falta de type hints/docstrings. También señaló
comportamientos que había que preservar (p. ej. `cotizar` no aplica el extra VIP
ni valida stock, y la llave `"contador"` del JSON).

**Método de validación:** además de `pytest` y `ruff check src`, después de cada
cambio se compararon las salidas de `registrar_venta` y `cotizar` contra el código
original en más de 700 combinaciones (montos en los umbrales de descuento, clientes
VIP / no VIP / vacío / `None` y todos los casos de error): resultado idéntico byte
por byte en cada paso. En la refactorización 6 también se comparó la sesión completa
del menú interactivo y el JSON guardado contra el original.

| #  | Prompt usado | Cambio realizado | Justificación | Tests OK |
|----|--------------|------------------|---------------|----------|
| 1  | "First we rename the contadorVentas." | Variable global `contadorVentas` → `contador_ventas` en `gestor.py` y `almacen.py` (8 usos). La llave `"contador"` del JSON no cambia. Commit `1da91c2`. | Sigue PEP 8 (snake_case) y el estilo del resto del módulo; elimina el error N816 de ruff. Se conservó la llave del JSON para que los archivos guardados sigan cargando. | Sí, 20/20. Ruff: 20 → 19 |
| 2  | "Remove the dead code." | Se eliminaron `calcular_descuento_viejo`, la función comentada `exportar_txt` y la variable `MODO_DEBUG` (`gestor.py`); `reporteViejoCSV` y el `import os` sin usar (`reportes.py`). Commit `b94609c`. | Nadie llamaba a ese código (verificado con búsqueda en `src/` y `tests/`); solo confundía y había que mantenerlo. Quita 3 errores de ruff (F401, N802, SIM115). | Sí, 20/20. Ruff: 19 → 16 |
| 3  | "Remplace maging number witht he named constants" | Constantes con nombre para las reglas de negocio en `gestor.py` (`MONTO_DESCUENTO_MAYOR/MENOR`, `TASA_DESCUENTO_MAYOR/MENOR`, `PREFIJO_CLIENTE_VIP`, `MONTO_MINIMO_VIP`, `TASA_DESCUENTO_VIP`, `TASA_IVA`) y `STOCK_MINIMO` en `reportes.py`. Commit `e0ad501`. | Los números `1000`, `0.10`, `0.16`, `5`, etc. no explicaban qué eran y estaban repetidos; ahora cada regla se cambia en un solo lugar. El largo del prefijo VIP se calcula con `len()` en vez de un `3` fijo. | Sí, 20/20. Ruff: 16 → 16 (ruff no detecta números mágicos) |
| 4  | "Now please make the 3rd record on the priority order table for refactoring" | Se extrajeron `calcular_descuento_volumen(subtotal)` y `calcular_iva(base)`, usadas por `registrar_venta` y `cotizar`. Commit `e62a874`. | El cálculo de descuento por volumen e IVA estaba copiado en dos funciones; si se cambiaba en una sola, la cotización y la venta real darían montos distintos. El extra VIP se dejó solo en la venta porque la cotización nunca lo aplicó. | Sí, 20/20. Ruff: 16 → 14 |
| 5  | "Now do the 4th refactoring on the table" | `registrar_venta` (69 líneas, 4 niveles de `if` anidados) se dividió en `validar_venta`, `es_cliente_vip`, `calcular_descuento_vip` y `armar_ticket`; la venta se arma con un solo diccionario literal. Commit `4a9f8c3`. | Cada función tiene una sola responsabilidad; las validaciones usan retornos tempranos en vez de anidamiento. Se conservó el orden de validación, el orden de las llaves del diccionario (afecta el JSON) y el texto exacto del ticket. Quita C901 y 3 SIM102. | Sí, 20/20. Ruff: 14 → 11 |
| 6  | "Rename the descriptive snake_case" | `hacer_cosa` → `formatear_dinero`, `hayArchivo` → `existe_archivo` (y su llamada en `main.py`), y variables crípticas (`x`, `aux`, `temp2`, `s`, `t`, `d`, `f`, `c`, `op`, `cant`…) renombradas en los 4 archivos. Commit `76bf2ec`. | Los nombres ahora dicen qué contienen. Se conservaron `agregarProducto` y `buscarProducto` (los usan los tests) y todos los textos del menú (no cambiar la interfaz del CLI). | Sí, 20/20. Ruff: 11 → 10 |
| 7  | "Now do the 5th refactoring on the table" | `menu()` (if/elif de 8 ramas) se dividió en una función por opción (`opcion_agregar_producto`, `opcion_registrar_venta`, `opcion_cotizar`, `opcion_mas_vendidos`, `opcion_stock_bajo`) y un diccionario `OPCIONES` (clave → texto y función) con el que también se imprime el menú; se agregaron `cargar_datos_iniciales`, `mostrar_opciones`, `guardar_y_salir` y `mostrar_error` (reemplaza 3 copias del mismo `print`). Commit `675cc04`. | `menu()` mezclaba entrada, salida y lógica de 8 opciones en una sola función (complejidad 17); ahora cada opción se lee y cambia por separado y agregar una opción es tocar un solo lugar. La interfaz del CLI no cambió: se compararon dos sesiones completas del menú (con y sin archivo de datos, todas las opciones, errores y opciones inválidas) contra el original, con salida y JSON guardado idénticos. Quita C901. | Sí, 20/20. Ruff: 10 → 9 |
| 8  | "please do the 7 refactor" / "yes, do the 7 refactor and ruff fix" | `almacen.py`: `guardar_datos` y `cargar_datos` abren el archivo con `with`; el diccionario a guardar es un literal; la carga usa `update`/`extend` sobre las colecciones existentes; `existe_archivo` es ahora `return os.path.exists(ruta)`. `reportes.py`: `mas_vendidos` usa `sorted(..., reverse=True)` en lugar del ordenamiento de burbuja hecho a mano. Commit `048df40`. Después, `ruff check src --fix` quitó las declaraciones `# -*- coding` y ordenó los imports (commit `32bd91d`, cambio automático, no cuenta como refactorización). | Sin `with`, una excepción podía dejar el archivo abierto; `if … return True else return False` es redundante; `sorted` es más claro y eficiente que la burbuja y, por ser estable, conserva el mismo orden en empates. Se conservó `except Exception` (también cubre JSON con bytes inválidos) y que la carga modifique `INVENTARIO`/`VENTAS` en su lugar, porque las pruebas guardan referencias a esas colecciones. Se compararon contra el código anterior el guardado (bytes del JSON), la carga de archivos válidos, vacíos, corruptos, con UTF-8 inválido o sin `"contador"`, y `mas_vendidos` en 300 combinaciones con empates: todo idéntico. Quita SIM115 ×2, SIM103 y UP015. | Sí, 20/20. Ruff: 9 → 5 → **0** con `--fix` |

> Agrega más filas si realizas más de 5 refactorizaciones.

**Resultado final:** `pytest` 20/20 y `ruff check src` sin errores (de 20 al inicio).
`tests/` y `pyproject.toml` sin modificar; comportamiento idéntico al original.

## Reflexión final (10-15 líneas)

Responde: ¿Qué tan útil fue Claude Code para detectar y corregir los problemas?
¿Qué propuso la IA que tú no habías notado? ¿En qué casos tuviste que corregir
o rechazar sus sugerencias? ¿Qué aprendiste sobre refactorizar con apoyo de IA?

Claude Code fue muy útil para el diagnóstico: en un solo paso leyó los cuatro módulos, cruzó
el código con la salida de ruff y propuso una lista priorizada. Detectó cosas que yo no había
notado: que `cotizar` y `registrar_venta` no son equivalentes (la cotización no aplica el extra
VIP ni valida stock, y revisa los errores en otro orden), que el orden de las llaves de la venta
termina en el JSON guardado, y que el `CLAUDE.md` que copié de la guía tenía un comando
incorrecto y no prohibía modificar los tests. Aun así tuve que corregirla y acotarla: rechacé un
commit al que agregó una línea de coautoría que yo no pedí, y cuando un commit falló porque no
había nada en staging decidí reconstruir el trabajo en commits atómicos. La IA también cometió
errores que salieron a la luz solo porque se verificó cada paso: al reescribir `reportes.py`
cambió los fines de línea CRLF del archivo, un renombre generó una línea demasiado larga (E501)
y su script de reconstrucción contó mal las apariciones de una variable. Aprendí que pasar los
tests no basta (son 20 pruebas de caja negra), que conviene comparar las salidas contra el código
original en muchos casos, que hay que avanzar en pasos pequeños con un commit por cambio, y que
yo sigo siendo responsable de leer el diff y decidir qué se acepta.

Using Claude has been an eye-opening experience for my workflow. Its functionality is genuinely impressive—it understands context well, structures solutions cleanly, and significantly speeds up how I build and troubleshoot projects. However, working with it has also taught me a crucial lesson: AI is a multiplier, not a replacement for foundational knowledge.

At first, I relied heavily on Claude to handle everything, which quickly burned through my token credits. When you don't fully understand the underlying code, you end up sending vague prompts, pasting entire files instead of relevant snippets, and going back and forth in long debugging loops just to fix minor issues. Every extra message and repeated context eats up tokens fast.

I realized that to get the best out of Claude—and to make my credits last—I need to strengthen my own coding fundamentals. Knowing how to read code, pinpoint where a bug actually lives, and ask precise technical questions changes the way you interact with AI. Instead of asking it to guess and rewrite everything from scratch, you can guide it directly to the exact function or logic that needs attention.

Overall, I love what Claude brings to the table, and it has become one of my favorite tools. Moving forward, my goal is to pair its capabilities with stronger coding skills on my end—not just to save tokens, but to become a sharper, more independent developer.
