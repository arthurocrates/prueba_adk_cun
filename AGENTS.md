# AGENTS.md

## Proposito

Este documento define reglas para agentes de codigo que trabajen en este repositorio.
El objetivo es mantener cambios pequenos, seguros, reproducibles y faciles de revisar.

## Idioma oficial del proyecto

- Idioma obligatorio para comunicacion, documentacion y comentarios de codigo: **español**.
- Respuestas a usuarios, reportes de cambios, mensajes en PR y notas tecnicas: en español.
- Excepcion: nombres tecnicos (frameworks, comandos, APIs, clases) pueden mantenerse en ingles.
- Si se agrega texto visible al usuario en la app/agente, redactarlo en espanol neutro.

## Estado actual del repositorio

- Codigo principal en `testo/`.
- Definicion del agente ADK en `testo/agent.py`.
- Entrada de paquete en `testo/__init__.py`.
- Artefactos locales en `.adk/` y `testo/.adk/`.
- Cache de Python en `__pycache__/`.
- Proyecto minimo: aun no hay configuracion completa de build/lint/tests.

## Reglas Cursor y Copilot

- No existe `.cursorrules` en este repositorio.
- No existe carpeta `.cursor/rules/` en este repositorio.
- No existe `.github/copilot-instructions.md` en este repositorio.
- Si estos archivos aparecen en el futuro, se consideran politicas obligatorias adicionales.

## Prioridad de instrucciones

1. Solicitud directa del usuario.
2. Este archivo `AGENTS.md`.
3. Convenciones existentes del codigo.
4. Buenas practicas estandar de Python/ADK.

## Regla obligatoria de documentacion ADK

- Antes de planear o implementar cualquier cambio de ADK, es **obligatorio** consultar documentacion ADK vigente.
- Consulta minima obligatoria:
  - Referencia tecnica local cargada via skill/herramienta ADK (por ejemplo, `adk-cheatsheet`).
    - Indice oficial: `https://google.github.io/adk-docs/llms.txt`
- No iniciar plan de trabajo ni escribir codigo ADK sin esa consulta previa.
- Si hay conflicto entre memoria previa y documentacion actual, prevalece la documentacion ADK mas reciente.

## Entorno recomendado

- Preferir `uv` para ejecutar comandos Python.
- Mantener comandos reproducibles y explicitos.
- No depender de estado global del sistema.

## Comandos de instalacion

Si existe `pyproject.toml`:

- `uv sync`

Fallback general si no hay `uv`:

- `python -m venv .venv`
- `source .venv/bin/activate`
- `pip install -r requirements.txt` (si existe)

## Comandos de build / verificacion

- Compilacion rapida de sintaxis:
  - `uv run python -m compileall testo`
  - fallback: `python -m compileall testo`

- Playground ADK local:
  - `uv run adk web .`
  - fallback: `adk web .`

- Chat por CLI del agente:
  - `uv run adk run testo`
  - fallback: `adk run testo`

- API local del runtime (FastAPI):
  - `uv run adk api_server .`
  - fallback: `adk api_server .`

## Comandos de lint y formato

- Lint:
  - `uv run ruff check .`
  - fallback: `ruff check .`

- Formato:
  - `uv run ruff format .`
  - fallback: `ruff format .`

## Comandos de tests

- Suite completa:
  - `uv run pytest`
  - fallback: `pytest`

- Un solo archivo de test:
  - `uv run pytest tests/test_example.py`
  - fallback: `pytest tests/test_example.py`

- Un solo test especifico:
  - `uv run pytest tests/test_example.py::test_caso_especifico`
  - fallback: `pytest tests/test_example.py::test_caso_especifico`

- Filtrar por expresion:
  - `uv run pytest -k "palabra_clave"`
  - fallback: `pytest -k "palabra_clave"`

- Modo debug rapido:
  - `uv run pytest -x -vv`
  - fallback: `pytest -x -vv`

## Evaluacion ADK

- Para validar comportamiento del agente usar playground local.
- Si existen evalsets, correr `adk eval`:
  - `uv run adk eval <agent_dir> <evalset>`
- No afirmar validacion funcional sin ejecutar al menos una verificacion relevante.

## Referencias ADK usadas para este archivo

- Indice oficial de docs ADK: `https://google.github.io/adk-docs/llms.txt`.
- Referencia CLI/runtimes: secciones de `adk web`, `adk run`, `adk api_server`, `adk eval`.
- Cheatsheet Python ADK: agentes, tools, sesiones, callbacks, evaluacion y patrones de import.

## Convenciones ADK especificas

- Mantener un `root_agent` claro en `testo/agent.py`.
- Definir `description` util en cada agente para mejorar delegacion en multiagente.
- Si se usan `sub_agents`, preferir fabricas (`create_xxx()`) para evitar errores de parent.
- En `SequentialAgent`, usar `output_key` para compartir datos entre pasos.
- En `ParallelAgent`, usar `output_key` distintos para evitar condiciones de carrera.
- Recordar que `output_schema` desactiva tool calling y delegacion en ese agente.

## Importaciones ADK (regla de precision)

- Import correcto de herramientas builtin (instancia):
  - `from google.adk.tools.load_web_page import load_web_page`
- Import incorrecto (modulo, no tool):
  - `from google.adk.tools import load_web_page`
- Pasar tools como instancia directa: `tools=[load_web_page]`.

## Modelos y configuracion de entorno (ADK)

- No cambiar el `model` existente salvo solicitud explicita del usuario.
- Para agentes nuevos, preferir serie Gemini 3 segun disponibilidad del entorno.
- Si hay error de disponibilidad del modelo, revisar primero configuracion de ubicacion.
- Variables comunes segun modo de uso:
  - `GOOGLE_GENAI_USE_VERTEXAI`
  - `GOOGLE_CLOUD_PROJECT`
  - `GOOGLE_CLOUD_LOCATION`
  - `GOOGLE_API_KEY` (modo API key)

## Sesiones, estado y memoria

- Usar `session.state` para datos transitorios de la conversacion.
- Persistir salida relevante con `output_key` cuando aplique.
- No asumir persistencia global fuera de la sesion si no esta implementada.
- Cuando una tarea dependa de contexto largo, preferir estrategias de compactacion/resumen.

## Debug y diagnostico ADK

- Si un comando ADK falla repetidamente, detener reintentos y corregir causa raiz.
- Para inspeccionar internals instalados de ADK:
  - `uv run python -c "import google.adk; print(google.adk.__path__[0])"`
- Revisar paquetes fuente de ADK con busqueda dirigida antes de aplicar workarounds.

## Estructura recomendada para escalar el repo

- `testo/agent.py` para definicion del agente raiz.
- `testo/tools.py` para tools custom del dominio.
- `tests/unit/` para pruebas unitarias.
- `tests/integration/` para flujos con runtime.
- `tests/eval/` para evalsets y configuracion de evaluacion.

## Guia de estilo de codigo

### Imports

- Orden obligatorio:
  1. Libreria estandar
  2. Terceros
  3. Modulos locales
- Evitar imports con `*`.
- Eliminar imports no usados.
- Mantener imports explicitos y legibles.

### Formato

- Seguir PEP 8 y estilo compatible con Ruff.
- Longitud de linea recomendada: ~88 caracteres.
- Mantener espaciado consistente y lineas en blanco entre bloques.
- No reformatear partes no relacionadas con el cambio solicitado.

### Tipado

- Agregar type hints en funciones nuevas o modificadas cuando sea razonable.
- Evitar `Any` salvo necesidad real y documentada.
- Modelar nulos de forma explicita (`T | None`).
- No romper firmas publicas sin motivo explicito.

### Convenciones de nombres

- Archivos y modulos: `snake_case`.
- Funciones y variables: `snake_case`.
- Clases: `PascalCase`.
- Constantes: `UPPER_SNAKE_CASE`.
- Identificadores de agentes: descriptivos y estables (ej. `root_agent`).

### Diseno de funciones

- Funciones pequenas y de responsabilidad unica.
- Preferir retornos tempranos para reducir anidacion.
- Evitar abstracciones prematuras.
- Extraer helpers cuando aparezca duplicacion real.

### Manejo de errores

- Fallar rapido ante entradas invalidas.
- Lanzar excepciones especificas, no `Exception` generica.
- No ocultar errores silenciosamente.
- Mensajes de error con contexto util para debug.
- Preservar traceback salvo necesidad clara de transformacion.

### Comentarios y documentacion

- Priorizar codigo claro sobre comentarios extensos.
- Comentar solo decisiones no obvias.
- Actualizar docstrings/comentarios cuando cambie el comportamiento.
- Evitar TODOs vagos; si existen, hacerlos accionables.

## Seguridad y secretos

- Nunca hardcodear claves, tokens o credenciales.
- Tratar `.env` como informacion sensible.
- No imprimir secretos en logs, tests o reportes.
- Asegurar que archivos sensibles esten ignorados por git.
- Si una clave se expone, rotarla inmediatamente.

## Higiene de cambios

- Hacer cambios pequenos y quirurgicos.
- No renombrar o mover archivos sin necesidad.
- Evitar refactors masivos dentro de tareas pequenas.
- No mezclar cambios no relacionados.
- Preservar comportamiento fuera del alcance solicitado.

## Politica de pruebas por cambio

Para cambios no triviales:

1. Ejecutar lint.
2. Ejecutar pruebas relevantes.
3. Para depuracion, ejecutar al menos un test unitario puntual.
4. Reportar que se ejecuto y con que resultado.

Si no hay tests, agregar cobertura minima cercana al codigo modificado.

## Estructura sugerida de tests

- Ubicacion: `tests/` en la raiz.
- Nombres de archivo: `test_<unidad>.py`.
- Nombres de pruebas: `test_<comportamiento_esperado>()`.
- Evitar dependencia de red en tests unitarios (usar mocks cuando aplique).

## Dependencias y configuracion

- No agregar dependencias sin justificacion tecnica clara.
- Si se agrega una dependencia, documentar uso y motivo.
- Si se agrega herramienta de calidad (ruff/pytest/etc.), incluir comando en este archivo.

## Criterio de finalizacion (Definition of Done)

Una tarea se considera completa cuando:

- El codigo afectado compila o ejecuta correctamente.
- Lint pasa o se documenta claramente cualquier excepcion.
- Las pruebas relevantes pasan o se explica por que no existen aun.
- No se introducen secretos ni datos sensibles.
- El cambio queda limitado al objetivo solicitado.
