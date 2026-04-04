# DESIGN_SPEC.md

## Overview

Agente ADK especializado en el caso práctico de Cierre de Turno Clínico para la evaluación técnica de CUN. El agente orquestra múltiples herramientas MCP (Supabase, Filesystem, Weather) para generar reportes automáticos de cierre de turno diario en clínicas ambulatorias.

## Example Use Cases

1. **Cierre de turno exitoso**: "Genera el cierre del turno de hoy para la clínica Centro Médico Norte" → Reporte completo generado en `/workspace/cierre_YYYY-MM-DD.md`

2. **Turno sin pacientes**: El sistema indica "Sin pacientes registrados" y sugiere verificar la carga del turno sin fallar

3. **Stock crítico**: Cuando un medicamento tiene stock < min_threshold, el reporte marca "🔴 CRITICO" y recomienda reabastecimiento urgente

4. **Envío por correo**: El agente pregunta si desea enviar el reporte por correo y lo envía usando SMTP

5. **Alertas epidemiológicas**: El agente busca alertas sanitarias activas via Google Search y analiza condiciones climáticas para impacto sanitario

## Tools Required

### MCP Tools
| Tool | Purpose | Auth |
|------|---------|------|
| Supabase MCP | Acceso a DB de turnos, pacientes, inventario | Bearer token |
| Filesystem MCP | Escritura de reportes .md en workspace | Sandboxed |
| Weather MCP (n8n) | Datos climáticos para análisis sanitario | None |

### ADK Built-in Tools
| Tool | Purpose |
|------|---------|
| GoogleSearchTool | Búsqueda de alertas sanitarias |
| SkillToolset | Orquestación de skills especializados |

### Custom Tools
| Tool | Purpose |
|------|---------|
| solicitar_envio_email | Marca solicitud de email (envío real via callback async) |
| enviar_correo_smtp | Envío real de reportes por email via SMTP (usado por callback) |

## Constraints & Safety Rules

1. **Scope limitado**: El agente solo procesa solicitudes de cierre de turno o alertas epidemiológicas
2. **No diagnosis clínico**: El agente no fornece diagnóstico clínico individual
3. **Path traversal protection**: Validación de paths para prevenir acceso fuera del workspace
4. **SQL injection prevention**: Sanitización de inputs de usuario
5. **XSS prevention**: Escape de HTML en reportes generados
6. **No eval/exec**: Código sin uso de eval() o exec()
7. **Manejo de errores**: Continuar flujo aunque un servicio no responda

## Success Criteria

1. El agente genera reportes de cierre de turno con estructura completa
2. Consulta correctamente la base de datos Supabase
3. Busca y reporta alertas sanitarias
4. Analiza condiciones climáticas
5. Calcula proyecciones de stock
6. Envía reportes por correo
7. Maneja gracefully errores (sin pacientes, stock=0, API down)
8. Cumple con 15+ tests automatizados

## Edge Cases to Handle

1. **API no responde**: Continúa flujo, indica "No verificado" en reporte
2. **No hay pacientes**: Indica "Sin pacientes registrados", sugiere verificar carga
3. **Stock en cero**: Marca como ALERTA CRITICA con acción urgente
4. **Error de escritura**: Reporta error específico para acción del usuario
5. **Email sin configurar**: Retorna mensaje de error claro

## Database Schema (Supabase)

```
clinics: id, name, address
turns: id, clinic_id, turn_date, start_time, end_time, status
patients: id, turn_id, name, age
diagnoses: id, code, name, category
patient_diagnoses: patient_id, diagnosis_id
medications: id, name, unit
inventory: medication_id, clinic_id, stock, min_threshold
inventory_log: inventory_id, turn_id, consumed
shift_reports: id, turn_id, report_date, content_json, file_path
```

## Report Structure

El reporte generado en `/workspace/cierre_YYYY-MM-DD.md` incluye:
1. Resumen del turno (clínica, hora inicio/cierre, estado, total pacientes)
2. Top 3 diagnósticos del día
3. Estado del inventario (Crítico/Bajo/Normal)
4. Proyección de stock para el día siguiente
5. Alertas sanitarias y análisis climático
6. Recomendaciones automáticas
7. Manejo de errores y datos faltantes
