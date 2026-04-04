# Caso Practico: Cierre de Turno Clinico

## 1. Objetivo

Automatizar el cierre de turno diario para una clinica ambulatoria. Este proceso hoy es manual, lento y propenso a errores. El agente debe resolverlo con un solo prompt.

## 2. Prompt de Entrada

```
"Genera el cierre del turno de hoy para la clinica Centro Medico Norte"
```

## 3. Base de Datos

El agente consulta las siguientes tablas en Supabase:

| Tabla | Uso |
|-------|-----|
| `clinics` | Identificar la clinica por nombre |
| `turns` | Obtener el turno del dia (turn_date = hoy, filtrado por clinic_id) |
| `patients` | Contar pacientes atendidos (por turn_id) |
| `diagnoses` + `patient_diagnoses` | Top 3 diagnosticos del dia |
| `inventory` + `inventory_log` + `medications` | Stock actual y consumo del turno |

## 4. Flujo del Agente

```mermaid
graph TD
    A[Inicio: Prompt Cierre de Turno] --> B[Solicitar nombre clinica]
    B --> C[Consultar DB: Turno del dia]
    C --> D[Consultar DB: Pacientes y Diagnosticos]
    D --> E[Consultar DB: Stock y Consumo]
    E --> F[Google Search: Alertas sanitarias]
    F --> G[Weather MCP: Clima actual]
    G --> H[Calcular proyecciones]
    H --> I[Generar reporte Markdown]
    I --> J[Escribir en /workspace/cierre_YYYY-MM-DD.md]
    J --> K{Pide email?}
    K -->|Si| L[Enviar reporte por correo]
    K -->|No| M[Mostrar resumen]
    L --> M
```

## 5. Herramientas MCP Utilizadas

| MCP | Proposito | Implementacion |
|-----|-----------|----------------|
| **Supabase** | Acceso a DB con tablas de turnos, pacientes, inventario | Remote MCP server |
| **Filesystem** | Escritura del reporte .md | `@modelcontextprotocol/server-filesystem` |
| **Weather** | Condiciones climaticas e impacto sanitario | n8n MCP server |
| **Google Search** | Busqueda de alertas sanitarias locales | Built-in ADK tool |
| **Email (SMTP)** | Envio del reporte por correo | Custom function tool |

## 6. Estructura del Reporte Generado

El reporte se guarda en `/workspace/cierre_YYYY-MM-DD.md` y contiene:

1. **Resumen del Turno**: Clinica, hora inicio/cierre, estado, total pacientes
2. **Top 3 Diagnosticos**: Codigo, nombre y cantidad de casos
3. **Estado del Inventario**: Normal, Bajo (stock < min_threshold * 1.5), Critico (stock < min_threshold)
4. **Proyeccion de Stock**: stock_actual - consumo_hoy para el dia siguiente
5. **Alertas Sanitarias**: Encontradas via Google Search + analisis climatico
6. **Recomendaciones Automaticas**: Basadas en los datos
7. **Manejo de Errores**: Estado de cada servicio
8. **Datos Faltantes**: Incertidumbres y como obtenerlas

Ver formato completo en: `cristina_nasa/skills/cierre-turno/references/estructura_reporte.md`

## 7. Manejo de Errores

| Escenario | Comportamiento |
|-----------|----------------|
| API Alertas no responde | Continua flujo, indica "No verificado" en reporte |
| No hay pacientes hoy | Indica "Sin pacientes registrados", no falla |
| Stock en cero | Marca como ALERTA CRITICA, accion urgente |
| Error de escritura | Reporta error especifico para accion del usuario |

## 8. Envio de Correo

Despues de generar el reporte, el agente:
1. Si el usuario proporciono email → envia el reporte completo
2. Si no proporciono email → pregunta si desea enviarlo
3. Si el usuario dice "si" → solicita la direccion de correo

## 9. Criterios de Clasificacion de Inventario

```
Critico: stock < min_threshold
Bajo: min_threshold <= stock < min_threshold * 1.5
Normal: stock >= min_threshold * 1.5
```

## 10. Proyeccion de Stock

```
stock_proyectado = stock_actual - consumo_hoy

Si stock_proyectado < min_threshold:
    → Recomendar reabastecimiento antes del proximo turno
```

## 11. Analisis Climatico-Sanitario

El agente usa los datos del Weather MCP para evaluar condiciones que puedan afectar la salud:

| Condicion | Impacto Sanitario Posible |
|-----------|---------------------------|
| Lluvias/Aguas | Proliferacion de dengue, enfermedades hidricas |
| Calor extremo | Golpe de calor, deshidratacion |
| Frio intenso | Infecciones respiratorias, hipotermia |
| Alta humedad | Problemas dermatologicos, moho |
