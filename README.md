# prueba_adk_cun

Agente ADK (Google Agent Development Kit) especializado en cierre de turno clínico para clínicas ambulatorias.

## Descripción

Agente conversacional construido con Google ADK que integra múltiples herramientas (Supabase, Filesystem, Weather, Google Search) y skills especializados en cierre de turno clínico y alerta epidemiológica. Resuelve el caso práctico de automatización del cierre de turno diario con un solo prompt.

## Requisitos

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (gestor de paquetes preferido)
- Token de Supabase (para acceso a base de datos)
- Token de acceso Supabase (para MCP supabase-server)
- API key de Google Cloud / Google AI (para Gemini)

## Instalación

```bash
uv sync
```

## Configuración

Crear archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
# Supabase - acceso a base de datos
SUPABASE_PROJECT_REF=tu_project_ref
SUPABASE_ACCESS_TOKEN=tu_access_token

# Google AI (opcional, depende del modo de autenticación)
GOOGLE_API_KEY=tu_api_key

# Filesystem MCP - directorio limitado para acceso a archivos
FILESYSTEM_ROOT_PATH=./workspace

# Weather MCP (n8n)
WEATHER_MCP_URL=tu_weather_mcp_url
```

Ver `.env.example` para referencia.

## Uso

### Playground web local

```bash
uv run adk web .
```

### Chat por CLI

```bash
uv run adk run cristina_nasa
```

### API server local (FastAPI)

```bash
uv run adk api_server .
```

### API - Ejemplo de uso

**Para producción, primero crear una sesión:**

```bash
curl -s -X POST "https://adk.arturocrespo.com/apps/cristina_nasa/users/mi-user/sessions" \
  -H "Content-Type: application/json" \
  -d '{}'
```

La respuesta incluirá un `sessionId` que se usará en las siguientes llamadas.

**Realizar una consulta al agente via REST API:**

```bash
curl -s -X POST "https://adk.arturocrespo.com/run" \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "cristina_nasa",
    "userId": "test-final",
    "sessionId": "633a2ce9-0957-40fa-ba5f-5456ed602222",
    "newMessage": {"parts": [{"text": "Hola, ¿como estas?"}]}
  }'
```

Para generar un cierre de turno:

```bash
curl -s -X POST "https://adk.arturocrespo.com/run" \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "cristina_nasa",
    "userId": "test-final",
    "sessionId": "633a2ce9-0957-40fa-ba5f-5456ed602222",
    "newMessage": {"parts": [{"text": "Genera el cierre del turno de hoy para la clinica Centro Medico Norte y envialo a arthurocrates@yahoo.com"}]}
  }'
```

## Herramientas disponibles

| Herramienta | Tipo | Descripción |
|-------------|------|-------------|
| Supabase | MCP | Acceso a base de datos del proyecto (turnos, pacientes, inventario) |
| Filesystem | MCP | Lectura/escritura de archivos locales (reportes) |
| Weather | MCP | Datos meteorológicos (n8n MCP server) |
| Google Search | ADK builtin | Búsqueda de alertas epidemiológicas |
| Email SMTP | Function tool | Envío de reportes por correo electrónico |

## Skill: Alerta Epidemiológica

Skill especializado para analizar alertas epidemiológicas y sanitarias en ciudades.

### Flujo de trabajo

1. Revisa criterios de riesgo (`references/criterios_riesgo.md`)
2. Identifica ciudad, periodo y tipo de evento
3. Solicita datos faltantes si es necesario
4. Evalúa riesgo cualitativo: Bajo, Medio, Alto o Crítico
5. Resume impacto en población y servicios de salud
6. Entrega acciones por horizonte temporal:
   - **0-24h**: Respuesta inmediata
   - **24-72h**: Consolidación
   - **3-7 días**: Extensión controlada
7. Declara incertidumbres y datos faltantes
8. Recomienda escalar a autoridad sanitaria si hay emergencia grave

### Clasificación de riesgo

| Nivel | Criterio |
|-------|----------|
| **Bajo** | Aumento leve o evento aislado sin evidencia de propagación sostenida |
| **Medio** | Aumento moderado, focos localizados, presión en atención primaria |
| **Alto** | Crecimiento rápido, múltiples zonas, tensión operativa en red asistencial |
| **Crítico** | Propagación extensa/acelerada con afectación severa de servicios esenciales |

**Nota:** Este skill no fornece diagnóstico clínico individual ni reemplaza indicación médica profesional.

## Skill: Cierre de Turno Clínico

Skill especializado para generar el cierre de turno diario automatizado.

### Flujo de trabajo

1. Solicita nombre de clínica (si no se proporcionó)
2. Consulta base de datos: turno del día, pacientes, diagnósticos
3. Consulta stock de medicamentos y consumo
4. Busca alertas epidemiológicas via Google Search
5. Obtiene clima actual via Weather MCP
6. Calcula proyecciones de stock
7. Genera reporte en `/workspace/cierre_YYYY-MM-DD.md`
8. Envía reporte por correo si se solicita

### Caso práctico

```
"Genera el cierre del turno de hoy para la clínica Centro Médico Norte"
```

Ver documentación completa en `/use_cases/cierre_turno.md`.

## Desarrollo

### Verificación de sintaxis

```bash
uv run python -m compileall cristina_nasa
```

### Lint

```bash
uv run ruff check .
```

### Formato

```bash
uv run ruff format .
```

### Tests

```bash
uv run pytest
```

## Despliegue

Consultar [ADK Deploy Guide](https://google.github.io/adk-docs/deploy/) para despliegue en Agent Engine, Cloud Run o GKE.

## Estructura del proyecto

```
prueba_adk_cun/
├── README.md
├── AGENTS.md              # Reglas para agentes de código
├── DESIGN_SPEC.md         # Especificación del diseño
├── .env.example
├── .gitignore
├── pyproject.toml
├── workspace/              # Directorio sandbox para filesystem MCP
├── use_cases/
│   └── cierre_turno.md   # Documentación del caso práctico
├── tests/
│   ├── eval/             # Configuración de evaluación
│   │   ├── eval_config.json
│   │   └── evalsets/
│   │       └── cierre_turno.json
│   ├── conftest.py
│   ├── test_skill_cierre_turno.py
│   ├── test_security.py
│   └── test_error_handling.py
└── cristina_nasa/
    ├── __init__.py
    ├── agent.py           # Definición del root_agent
    ├── tools/
    │   ├── __init__.py
    │   └── smtp_email.py # Herramienta de email SMTP
    ├── security/
    │   ├── filesystem_security.py
    │   ├── query_builder.py
    │   └── report_sanitizer.py
    └── skills/
        ├── alerta-epidemiologica/
        │   ├── SKILL.md
        │   └── references/
        │       └── criterios_riesgo.md
        ├── cierre-turno/  # Skill de cierre de turno (ADK)
        │   ├── SKILL.md
        │   └── references/
        │       └── estructura_reporte.md
        └── cierre_turno/   # Módulo Python helper para tests
            ├── __init__.py
            └── report_generator.py
```

## Licencia

Privado - Todos los derechos reservados
