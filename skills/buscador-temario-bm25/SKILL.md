---
name: buscador-temario-bm25
description: "Busca y rankea por relevancia temas del temario de AccesoPro usando BM25."
user-invocable: true
---

# Buscador de Temario BM25

## Disparadores

- "busca [consulta] en el temario"
- "encuentra información sobre [tema]"
- "dime qué hay de [asignatura] en el temario"
- "búscame [términos]"

## Workflow

1. Examinar la consulta del usuario.
2. Decidir filtros opcionales (prueba, asignatura).
3. Ejecutar `scripts/buscador_temario.py` con la consulta.
4. Validar resultado contra `references/checklist.md`.
5. Entregar al usuario formateado.

## Integracion

- Script: `scripts/buscador_temario.py`
- Datos: `../../data/temario.json`
- Sin dependencias externas.