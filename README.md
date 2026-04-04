# prueba_adk_cun

Agente ADK (Google Agent Development Kit) con herramientas MCP y skills especializados para análisis sanitario urbano.

## Descripción

Agente conversacional construido con Google ADK que integra múltiples herramientas (Supabase, filesystem, weather, Google Search) y un skill especializado en alerta epidemiológica urbana. Responde preguntas y assists en evaluación de riesgo sanitario.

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

Realizar una consulta al agente via REST API:

```bash
curl -s -X POST https://adk.arturocrespo.com/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName":"cristina_nasa",
    "userId":"test-user",
    "sessionId":"fda88b71-6eb0-471a-8d33-5c2b6b5fdb22",
    "newMessage":{
      "parts":[{"text":"¿Cómo estás?"}],
      "role":"user"
    }
  }'
```

## Herramientas disponibles

| Herramienta | Tipo | Descripción |
|-------------|------|-------------|
| Supabase | MCP | Acceso a base de datos del proyecto |
| Filesystem | MCP | Lectura/escritura de archivos locales |
| Weather | MCP | Datos meteorológicos (n8n MCP server) |
| Google Search | ADK builtin | Búsqueda web |
| Alerta Epidemiológica | Skill | Evaluación de riesgo sanitario urbano |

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
├── .env.example
├── .gitignore
├── pyproject.toml
├── workspace/              # Directorio sandbox para filesystem MCP
└── cristina_nasa/
    ├── __init__.py
    ├── agent.py           # Definición del root_agent
    └── skills/
        └── alerta-epidemiologica/
            ├── SKILL.md
            └── references/
                └── criterios_riesgo.md
```

## Licencia

Privado - Todos los derechos reservados
