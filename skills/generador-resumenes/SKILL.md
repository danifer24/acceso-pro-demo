---
name: generador-resumenes
description: "Genera resúmenes estructurados, esquemas visuales y fichas de estudio del temario."
user-invocable: true
---

# Generador de Resúmenes

## Disparadores

- "resume el tema de [consulta]"
- "haz un esquema de [asignatura]"
- "fichas de estudio de [tema]"
- "resumen de [prueba]"
- "qué dice el temario sobre [consulta]"
- "conceptos clave de [asignatura]"

## Workflow

1. Preguntar al usuario: qué tema/asignatura/prueba quiere resumir y en qué formato.
2. Ejecutar `scripts/generador_resumenes.py` con los parámetros.
   - `"Tema"` → búsqueda por título
   - `--asignatura "Matemáticas"` → filtra por asignatura
   - `--formato completo|ideas|conceptos|esquema|fichas` → formato de salida
3. Validar resultado contra `references/checklist.md`.
4. Entregar resumen en el formato solicitado.

## Formatos

| Formato | Descripción |
|---------|-------------|
| `completo` | Ideas principales + conceptos + fórmulas + palabras clave |
| `ideas` | Solo ideas principales |
| `conceptos` | Solo conceptos clave con definiciones |
| `esquema` | Esquema jerárquico tipo mind-map |
| `fichas` | Fichas de estudio individuales |
| `palabras` | Solo palabras clave del tema |

## Integracion

- Script: `scripts/generador_resumenes.py`
- Datos: `../../data/temario.json`
- Extracción de conceptos, fórmulas, fechas y palabras clave del contenido textual.