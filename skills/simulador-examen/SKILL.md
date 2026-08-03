---
name: simulador-examen
description: "Genera exámenes completos con corrección automática, control de tiempo y modo interactivo."
user-invocable: true
---

# Simulador de Examen

## Disparadores

- "simula un examen de [prueba]"
- "hazme un examen de [asignatura]"
- "quiero practicar [prueba]"
- "examen de prueba de [consulta]"
- "ponme a prueba con un simulacro"

## Workflow

1. Preguntar al usuario: prueba objetivo, número de preguntas, modo (simulación / interactivo).
2. Ejecutar `scripts/simulador_examen.py` con los parámetros.
3. En modo interactivo: guiar al usuario pregunta por pregunta y corregir al final.
4. En modo simulación: mostrar el examen y ofrecer respuestas para corrección.
5. Validar resultado contra `references/checklist.md`.
6. Entregar nota y desglose de aciertos/fallos.

## Integracion

- Script: `scripts/simulador_examen.py`
- Datos: `../../data/temario.json`
- Reutiliza: `generador-preguntas-test/scripts/generador_preguntas.py`