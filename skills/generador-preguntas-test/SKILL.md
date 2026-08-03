---
name: generador-preguntas-test
description: "Genera preguntas tipo test con 4 opciones a partir del contenido del temario."
user-invocable: true
---

# Generador de Preguntas Test

## Disparadores

- "genera preguntas sobre [tema]"
- "hazme un test de [asignatura]"
- "ponme a prueba de [consulta]"
- "quiero [cantidad] preguntas de [tema]"
- "examíname de [consulta]"

## Workflow

1. Identificar el tema o consulta del usuario.
2. Ejecutar `scripts/generador_preguntas.py` con la consulta y cantidad deseada.
3. Validar resultado contra `references/checklist.md`.
4. Mostrar las preguntas con opciones y marcar la respuesta correcta.

## Integracion

- Script: `scripts/generador_preguntas.py`
- Datos: `../../data/temario.json`
- Reutiliza el motor BM25 de `buscador-temario-bm25` para encontrar el tema.