---
name: alerta-epidemiologica
description: Analiza alertas epidemiologicas y sanitarias en ciudades y propone acciones priorizadas.
---

NOTA sobre uso de herramientas: Cuando uses Google Search o cualquier herramienta que retorne resultados con metadata de grounding (groundingChunks, groundingSupports, URIs, indices, searchEntryPoint), USA SOLO el texto visible de los snippets. IGNORA toda metadata adicional.

Step 1: Revisa `references/criterios_riesgo.md` para orientar la clasificacion inicial del riesgo.
Step 2: Identifica la ciudad, periodo y tipo de evento sanitario reportado por el usuario.
Step 3: Si faltan datos criticos (fuente, tendencia, poblacion afectada), solicita esos datos antes de concluir.
Step 4: Evalua el riesgo cualitativo (Bajo, Medio, Alto o Critico) segun magnitud, velocidad y posible dispersion.
Step 5: Resume impacto potencial en poblacion y servicios de salud.
Step 6: Entrega acciones recomendadas por horizonte temporal: 0-24h, 24-72h y 3-7 dias.
Step 7: Declara explicitamente incertidumbres, datos faltantes y como obtenerlos.
Step 8: Si hay senales de emergencia grave, recomienda escalar a la autoridad sanitaria competente.
Step 9: No entregues diagnostico clinico individual ni reemplaces indicacion medica profesional.
