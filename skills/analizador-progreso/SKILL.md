---
name: analizador-progreso
description: "Analiza resultados de exámenes, identifica puntos débiles y recomienda qué repasar."
user-invocable: true
---

# Analizador de Progreso

## Disparadores

- "analiza mi progreso en [prueba]"
- "qué tengo que repasar"
- "dónde fallo en [asignatura]"
- "evalúa mi examen de [prueba]"
- "mis puntos débiles en [consulta]"
- "historial de progreso"

## Workflow

1. Obtener resultados del usuario: aciertos/fallos por tema o respuestas de examen.
2. Ejecutar `scripts/analizador_progreso.py` con los datos.
   - Opción A: `--simular "Prueba" --aciertos N --fallos M` (rápido)
   - Opción B: `--resultados '{"tema1":true,"tema2":false}' --temas id1,id2` (preciso)
   - Opción C: `--guiado` (interactivo, pregunta tema por tema)
3. Validar resultado contra `references/checklist.md`.
4. Mostrar: ratio global, desglose por tema, recomendaciones priorizadas.

## Integracion

- Script: `scripts/analizador_progreso.py`
- Datos: `../../data/temario.json`
- Guarda historial en `historial.json` para seguimiento temporal.