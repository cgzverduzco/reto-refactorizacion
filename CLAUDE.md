# Inventory — Tienda "La Esquina"

Python console app for managing a small shop's inventory and sales: products,
sales with discounts and VAT (IVA), quotes, low-stock alerts, reports, and JSON
persistence. The code works (all tests pass) but is full of code smells. **The
goal of this repo is to refactor it without changing observable behavior.**

## Structure
- `src/gestor.py` — product and sales logic (module-level state: `INVENTARIO`, `VENTAS`)
- `src/almacen.py` — loading/saving data to JSON
- `src/reportes.py` — reports and indicators
- `src/main.py` — interactive console menu (I/O only)
- `tests/` — black-box pytest suite; `conftest.py` adds `src/` to `sys.path`
- `datos_ejemplo.json` — sample data used by the menu

## Commands
- Run tests: `python -m pytest` (from the repo root)
- Run the linter: `ruff check src` (must end with 0 errors)
- Run the CLI: `cd src && python main.py`
- Use the project venv: `source .venv/bin/activate` (or `.venv/bin/python -m pytest`)

## Hard rules
- **Never modify anything in `tests/` or `pyproject.toml`.** If a change breaks a
  test, the refactor changed behavior: fix the code, not the test.
- Do not silence the linter (`# noqa`, config changes) — fix the underlying smell.
- Observable behavior must stay identical: return values, printed output,
  JSON file format, and the CLI menu (do not change the CLI interface without
  discussing it first).
- Keep the public API used by the tests: `gestor.agregarProducto`,
  `gestor.buscarProducto` (names stay as-is), `gestor.INVENTARIO`,
  `gestor.VENTAS`, `gestor.reiniciar_sistema`, `gestor.registrar_venta`,
  `gestor.cotizar`, `gestor.eliminar_producto`, `gestor.actualizar_stock`,
  `almacen.cargar_datos`, `almacen.guardar_datos`, `reportes.total_vendido`,
  `reportes.mas_vendidos`, `reportes.productos_stock_bajo`,
  `reportes.reporte_inventario`.

## Workflow
- One refactoring at a time; run `python -m pytest` **and** `ruff check src`
  after each one and report the results.
- One atomic commit per refactoring, on branch `refactorizacion` (PR → `main`).
- Each refactoring gets a row in `BITACORA.md` (copied from
  `BITACORA_TEMPLATE.md`): prompt, change, justification, test result.
- Propose and explain changes before large edits; keep diffs focused — no
  unrequested features or unrelated changes.

## Conventions
- Code, identifiers, comments, and docstrings in Spanish.
- PEP 8 `snake_case` names (except the two API names above), type hints on
  public functions, named constants instead of magic numbers, `with` for files.
- Every public function must have a docstring.
- If a real bug is found, report it before fixing it — fixing it changes
  behavior and may conflict with the "identical behavior" rule.
