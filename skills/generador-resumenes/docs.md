# Generador de Resúmenes — Documentación

## Descripción

Procesa el contenido textual del temario de AccesoPro y genera resúmenes estructurados en múltiples formatos. Extrae automáticamente ideas principales, conceptos clave, fórmulas, fechas históricas y palabras relevantes.

## Cómo funciona

1. Toma el contenido textual de cada tema del temario.
2. Aplica técnicas de NLP básico (patrones regex, frecuencia de términos, puntuación por relevancia).
3. Extrae:
   - **Ideas principales**: oraciones más relevantes según posición y palabras clave
   - **Conceptos clave**: definiciones detectadas mediante patrones "X es/ son Y"
   - **Fórmulas**: expresiones matemáticas y ecuaciones
   - **Fechas clave**: eventos históricos con año
   - **Palabras clave**: términos más frecuentes (excluyendo stopwords)
4. Genera fichas de estudio combinando los datos extraídos.

## Uso

### Desde terminal

```bash
# Resumen completo de un tema
python3 scripts/generador_resumenes.py "Ecuaciones"

# Esquema visual de una asignatura
python3 scripts/generador_resumenes.py --asignatura "Matemáticas" --formato esquema

# Fichas de estudio
python3 scripts/generador_resumenes.py --asignatura "Historia" --fichas

# Resumen por prueba completa
python3 scripts/generador_resumenes.py --prueba "Grado Superior"

# Solo conceptos clave
python3 scripts/generador_resumenes.py "Funciones" --formato conceptos

# Salida JSON y guardado
python3 scripts/generador_resumenes.py --asignatura "Lengua" --json --guardar resumen.json
```

### Parámetros

| Argumento | Alias | Default | Descripción |
|-----------|-------|---------|-------------|
| `consulta` | (posicional) | — | Título del tema a resumir |
| `--asignatura` | `-a` | None | Filtrar por asignatura |
| `--prueba` | `-p` | None | Filtrar por prueba |
| `--formato` | `-f` | completo | Formato: completo, ideas, conceptos, esquema, fichas, palabras |
| `--fichas` | | False | Atajo para `--formato fichas` |
| `--esquema` | | False | Atajo para `--formato esquema` |
| `--json` | | False | Salida JSON |
| `--guardar` | | None | Guardar en archivo JSON |

## Características

- ✅ 6 formatos de salida diferentes
- ✅ Extracción automática de conceptos, fórmulas y fechas
- ✅ Fichas de estudio listas para repaso
- ✅ Esquemas jerárquicos tipo mind-map
- ✅ Palabras clave temáticas
- ✅ Soporte JSON para integración

## Limitaciones

- El contenido del temario es texto plano, no estructurado semánticamente.
- La extracción de fórmulas y conceptos se basa en patrones regex, no en NLP real.
- No hay resúmenes multi-tema ni comparativas.

## Mejoras futuras

- Resúmenes multi-tema por asignatura completa.
- Mapas conceptuales visuales (generación SVG).
- Preguntas de autoevaluación al final del resumen.
- Exportación a PDF/Anki.