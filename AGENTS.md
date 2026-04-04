# AGENTS.md

## Proposito

Este archivo define reglas operativas para agentes de codigo que trabajen en este
repositorio. El objetivo es mantener cambios pequenos, seguros y faciles de revisar.

## Alcance del repositorio

- Proyecto ADK en Python orientado a analisis sanitario urbano.
- Modulo principal en `cristina_nasa/agent.py`.
- Skill local en `cristina_nasa/skills/alerta-epidemiologica/`.
- Documentacion base en `README.md`.

## Estructura relevante

- `README.md`: instalacion, uso y comandos principales.
- `AGENTS.md`: politicas para agentes.
- `.env.example`: variables de entorno esperadas.
- `cristina_nasa/__init__.py`: entrada del paquete.
- `cristina_nasa/agent.py`: definicion de `root_agent` y toolsets.
- `cristina_nasa/callbacks.py`: callbacks para email async.
- `cristina_nasa/tools/smtp_email.py`: tool de email.
- `cristina_nasa/skills/cierre-turno/SKILL.md`: skill de cierre de turno.
- `cristina_nasa/skills/alerta-epidemiologica/SKILL.md`: skill de alertas epidemiologicas.

## Reglas Cursor y Copilot

Estado actual (verificado en este repo):

- No existe `.cursorrules`.
- No existe `.cursor/rules/`.
- No existe `.github/copilot-instructions.md`.

Si alguno aparece en el futuro, se considera politica obligatoria adicional y debe
respetarse junto con este documento.

## Prioridad de instrucciones

1. Solicitud explicita del usuario.
2. Reglas de seguridad y plataforma de ejecucion.
3. Este `AGENTS.md`.
4. Convenciones ya presentes en el codigo.
5. Buenas practicas estandar de Python y ADK.

## Entorno y setup

- Version de Python objetivo: 3.10 o superior.
- Gestor recomendado: `uv`.
- Instalar dependencias: `uv sync`.
- Configurar variables en `.env` segun `.env.example`.

Variables de entorno observadas como necesarias para `cristina_nasa/agent.py`:

- `SUPABASE_PROJECT_REF`
- `SUPABASE_ACCESS_TOKEN`
- `GOOGLE_API_KEY` (segun modo de autenticacion)

## Comandos de ejecucion del agente

- Playground web local: `uv run adk web .`
- Chat por CLI: `uv run adk run cristina_nasa`
- API server local: `uv run adk api_server .`

## Build, lint y tests

Usar preferentemente comandos con `uv run`.

### Build / verificacion rapida

- Compilar sintaxis del modulo principal: `uv run python -m compileall cristina_nasa`

### Lint

- Ejecutar lint completo: `uv run ruff check .`

### Formato

- Formatear repositorio: `uv run ruff format .`

### Tests

- Suite completa: `uv run pytest`
- Un archivo: `uv run pytest tests/test_file.py`
- Un test especifico: `uv run pytest tests/test_file.py::test_name`
- Filtrado por nombre: `uv run pytest -k "keyword"`
- Debug rapido: `uv run pytest -x -vv`

Carpeta tests/ existe con tests automatizados. Verificar con `uv run pytest tests/`.

## Convenciones de estilo de codigo

### Imports

- Ordenar imports en 3 bloques: stdlib, terceros, locales.
- Evitar `from x import *`.
- Eliminar imports no usados.
- Preferir imports explicitos y estables.

### Formato y legibilidad

- Seguir PEP 8 y estilo compatible con Ruff.
- Longitud de linea orientativa: 88 caracteres.
- Mantener funciones pequenas y con responsabilidad unica.
- Evitar refactors masivos fuera del alcance solicitado.

### Tipos

- Agregar type hints en funciones nuevas o modificadas.
- Usar `T | None` para opcionales en Python moderno.
- Evitar `Any` salvo necesidad real y documentada.

### Nombres

- Archivos, funciones y variables: `snake_case`.
- Clases: `PascalCase`.
- Constantes: `UPPER_SNAKE_CASE`.
- Mantener `root_agent` como identificador principal del agente raiz.

### Manejo de errores

- Validar entradas criticas lo antes posible.
- Lanzar excepciones especificas con mensajes claros.
- No ocultar errores silenciosamente.
- Preservar contexto del error para facilitar debug.

### Comentarios y docstrings

- Priorizar codigo claro antes que comentarios largos.
- Comentar solo decisiones no obvias.
- Mantener docstrings alineadas con el comportamiento real.

## Convenciones ADK especificas

- Mantener la definicion de tools en `cristina_nasa/agent.py` coherente con el entorno.
- Si se agregan tools MCP, documentar comando/endpoint y requisitos de variables.
- Si se agregan skills, incluir `SKILL.md` y referencias minimas verificables.
- No cambiar modelo del agente sin solicitud explicita del usuario.

## Seguridad y secretos

- No hardcodear claves o tokens en codigo.
- Tratar `.env` y valores de entorno como sensibles.
- No exponer secretos en logs ni en mensajes de salida.
- Verificar que archivos sensibles sigan ignorados por git.

## Reglas de cambios y calidad

- Realizar cambios pequenos, puntuales y trazables.
- No mezclar cambios no relacionados en el mismo commit.
- Para cambios de codigo, correr al menos lint y una verificacion relevante.
- Si no se pudo ejecutar una verificacion, reportarlo explicitamente.

## Definition of Done

Una tarea esta completa cuando:

- El cambio cumple lo pedido por el usuario.
- El codigo afectado mantiene consistencia con el estilo del repo.
- Los comandos de verificacion relevantes fueron ejecutados o justificados.
- No se introdujeron secretos ni cambios colaterales innecesarios.
