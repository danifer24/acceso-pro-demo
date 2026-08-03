---
name: planificador-estudio
description: "Crea planes de estudio personalizados según prueba objetivo, días y horas disponibles."
user-invocable: true
---

# Planificador de Estudio

## Disparadores

- "planifica mi estudio para [prueba]"
- "organízame el temario de [consulta]"
- "cuánto tiempo necesito para [prueba]"
- "plan de estudio para [prueba] en [días] días"
- "prepárame un calendario de estudio"

## Workflow

1. Preguntar al usuario: prueba objetivo, días disponibles y horas diarias.
2. Ejecutar `scripts/planificador_estudio.py` con los parámetros.
3. Validar resultado contra `references/checklist.md`.
4. Mostrar el plan semanal con desglose de teoría, práctica y repaso.

## Integracion

- Script: `scripts/planificador_estudio.py`
- Datos: `../../data/temario.json`
- Bloques de 45 min alternando teoría y práctica, con repasos semanales.