# Ejercicio guiado — Clase 4: Claude Code como Herramienta de Desarrollo

**Duración:** ~40 minutos en clase
**Modalidad:** individual, en tu terminal
**Proyecto:** `proyecto/` — un conversor de unidades en Python que "funciona"… casi.

> Este ejercicio es independiente del reto calificado de refactorización. Aquí el objetivo
> es dominar el flujo de trabajo con Claude Code: explorar, diagnosticar, corregir con
> pruebas, documentar y hacer commit.

## Requisitos previos

- Python 3.10+ y `pip install -r requirements.txt` (instala pytest).
- Claude Code instalado y con sesión iniciada. Verifica con:
  ```bash
  claude --version
  ```
- Git disponible en tu terminal.

## Contexto del proyecto

`proyecto/` contiene un CLI de conversión de unidades (temperatura, distancia, masa):

```bash
python cli.py --listar        # ver conversiones disponibles
python cli.py 100 c2f         # 100 °C a Fahrenheit
python -m pytest              # correr las pruebas (todas pasan... por ahora)
```

El proyecto **no tiene documentación**, la suite de pruebas está **incompleta** y hay
**al menos un bug real** escondido. Tu trabajo de los próximos 40 minutos: encontrarlo
y arreglarlo con ayuda de Claude Code, de forma profesional.

---

## Paso 1 — Preparar el proyecto y el contexto (5 min)

1. Copia la carpeta `proyecto/` a tu espacio de trabajo e inicializa git:
   ```bash
   cd proyecto
   git init && git add . && git commit -m "estado inicial"
   ```
   (El commit inicial es importante: al final revisaremos el diff contra él.)

2. Crea un archivo `.claudeignore` en la raíz del proyecto para mantener fuera del
   contexto los archivos generados (misma sintaxis que `.gitignore`):
   ```
   __pycache__/
   .pytest_cache/
   *.pyc
   .venv/
   ```
   > Nota: la forma más robusta y oficial de restringir acceso son las reglas
   > `permissions.deny` en `.claude/settings.json` (comando `/permissions` dentro de
   > Claude Code). Para este ejercicio, `.claudeignore` es suficiente.

3. Crea un `CLAUDE.md` en la raíz con las convenciones del proyecto. Punto de partida:

   ```markdown
   # Conversor de unidades

   ## Comandos
   - Correr pruebas: `python -m pytest`
   - Ejecutar el CLI: `python cli.py VALOR CLAVE` (ej. `python cli.py 100 c2f`)

   ## Convenciones
   - Código y comentarios en español.
   - Toda función pública debe tener docstring y prueba en `tests/`.
   - Las correcciones de bugs siguen TDD: primero una prueba que falle, luego el fix.
   - No cambiar la interfaz del CLI sin discutirlo primero.
   ```

   > Alternativa: dentro de Claude Code puedes ejecutar `/init` para que genere un
   > `CLAUDE.md` automáticamente analizando el proyecto — pruébalo y compara con el
   > tuyo. Para este ejercicio, asegúrate de que las convenciones de arriba queden
   > incluidas.

4. Arranca Claude Code desde la raíz del proyecto:
   ```bash
   claude
   ```
   Fíjate en los **avisos de permisos**: Claude Code pide confirmación antes de editar
   archivos o correr comandos. Lee cada solicitud antes de aceptar; es tu red de
   seguridad.

## Paso 2 — Explorar el código en modo plan (10 min)

Activa el **modo plan** presionando `Shift+Tab` (cicla entre modos: normal → auto-accept
→ plan). En modo plan, Claude analiza y propone sin modificar nada — ideal para explorar.

Prompts sugeridos (usa los tuyos si prefieres):

- "Explícame qué hace este proyecto y cómo se relacionan `cli.py` y `conversor.py`."
- "¿Qué funciones públicas existen y cuáles NO tienen cobertura de pruebas?"
- "Revisa `conversor.py` buscando errores de lógica en las fórmulas de conversión. No cambies nada todavía, solo repórtame lo que encuentres."

Anota lo que Claude reporte. **Verifícalo tú**: ¿la fórmula señalada realmente está mal?
Compárala con la fórmula real (búscala si hace falta). No aceptes el diagnóstico a ciegas.

> Tip: si la conversación se alarga y el contexto se llena, `/compact` resume la sesión
> y libera espacio sin perder el hilo.

## Paso 3 — Reproducir y corregir el bug con TDD (10 min)

Sal del modo plan (`Shift+Tab` hasta volver al modo normal) y pide el flujo completo:

1. **Primero la prueba que falla:**
   > "Antes de corregir nada, escribe en `tests/test_conversor.py` una prueba que
   > reproduzca el bug que encontramos y córrela para confirmar que falla."

   Debes ver la prueba nueva en rojo. Si pasa a la primera, la prueba no está
   capturando el bug — pídele que la ajuste.

2. **Luego el fix:**
   > "Ahora corrige la fórmula en `conversor.py` con el cambio mínimo necesario y
   > vuelve a correr toda la suite."

3. **Confirma:** todas las pruebas (las 4 originales + la nueva) deben pasar. Verifica
   también a mano:
   ```bash
   python cli.py 212 f2c   # debe imprimir 100.0
   ```

## Paso 4 — Completar pruebas y documentación (10 min)

Ahora que el código es correcto, ciérralo con calidad:

1. **Cobertura completa de funciones públicas:**
   > "Genera las pruebas que faltan para que toda función pública de `conversor.py`
   > tenga al menos una prueba, incluyendo casos límite (valores negativos, cero
   > absoluto, clave de conversión inválida). Corre la suite al terminar."

2. **Docstrings y README:**
   > "Agrega docstrings en español a todas las funciones públicas siguiendo las
   > convenciones de CLAUDE.md, y crea un README.md breve con instalación, uso del
   > CLI y cómo correr las pruebas."

   Revisa que los docstrings digan la verdad (unidades, excepciones que lanza, etc.).

## Paso 5 — Revisar el diff y hacer commit (5 min)

Nunca hagas commit de código generado sin leerlo:

```bash
git diff
git status
```

Pregúntate: ¿cada cambio tiene una razón? ¿hay cambios que no pediste? Si algo sobra,
pide a Claude que lo revierta. Después:

```bash
git add .
git commit -m "fix: corrige conversión F->C; agrega pruebas completas y docs"
```

(También puedes pedirle a Claude Code que redacte el mensaje de commit y haga el
commit — te pedirá permiso para el comando git.)

---

## Checklist de éxito

- [ ] `.claudeignore` y `CLAUDE.md` creados en la raíz del proyecto.
- [ ] Identificaste el bug y puedes explicar **por qué** la fórmula estaba mal.
- [ ] Existió una prueba en rojo **antes** del fix (TDD).
- [ ] `python -m pytest` en verde con pruebas para **todas** las funciones públicas.
- [ ] `python cli.py 212 f2c` imprime `100.0`.
- [ ] Docstrings en todas las funciones públicas + README.md.
- [ ] Revisaste el diff completo antes del commit final.

## Si te atoras

1. **Claude no encuentra el bug en el Paso 2.** Dale una pista concreta sin regalar la
   respuesta: "Compara cada fórmula de temperatura con su conversión inversa: ¿son
   realmente inversas?" O prueba tú mismo `python cli.py 212 f2c` y pégale la salida.
2. **La prueba nueva pasa cuando debería fallar.** Ojo: hay valores donde una fórmula
   incorrecta da la respuesta correcta por coincidencia (ej. puntos donde las escalas
   se cruzan). Pide una prueba con un valor de referencia distinto, como el punto de
   ebullición del agua.
3. **`pytest` no encuentra el módulo `conversor`.** Corre pytest desde la raíz de
   `proyecto/` (donde está `conftest.py`), no desde `tests/`: `python -m pytest`.
4. **Claude quiere hacer demasiado (refactorizar, renombrar, agregar features).**
   Acótalo: "Solo el cambio mínimo para corregir el bug; nada más." Si ya hizo cambios
   de más, revisa el diff y pide revertir lo que sobre. Recuerda que puedes rechazar
   cualquier acción en el aviso de permisos.
