# Estructura del Reporte de Cierre de Turno

El reporte se genera en formato Markdown con el siguiente estructura:

---

## Encabezado

```
# Cierre de Turno - [Nombre Clinica]
**Fecha:** YYYY-MM-DD
**Generado:** YYYY-MM-DD HH:MM:SS
```

---

## 1. Resumen del Turno

| Campo | Valor |
|-------|-------|
| Clinica | [nombre] |
| Hora Inicio | HH:MM |
| Hora Cierre | HH:MM o "En curso" |
| Estado | `Abierto` / `Cerrado` |
| Total Pacientes | [numero] |

---

## 2. Top 3 Diagnosticos del Dia

| # | Diagnostico | Codigo | Casos |
|---|-------------|--------|-------|
| 1 | [nombre] | [codigo] | [n] |
| 2 | [nombre] | [codigo] | [n] |
| 3 | [nombre] | [codigo] | [n] |

---

## 3. Estado del Inventario

### 3.1 Medicamentos en Estado Critico

| Medicamento | Stock Actual | Minimo | Consumo Hoy | Estado |
|-------------|--------------|--------|-------------|--------|
| [nombre] | [n] | [n] | [n] | 🔴 CRITICO |

### 3.2 Medicamentos en Estado Bajo

| Medicamento | Stock Actual | Minimo | Consumo Hoy | Estado |
|-------------|--------------|--------|-------------|--------|
| [nombre] | [n] | [n] | [n] | 🟡 BAJO |

### 3.3 Medicamentos Normales

| Medicamento | Stock Actual | Minimo | Consumo Hoy | Proyeccion Mañana |
|-------------|--------------|--------|-------------|-------------------|
| [nombre] | [n] | [n] | [n] | [n - consumo] |

---

## 4. Proyeccion de Stock para el Dia Siguiente

**Ocupacion del Turno:** [porcentaje]%

La projection de stock para manana se calcula como:
```
stock_proyectado = stock_actual - consumo_hoy
```

Medicamentos que requieren reabastecimiento antes de manana:
- [lista de medicamentos con stock_proyectado < min_threshold]

---

## 5. Alertas Sanitarias

### 5.1 Alertas en la Ciudad

[Si se encontraron alertas]
- [alerta 1]
- [alerta 2]

[Si NO se encontraron]
- No se reportan alertas sanitarias activas en la region.

### 5.2 Condiciones Climaticas

| Parametro | Valor |
|-----------|-------|
| Ciudad | [ciudad] |
| Clima Actual | [descripcion] |
| Impacto Sanitario Posible | [analisis breve] |

[Si no disponible]
- **Nota:** Servicio climatico no disponible. No se pudo verificar condiciones.

---

## 6. Recomendaciones Automaticas

1. [Si hay stock critico] **URGENTE:** Reponer stock de [medicamentos] antes del proximo turno.
2. [Si hay alertas sanitarias] **VIGILAR:** Monitorear situacion de [alerta] y seguir protocolo de escalada.
3. [Si ocupacion > 80%] **ATENCION:** Alta ocupacion del turno. Considerar refuerzo de personal.
4. [Si todo normal] **OK:** Operacion del turno dentro de parametros normales.

---

## 7. Manejo de Errores y Notas

| Escenario | Estado |
|-----------|--------|
| API Alertas Sanitarias | [OK / No verificado - servicio no disponible] |
| API Clima | [OK / No verificado - servicio no disponible] |
| Lectura Base de Datos | [OK / Error] |
| Escritura Reporte | [OK / Error: descripcion] |

---

## 8. Datos Faltantes e Incertidumbres

- [lista de datos que no pudieron ser obtenidos o verificados]
- [como obtenerlos si son criticos]

---

**Reporte generado automaticamente por Agente IA - CUN**
